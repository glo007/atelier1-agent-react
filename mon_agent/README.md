# Atelier 1 — Agent ReAct from scratch

Agent ReAct minimal (~150 lignes) qui tourne sur **Ollama local**, expose
5 outils Python et s'interroge en ligne de commande.

## Structure

```
mon_agent/
├── agent.py    ← la classe Agent et la boucle ReAct
├── tools.py    ← les fonctions Python que l'agent peut appeler
├── prompts.py  ← le system prompt (domaine : assistant local de productivité)
└── main.py     ← le point d'entrée CLI
```

## Outils

| Outil              | Type        | Description                                            |
|--------------------|-------------|--------------------------------------------------------|
| `get_current_time` | squelette   | Heure courante (ISO 8601)                              |
| `list_directory`   | squelette   | Liste le contenu d'un dossier                          |
| `read_file`        | squelette   | Lit un fichier texte (4096 car. max)                   |
| `get_weather`      | **API publique** | Météo actuelle d'une ville via open-meteo (sans clé) |
| `directory_stats`  | **système** | Nb de fichiers, taille totale, dernier modifié         |

## Lancer

Prérequis : [Ollama](https://ollama.com) installé et un modèle tiré, p. ex.
`ollama pull llama4` (ou `mistral`, `qwen`...).

```bash
pip install ollama
cd mon_agent
python main.py            # modèle llama4 par défaut
python main.py mistral    # ou un autre modèle Ollama
```

## 3 questions de test (forcent l'enchaînement d'outils)

1. **« Quelle heure est-il et combien de fichiers y a-t-il dans mon dossier
   ~/Desktop ? »**
   → `get_current_time` + `directory_stats`

2. **« Donne-moi la météo de la ville Paris, puis dis-moi le fichier le plus
   récemment modifié dans ~/Downloads. »**
   → `get_weather` + `directory_stats`

3. **« Liste les fichiers de ~/Desktop, lis le plus récent et résume-le. »**
   → `directory_stats` (ou `list_directory`) + `read_file`

## Critères de réussite

- ✅ L'agent enchaîne au moins 2 outils sur une seule question.
- ✅ Les erreurs (outil inconnu, ville/fichier introuvable) sont renvoyées
  comme observations au LLM et **ne crashent pas** l'agent.
