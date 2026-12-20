
import json
import os
import random

INPUT = "output/tendencias.json"
OUTPUT = "output/guiones.json"

GANCHOS = [
    "Esto está dando muchísimo que hablar...",
    "Internet no deja de hablar de esto...",
    "Esta historia está sorprendiendo a todos...",
    "Hay algo que debes saber sobre esto...",
    "Esta tendencia está creciendo rápidamente..."
]

def crear_guion(tendencia):
    tema = tendencia["tema"]

    gancho = random.choice(GANCHOS)

    narracion = (
        f"{gancho} "
        f"Hoy hablamos de {tema}. "
        "Vamos a conocer el contexto de esta tendencia "
        "y por qué está despertando tanto interés. "
        "Consulta las fuentes originales antes de sacar "
        "conclusiones. ¿Qué opinas tú?"
    )

    return {
        "tema": tema,
        "gancho": gancho,
        "narracion": narracion,
        "titulo": tema[:90],
        "descripcion": (
            f"Descubre más sobre {tema}. "
            "#shorts #viral #tendencias"
        ),
        "fuente": tendencia.get("enlace", ""),
        "fecha": tendencia.get("fecha", "")
    }


def generar_guiones():
    with open(INPUT, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    tendencias = datos.get("tendencias", [])

    if not tendencias:
        raise ValueError("No hay tendencias disponibles.")

    seleccionadas = tendencias[:1]

    guiones = [
        crear_guion(tendencia)
        for tendencia in seleccionadas
    ]

    os.makedirs("output", exist_ok=True)

    with open(OUTPUT, "w", encoding="utf-8") as archivo:
        json.dump(
            guiones,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    print(f"Guiones generados: {len(guiones)}")


if __name__ == "__main__":
    generar_guiones()
