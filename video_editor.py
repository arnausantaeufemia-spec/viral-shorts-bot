
import json
import os
import subprocess

OUTPUT = "output/videos"
INPUT = "output/guiones.json"
VOICE = "voices/es_ES-davefx-medium.onnx"


def ejecutar_piper(texto, archivo_audio):
    if not os.path.exists(VOICE):
        raise FileNotFoundError(
            f"No se encuentra el modelo de voz: {VOICE}"
        )

    subprocess.run(
        [
            "piper",
            "--model", VOICE,
            "--output_file", archivo_audio
        ],
        input=texto,
        text=True,
        encoding="utf-8",
        check=True
    )


def crear_video(guion, numero):
    os.makedirs(OUTPUT, exist_ok=True)

    narracion = guion["narracion"]
    gancho = guion["gancho"]
    tema = guion["tema"]

    archivo_audio = f"{OUTPUT}/audio_{numero}.wav"
    archivo_texto = f"{OUTPUT}/text_{numero}.txt"
    archivo_video = f"{OUTPUT}/short_{numero}.mp4"

    with open(archivo_texto, "w", encoding="utf-8") as archivo:
        archivo.write(f"{gancho}\n\n{tema}")

    print("Generando narración...")
    ejecutar_piper(narracion, archivo_audio)

    print("Creando vídeo con narración...")

    comando = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=#10182b:s=1080x1920:r=30:d=60",
        "-i", archivo_audio,
        "-vf",
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"textfile={archivo_texto}:"
        "fontcolor=white:fontsize=75:"
        "x=(w-text_w)/2:y=(h-text_h)/2:"
        "box=1:boxcolor=#263c65@0.9:boxborderw=35",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        archivo_video
    ]

    subprocess.run(comando, check=True)

    print("Vídeo creado:", archivo_video)


def generar_videos():
    with open(INPUT, "r", encoding="utf-8") as archivo:
        guiones = json.load(archivo)

    if not guiones:
        raise ValueError("No hay guiones disponibles.")

    for i, guion in enumerate(guiones[:1], 1):
        crear_video(guion, i)


if __name__ == "__main__":
    generar_videos()
