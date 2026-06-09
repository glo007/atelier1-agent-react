# tools.py
import os
import json
import urllib.parse
import urllib.request
from pathlib import Path
from datetime import datetime


# ---------------------------------------------------------------------------
# Outils du squelette (atelier)
# ---------------------------------------------------------------------------
def get_current_time() -> str:
    """Renvoie l'heure courante au format ISO 8601."""
    return datetime.now().isoformat()


def list_directory(path: str) -> list[str]:
    """Liste les fichiers et dossiers d'un chemin donné."""
    return os.listdir(os.path.expanduser(path))


def read_file(path: str) -> str:
    """Lit le contenu d'un fichier texte (max 4096 caractères renvoyés)."""
    content = Path(os.path.expanduser(path)).read_text(encoding="utf-8")
    return content[:4096]


# ---------------------------------------------------------------------------
# Outil personnel 1 — API publique (météo via open-meteo, sans clé)
# ---------------------------------------------------------------------------
def get_weather(city: str) -> str:
    """Renvoie la météo actuelle (température, vent) pour une ville donnée.

    Utilise l'API publique gratuite open-meteo (géocodage + prévisions),
    aucune clé requise.
    """
    # 1) Géocodage : ville -> latitude / longitude
    geo_url = (
        "https://geocoding-api.open-meteo.com/v1/search?"
        + urllib.parse.urlencode({"name": city, "count": 1, "language": "fr"})
    )
    with urllib.request.urlopen(geo_url, timeout=10) as resp:
        geo = json.load(resp)

    results = geo.get("results")
    if not results:
        return f"Ville introuvable : '{city}'"

    place = results[0]
    lat, lon = place["latitude"], place["longitude"]
    nom = place.get("name", city)
    pays = place.get("country", "")

    # 2) Météo actuelle pour ces coordonnées
    meteo_url = (
        "https://api.open-meteo.com/v1/forecast?"
        + urllib.parse.urlencode(
            {"latitude": lat, "longitude": lon, "current_weather": True}
        )
    )
    with urllib.request.urlopen(meteo_url, timeout=10) as resp:
        meteo = json.load(resp)

    cw = meteo.get("current_weather", {})
    temp = cw.get("temperature")
    vent = cw.get("windspeed")
    return (
        f"Météo à {nom} ({pays}) : {temp} °C, vent {vent} km/h "
        f"(relevé {cw.get('time', '?')})."
    )


# ---------------------------------------------------------------------------
# Outil personnel 2 — interaction système (statistiques d'un dossier)
# ---------------------------------------------------------------------------
def directory_stats(path: str) -> str:
    """Statistiques d'un dossier : nombre de fichiers, taille totale et
    dernier fichier modifié.
    """
    base = Path(os.path.expanduser(path))
    if not base.is_dir():
        return f"Le chemin n'est pas un dossier : '{path}'"

    fichiers = [p for p in base.iterdir() if p.is_file()]
    nb = len(fichiers)
    taille = sum(p.stat().st_size for p in fichiers)
    taille_mo = taille / (1024 * 1024)

    if fichiers:
        recent = max(fichiers, key=lambda p: p.stat().st_mtime)
        dernier = recent.name
        dernier_date = datetime.fromtimestamp(recent.stat().st_mtime).isoformat(
            timespec="seconds"
        )
    else:
        dernier, dernier_date = "(aucun)", "-"

    return (
        f"Dossier {base} : {nb} fichier(s), {taille_mo:.2f} Mo au total. "
        f"Dernier modifié : {dernier} ({dernier_date})."
    )


# ---------------------------------------------------------------------------
# Registre des outils
# ---------------------------------------------------------------------------
TOOLS = {
    "get_current_time": get_current_time,
    "list_directory": list_directory,
    "read_file": read_file,
    "get_weather": get_weather,
    "directory_stats": directory_stats,
}


# ---------------------------------------------------------------------------
# Description des outils au format JSON-Schema (compatible Ollama / OpenAI)
# ---------------------------------------------------------------------------
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Renvoie l'heure courante.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "Liste les fichiers d'un dossier.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Chemin du dossier"}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Lit le contenu d'un fichier texte (4096 car. max).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Chemin du fichier"}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "Renvoie la météo actuelle (température, vent) d'une ville. "
                "Utile pour répondre à toute question sur le temps qu'il fait."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Nom de la ville, ex. 'Paris'",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "directory_stats",
            "description": (
                "Statistiques d'un dossier : nombre de fichiers, taille totale "
                "et nom/date du dernier fichier modifié."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Chemin du dossier"}
                },
                "required": ["path"],
            },
        },
    },
]
