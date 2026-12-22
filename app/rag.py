from pathlib import Path
from typing import List


class DocumentRetriever:
    def __init__(self, documents_path: str) -> None:
        self.documents_path = Path(documents_path)

    def retrieve(self, query: str, limit: int = 3) -> List[dict]:
        if not self.documents_path.exists():
            return []

        query_terms = set(query.lower().split())
        results = []

        for path in sorted(self.documents_path.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
                continue

            text = path.read_text(encoding="utf-8", errors="ignore")
            terms = set(text.lower().split())
            score = len(query_terms.intersection(terms))
            if score == 0:
                continue

            results.append(
                {
                    "source": path.name,
                    "excerpt": text[:1200],
                    "score": score,
                }
            )

        results.sort(key=lambda item: item["score"], reverse=True)
        return results[:limit]
