# Consignes agent — service IA SamaSanté

- Projet Python 3.12, FastAPI, Pydantic, HTTPX et Ollama. Garder les contrats
  consommés par Laravel compatibles ou les faire évoluer de manière coordonnée.
- Refuser les appels si le token interne est absent ou un placeholder. Ne pas
  exposer le token dans les logs, exemples ou réponses.
- Traiter uniquement des documents approuvés, non expirés et traçables. Le
  répertoire `documents/validated` contient des supports de test non validés;
  ne les présenter jamais comme références médicales officielles.
- Ne pas poser de diagnostic, prescrire, inventer de référence ou numéro,
  adresse ou structure sanitaire. En cas d’incertitude, s’abstenir et orienter
  selon des règles vérifiées par des professionnels.
- Une absence de correspondance de la détection d’urgence ne prouve pas
  l’absence de danger. Ne modifier les règles sanitaires qu’avec validation
  professionnelle documentée.
- Utiliser des données synthétiques pour les tests. Ajouter une dépendance de
  test seulement avec justification et versionnement explicite.
- Exécuter les tests standard avec `python3.12 -m unittest discover -s tests`;
  ne pas exiger Ollama pour les tests unitaires.
- Mettre à jour `CONTRIBUTING.md` et la documentation transversale si une
  variable ou une commande de développement change.
