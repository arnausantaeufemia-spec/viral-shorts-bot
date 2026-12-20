
import json
import os
import random

INPUT_FILE = "output/tendencias.json"
OUTPUT_FILE = "output/guiones.json"

GANCHOS = [
    "No te imaginas lo que está pasando con este tema.",
    "Internet está hablando de esto y hay una razón.",
    "Esto se ha convertido en una de las tendencias del momento.",
    "Hay algo sobre este tema que deberías conocer.",
    "Esta tendencia está dando mucho que hablar."
]


def crear_guion(tendencia):
    tema = tendencia["tema"]
    gancho = random.choice(GANCHOS)

    narracion = (
        f"{gancho} "
        f"Hoy te contamos por qué {tema} "
        "está llamando la atención. "
        "Es un tema que merece la pena seguir de cerca. "
        "¿Tú qué opinas? Te leemos en los comentarios."
    )

    return {
        "tema": tema,
        "gancho": gancho,
        "narracion": narracion,
        "titulo": f"{tema}: esto está dando que hablar",
        "descripcion": (
            f"Descubre esta tendencia: {tema}. "
            "#shorts #tendencias #actualidad"
        ),
        "fuente": tendencia.get("enlace", ""),
        "fecha": tendencia.get("fecha", "")
    }


def generar_guiones():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError("No existe el archivo de tendencias.")

    with open(INPUT_FILE, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    tendencias = datos.get("tendencias", [])

    if not tendencias:
        raise ValueError("No hay tendencias disponibles.")

    tendencia = random.choice(tendencias)
    guiones = [crear_guion(tendencia)]

    os.makedirs("output", exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as archivo:
        json.dump(guiones, archivo, ensure_ascii=False, indent=4)

    print("Guion generado correctamente.")
    print("Tema:", tendencia["tema"])


if __name__ == "__main__":
    generar_guiones()
