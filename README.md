# SamaSanté AI

Service d'assistance sanitaire basé sur FastAPI, Ollama et une recherche locale
sur des documents validés. Il est conçu pour être appelé par l'API Laravel
`xamsamaterniteBack`, et non directement par le navigateur.

> Cet assistant fournit des informations générales. Il ne pose pas de
> diagnostic, ne prescrit pas de médicament et ne remplace pas un professionnel
> de santé. Les documents contenus dans `documents/validated` doivent être
> relus et validés avant toute utilisation en production.

## Fonctionnement

- `GET /health` vérifie que le service répond et indique le modèle configuré.
- `POST /chat` reçoit une question, le consentement, la langue et l'historique.
- Le service détecte certaines situations potentiellement urgentes avant tout
  appel au modèle.
- Une recherche lexicale locale sélectionne jusqu'à trois documents Markdown ou
  texte correspondant à la question.
- Ollama génère la réponse avec le contexte récupéré et le prompt système.
- Le header `X-AI-TOKEN` protège l'endpoint de chat.

Langues acceptées : `fr`, `wo`, `pulaar`, `serere`, `diola` et `mandingue`.

## Prérequis

- Python 3.12 recommandé
- Ollama installé localement, ou Docker avec Compose
- Un modèle Ollama disponible, par défaut `llama3.2:1b`

## Installation locale

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Dans un autre terminal, démarrez Ollama et téléchargez le modèle :

```bash
ollama serve
ollama pull llama3.2:1b
```

Puis démarrez l'API depuis ce dossier :

```bash
export AI_INTERNAL_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export OLLAMA_URL='http://127.0.0.1:11434'
export OLLAMA_MODEL='llama3.2:1b'
export DOCUMENTS_PATH="$PWD/documents/validated"

uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

La documentation interactive est disponible sur
`http://127.0.0.1:8001/docs`.

## Configuration

| Variable | Défaut | Description |
| --- | --- | --- |
| `AI_INTERNAL_TOKEN` | vide | Jeton aléatoire attendu dans `X-AI-TOKEN` |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | URL de l'API Ollama |
| `OLLAMA_MODEL` | `llama3.2:1b` | Modèle Ollama utilisé |
| `OLLAMA_TIMEOUT_SECONDS` | `30` | Délai maximal Ollama, borné entre 1 et 60 secondes |
| `DOCUMENTS_PATH` | `/app/documents/validated` | Répertoire des documents `.md`/`.txt` |

Le fichier `.env.example` est prévu pour Docker Compose. Les variables ne sont
pas chargées automatiquement par FastAPI : utilisez `export`, un gestionnaire
de processus ou une configuration de conteneur.

Le service possède des tests synthétiques sans appel à Ollama :

```bash
python3.12 -m unittest discover -s tests
```

## Démarrage avec Docker Compose

```bash
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:1b
```

Le service IA écoute sur `http://127.0.0.1:8001` et Ollama sur
`http://127.0.0.1:11434`.

Compose publie encore le port IA `8001` sur toutes les interfaces pour que le
Compose backend puisse l’atteindre via `host.docker.internal`. Chaque appel
`/chat` exige `AI_INTERNAL_TOKEN`; avant un staging, placez backend et IA sur
un réseau privé et retirez toute exposition Internet directe.

Pour utiliser un autre jeton ou modèle :

```bash
AI_INTERNAL_TOKEN='un-secret-fort' OLLAMA_MODEL='llama3.2:1b' \
  docker compose up -d --build
```

## Exemple d'appel

```bash
curl -X POST http://127.0.0.1:8001/chat \
  -H 'Content-Type: application/json' \
  -H "X-AI-TOKEN: $AI_INTERNAL_TOKEN" \
  -d '{
    "message": "Comment prévenir le paludisme ?",
    "language": "fr",
    "consent": true,
    "history": []
  }'
```

## Structure

```text
app/
  main.py          API FastAPI, validation et garde de sécurité
  rag.py           Recherche lexicale locale
documents/
  validated/       Sources sanitaires à valider
Dockerfile
docker-compose.yml
requirements.txt
```

## Sécurité et données

- Configurez toujours un `AI_INTERNAL_TOKEN` non vide et aléatoire. Compose
  refuse de démarrer si cette variable n'est pas définie.
- Ne transmettez pas de données médicales sensibles au modèle sans une politique
  de conservation et de protection adaptée.
- La recherche locale est simple et lexicale ; elle ne constitue pas un moteur
  vectoriel ou une source de vérité médicale.
- `conversation_id` est accepté par l'API mais n'est pas utilisé pour persister
  une conversation côté serveur.

Les règles de contribution sont dans [`CONTRIBUTING.md`](CONTRIBUTING.md). La
documentation transversale est dans `../xamsamaterniteBack/docs/` lorsque les
trois dépôts sont clonés côte à côte.
