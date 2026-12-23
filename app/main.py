import os
import re
from typing import List, Optional

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app.rag import DocumentRetriever


app = FastAPI(title="SamaSante AI", version="1.0")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
AI_INTERNAL_TOKEN = os.getenv("AI_INTERNAL_TOKEN", "")
DOCUMENTS_PATH = os.getenv("DOCUMENTS_PATH", "/app/documents/validated")
try:
    OLLAMA_TIMEOUT_SECONDS = max(1.0, min(60.0, float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "30"))))
except ValueError:
    OLLAMA_TIMEOUT_SECONDS = 30.0

retriever = DocumentRetriever(DOCUMENTS_PATH)

EMERGENCY_PATTERNS = [
    r"\b(douleur thoracique|douleur au poitrine|mal au coeur)\b",
    r"\b(difficulte.*respirer|impossible.*respirer|etouffement)\b",
    r"\b(perte de connaissance|evanouissement|convulsion)\b",
    r"\b(saigne.*(beaucoup|fort)|hemorragie)\b",
    r"\b(pense.*suicide|veux.*mourir)\b",
]

SYSTEM_PROMPT = (
    "Tu es un assistant d'information sanitaire pour le Sénégal. "
    "Tu ne poses jamais de diagnostic définitif, tu ne prescris aucun médicament "
    "et tu ne modifies aucun traitement. Tu proposes des informations préventives "
    "et encourages la consultation d'un professionnel. Quand une situation semble "
    "urgente, tu recommandes immédiatement de contacter les services d'urgence "
    "locaux ou de se rendre à la structure de santé la plus proche. "
    "Réponds dans la langue demandée, simplement et avec prudence."
)


class ChatHistoryItem(BaseModel):
    role: str = Field(pattern=r"^(user|assistant)$")
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    language: str = Field(default="fr", pattern=r"^(fr|wo|pulaar|serere|diola|mandingue)$")
    conversation_id: Optional[str] = Field(default=None, max_length=100)
    consent: bool = False
    history: List[ChatHistoryItem] = Field(default_factory=list, max_length=12)


def verify_token(x_ai_token: Optional[str]) -> None:
    configured_token = AI_INTERNAL_TOKEN.strip()
    if (
        not configured_token
        or configured_token.lower() in {"change-me", "replace-me"}
        or x_ai_token != configured_token
    ):
        raise HTTPException(status_code=401, detail="Invalid internal token")


def is_emergency(message: str) -> bool:
    normalized = message.lower()
    return any(re.search(pattern, normalized) for pattern in EMERGENCY_PATTERNS)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "model": OLLAMA_MODEL}


@app.post("/chat")
async def chat(
    request: ChatRequest,
    x_ai_token: Optional[str] = Header(default=None, alias="X-AI-TOKEN"),
) -> dict:
    verify_token(x_ai_token)

    if not request.consent:
        raise HTTPException(status_code=422, detail="Explicit consent is required")

    if is_emergency(request.message):
        return {
            "answer": (
                "Cette situation peut nécessiter une prise en charge urgente. "
                "Contactez immédiatement les services d'urgence locaux ou "
                "rendez-vous à la structure de santé la plus proche. Ne restez pas seul."
            ),
            "urgency": "urgent",
            "sources": [],
            "disclaimer": "Cet assistant ne remplace pas un professionnel de santé.",
        }

    sources = retriever.retrieve(request.message)
    context = "\n\n".join(
        f"Source {item['source']}:\n{item['excerpt']}" for item in sources
    )
    user_prompt = (
        f"Langue demandée: {request.language}\n"
        f"Question utilisateur: {request.message}\n"
    )
    if context:
        user_prompt += f"\nInformations validées disponibles:\n{context}"

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    for item in request.history[-8:]:
        messages.append({"role": item.role, "content": item.content})

    messages.append({"role": "user", "content": user_prompt})

    payload = {
        "model": OLLAMA_MODEL,
        "stream": False,
        "messages": messages,
    }

    try:
        async with httpx.AsyncClient(timeout=OLLAMA_TIMEOUT_SECONDS) as client:
            response = await client.post(f"{OLLAMA_URL}/api/chat", json=payload)
            response.raise_for_status()
            result = response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=503, detail="Ollama is unavailable") from exc

    answer = result.get("message", {}).get("content", "")
    if not answer:
        raise HTTPException(status_code=502, detail="Ollama returned an empty response")

    return {
        "answer": answer,
        "urgency": "normal",
        "sources": [item["source"] for item in sources],
        "disclaimer": "Cet assistant ne remplace pas un professionnel de santé.",
    }
