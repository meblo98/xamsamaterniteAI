# Contribuer au service IA

- Lire `AGENTS.md` et `documents/validated/README.md` avant de modifier les
  règles ou le traitement documentaire.
- Utiliser Python 3.12 et les versions déclarées dans `requirements.txt`.
- Ne jamais ajouter de token, `.env`, conversation ou donnée santé réelle.
- Garder les appels internes protégés par `X-AI-TOKEN`, les entrées bornées et
  les délais configurables. Ne pas journaliser les corps de requêtes.
- Ne pas ajouter de règle de triage, référence sanitaire ou document approuvé
  sans revue professionnelle documentée.
- Ne pas démarrer Ollama pour les tests unitaires; utiliser des mocks.

```bash
PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest discover -s tests
PYTHONPYCACHEPREFIX=/tmp/samasante-ai-pycache python3.12 -m py_compile app/main.py app/rag.py
git diff --check
```

Créer une branche `type/description`, décrire les tests et limites dans la
pull request et garder les changements déjà présents.

La documentation transversale est dans
`../xamsamaterniteBack/docs/TEAM-ONBOARDING.md` si les dépôts sont frères.
