
import json
import os
import re
import wave
import shutil
import subprocess
from pathlib import Path

INPUT_FILE = Path("output/guiones.json")
OUTPUT_DIR = Path("output/videos")
VOICE = Path("voices/es_ES-davefx-medium.onnx")
TEMP_DIR = OUTPUT_DIR / "temp"


def ejecutar_piper(texto, archivo_audio):
    subprocess.run(
        [
            "piper",
            "--model", str(VOICE),
            "--output_file", str(archivo_audio)
        ],
        input=texto,
        text=True,
        encoding="utf-8",
        check=True
    )


def dividir_frases(texto):
    frases = re.split(r"(?<=[.!?])\s+", texto.strip())
    return [f.strip() for f in frases if f.strip()]


def duracion_audio(archivo):
    with wave.open(str(archivo), "rb") as audio:
        return audio.getnframes() / audio.getframerate()


def unir_audios(archivos, destino):
    with wave.open(str(archivos[0]), "rb") as primero:
        parametros = primero.getparams()

    with wave.open(str(destino), "wb") as salida:
        salida.setnchannels(parametros.nchannels)
        salida.setsampwidth(parametros.sampwidth)
        salida.setframerate(parametros.framerate)

        for archivo in archivos:
            with wave.open(str(archivo), "rb") as entrada:
                if entrada.getparams()[:3] != parametros[:3]:
                    raise ValueError("Los audios tienen formatos diferentes.")

                salida.writeframes(
                    entrada.readframes(entrada.getnframes())
                )


def formato_tiempo(ms):
    horas = ms // 3600000
    minutos = (ms % 3600000) // 60000
    segundos = (ms % 60000) // 1000
    milisegundos = ms % 1000

    return (
        f"{horas:02}:{minutos:02}:"
        f"{segundos:02},{milisegundos:03}"
    )


def crear_subtitulos(frases, duraciones, archivo_srt):
    tiempo = 0
    bloques = []

    for numero, (frase, duracion) in enumerate(
        zip(frases, duraciones), 1
    ):
        inicio = tiempo
        fin = tiempo + round(duracion * 1000)

        bloques.append(
            f"{numero}\n"
            f"{formato_tiempo(inicio)} --> "
            f"{formato_tiempo(fin)}\n"
            f"{frase}\n"
        )

        tiempo = fin

    archivo_srt.write_text(
        "\n".join(bloques),
        encoding="utf-8"
    )


def crear_video(guion, numero):
    if not VOICE.exists():
        raise FileNotFoundError(
            f"No se encuentra el modelo de voz: {VOICE}"
        )

    narracion = guion.get("narracion", "").strip()

    if not narracion:
        raise ValueError("El guion no contiene narración.")

    frases = dividir_frases(narracion)

    if not frases:
        raise ValueError("No hay frases para narrar.")

    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    archivos_audio = []
    duraciones = []

    print("Generando voz en español...")

    for i, frase in enumerate(frases):
        audio = TEMP_DIR / f"frase_{numero}_{i}.wav"

        ejecutar_piper(frase, audio)

        archivos_audio.append(audio)
        duraciones.append(duracion_audio(audio))

    audio_final = OUTPUT_DIR / f"audio_{numero}.wav"
    archivo_srt = OUTPUT_DIR / f"subtitles_{numero}.srt"
    video_final = OUTPUT_DIR / f"short_{numero}.mp4"

    unir_audios(archivos_audio, audio_final)

    crear_subtitulos(
        frases,
        duraciones,
        archivo_srt
    )

    print("Creando vídeo vertical...")

    estilo = (
        "FontName=DejaVu Sans,"
        "FontSize=18,"
        "Bold=1,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BorderStyle=1,"
        "Outline=3,"
        "Shadow=1,"
        "Alignment=2,"
        "MarginV=260"
    )

    filtro = (
        f"subtitles={archivo_srt}:"
        f"force_style='{estilo}'"
    )

    comando = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=#10182b:s=1080x1920:r=30",
        "-i", str(audio_final),
        "-vf", filtro,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(video_final)
    ]

    subprocess.run(comando, check=True)

    print("Vídeo creado:", video_final)


def generar_videos():
    if not INPUT_FILE.exists():
        raise FileNotFoundError("No existe output/guiones.json")

    with open(INPUT_FILE, "r", encoding="utf-8") as archivo:
        guiones = json.load(archivo)

    if not guiones:
        raise ValueError("No hay guiones disponibles.")

    for numero, guion in enumerate(guiones[:1], 1):
        crear_video(guion, numero)

    shutil.rmtree(TEMP_DIR, ignore_errors=True)

    print("Proceso de vídeo terminado correctamente.")


if __name__ == "__main__":
    generar_videos()
