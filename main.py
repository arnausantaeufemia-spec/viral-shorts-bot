
import feedparser
import json
import os
from datetime import datetime, timezone

RSS_URL = "https://trends.google.com/trending/rss?geo=ES"
OUTPUT_FILE = "output/tendencias.json"
MAX_TENDENCIAS = 14


def detectar_tendencias():
    print("Consultando Google Trends España...")

    feed = feedparser.parse(RSS_URL)

    if feed.bozo and not feed.entries:
        raise RuntimeError(
            "No se pudieron consultar las tendencias."
        )

    tendencias = []
    vistos = set()

    for entrada in feed.entries:
        tema = entrada.get("title", "").strip()

        if not tema or tema.casefold() in vistos:
            continue

        vistos.add(tema.casefold())

        tendencias.append({
            "tema": tema,
            "fecha": entrada.get("published", ""),
            "enlace": entrada.get("link", "")
        })

        if len(tendencias) >= MAX_TENDENCIAS:
            break

    if not tendencias:
        raise RuntimeError(
            "Google Trends no devolvió tendencias."
        )

    os.makedirs("output", exist_ok=True)

    resultado = {
        "fecha_consulta": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_tendencias": len(tendencias),
        "tendencias": tendencias
    }

    with open(
        OUTPUT_FILE, "w", encoding="utf-8"
    ) as archivo:
        json.dump(
            resultado,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    print(
        f"Tendencias guardadas: {len(tendencias)}"
    )


if __name__ == "__main__":
    detectar_tendencias()
