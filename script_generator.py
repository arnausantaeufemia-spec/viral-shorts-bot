
import json
import os

INPUT_FILE = "output/tendencias.json"
OUTPUT_FILE = "output/guiones.json"

GANCHOS = [
    "Hay un tema que está sorprendiendo a Internet.",
    "Esto está dando muchísimo que hablar.",
    "¿Sabías que este tema se ha vuelto tendencia?",
    "Internet no deja de hablar de esto.",
    "Hoy vamos a descubrir algo interesante.",
    "Esta tendencia merece unos segundos de atención.",
    "Seguro que has visto hablar de esto últimamente."
]


def crear_guion(tendencia, numero):
    tema = tendencia["tema"]

    gancho = GANCHOS[
        (numero - 1) % len(GANCHOS)
    ]

    narracion = (
        f"{gancho} "
        f"Hoy hablamos de {tema}. "
        f"Vamos a conocer mejor este tema "
        f"y por qué está despertando interés. "
        f"¿Qué opinas tú? Te leemos en comentarios."
    )

    return {
        "numero": numero,
        "tema": tema,
        "gancho": gancho,
        "narracion": narracion,
        "titulo": f"{tema}: ¿qué está pasando?",
        "descripcion": (
            f"Descubre más sobre {tema}. "
            "#shorts #tendencias #curiosidades"
        ),
        "fuente": tendencia.get("enlace", ""),
        "fecha": tendencia.get("fecha", "")
    }


def generar_guiones():
    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            "No existe output/tendencias.json"
        )

    with open(
        INPUT_FILE, "r", encoding="utf-8"
    ) as archivo:
        datos = json.load(archivo)

    tendencias = datos.get("tendencias", [])

    if not tendencias:
        raise ValueError(
            "No hay tendencias disponibles."
        )

    guiones = []

    for numero, tendencia in enumerate(
        tendencias[:14], 1
    ):
        guiones.append(
            crear_guion(tendencia, numero)
        )

    os.makedirs("output", exist_ok=True)

    with open(
        OUTPUT_FILE, "w", encoding="utf-8"
    ) as archivo:
        json.dump(
            guiones,
            archivo,
            ensure_ascii=False,
            indent=4
        )

    print(
        f"Guiones generados: {len(guiones)}"
    )


if __name__ == "__main__":
    generar_guiones()
