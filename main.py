
import feedparser
import json
import os
from datetime import datetime

# Configuració
RSS_URL = "https://trends.google.com/trending/rss?geo=ES"

def obtener_tendencias():
    print("Buscando tendencias virales...")

    feed = feedparser.parse(RSS_URL)

    tendencias = []

    for item in feed.entries[:20]:
        tendencias.append({
            "tema": item.title,
            "fecha": item.get("published", ""),
            "enlace": item.link
        })

    return tendencias

def guardar_tendencias(tendencias):
    os.makedirs("output", exist_ok=True)

    datos = {
        "actualizado": datetime.now().isoformat(),
        "tendencias": tendencias
    }

    with open("output/tendencias.json", "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=4)

    print(f"Se han guardado {len(tendencias)} tendencias.")

if __name__ == "__main__":
    tendencias = obtener_tendencias()
    guardar_tendencias(tendencias)
