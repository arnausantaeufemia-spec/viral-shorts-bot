
import json
import os
import random

INPUT = "output/tendencias.json"
OUTPUT = "output/guiones.json"

GANCHOS = [
    "Esto está dando muchísimo que hablar...",
    "Hay un tema que está sorprendiendo a todo el mundo...",
    "Probablemente todavía no hayas visto esto...",
    "Internet está hablando de esto y hay una razón...",
    "Esta tendencia merece que le prestes atención..."
]

def crear_guion(tendencia):
    tema = tendencia["tema"]

    gancho = random.choice(GANCHOS)

    narracion = (
        f"{gancho} "
        f"El tema de hoy es: {tema}. "
        "Es una de las tendencias que estamos siguiendo. "
        "Antes de sacar conclusiones, merece la pena conocer "
        "el contexto y comprobar la información. "
        "¿Tú qué opinas? Déjalo en los comentarios."
    )

    return {
        "tema": tema,
        "gancho": gancho,
        "narracion": narracion,
        "titulo": tema[:90],
        "descripcion": (
            f"Hoy hablamos de: {tema}. "
            "Contenido informativo. "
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
        raise ValueError("No se han encontrado tendencias.")

    seleccionadas = tendencias[:3]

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

    print(f"Se han generado {len(guiones)} guiones.")

    for guion in guiones:
        print("Guion:", guion["tema"])


if __name__ == "__main__":
    generar_guiones()
