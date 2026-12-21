
import json
import re
import wave
import shutil
import random
import subprocess
from pathlib import Path

INPUT_FILE = Path("output/guiones.json")
OUTPUT_DIR = Path("output/videos")
VOICE = Path("voices/es_ES-davefx-medium.onnx")
TEMP_DIR = OUTPUT_DIR / "temp"

TOP_DIR = Path("assets/top")
BOTTOM_DIR = Path("assets/bottom")

EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}
MAX_VIDEOS = 14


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
    return [
        f.strip()
        for f in re.split(r"(?<=[.!?])\s+", texto.strip())
        if f.strip()
    ]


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
                    raise ValueError("Formatos de audio diferentes.")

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


def buscar_videos(carpeta):
    if not carpeta.exists():
        raise FileNotFoundError(
            f"No existe la carpeta: {carpeta}"
        )

    videos = [
        archivo for archivo in carpeta.iterdir()
        if archivo.is_file()
        and archivo.suffix.lower() in EXTENSIONS
    ]

    if not videos:
        raise RuntimeError(
            f"No hay vídeos dentro de {carpeta}"
        )

    return videos


def crear_video(guion, numero, videos_top, videos_bottom):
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

    video_top = random.choice(videos_top)
    video_bottom = random.choice(videos_bottom)

    print(f"Creando Short {numero}/14")
    print("Vídeo superior:", video_top.name)
    print("Vídeo inferior:", video_bottom.name)

    archivos_audio = []
    duraciones = []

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
        "[0:v]scale=1080:960:"
        "force_original_aspect_ratio=increase,"
        "crop=1080:960,setsar=1[top];"
        "[1:v]scale=1080:960:"
        "force_original_aspect_ratio=increase,"
        "crop=1080:960,setsar=1[bottom];"
        "[top][bottom]vstack=inputs=2,"
        "fps=30,"
        f"subtitles={archivo_srt.as_posix()}:"
        f"force_style='{estilo}'[final]"
    )

    comando = [
        "ffmpeg", "-y",
        "-stream_loop", "-1",
        "-i", str(video_top),
        "-stream_loop", "-1",
        "-i", str(video_bottom),
        "-i", str(audio_final),
        "-filter_complex", filtro,
        "-map", "[final]",
        "-map", "2:a:0",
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

    print("Short creado:", video_final)


def generar_videos():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "No existe output/guiones.json"
        )

    with open(
        INPUT_FILE, "r", encoding="utf-8"
    ) as archivo:
        guiones = json.load(archivo)

    if not guiones:
        raise ValueError("No hay guiones disponibles.")

    videos_top = buscar_videos(TOP_DIR)
    videos_bottom = buscar_videos(BOTTOM_DIR)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for numero, guion in enumerate(
        guiones[:MAX_VIDEOS], 1
    ):
        crear_video(
            guion,
            numero,
            videos_top,
            videos_bottom
        )

    shutil.rmtree(TEMP_DIR, ignore_errors=True)

    print(
        f"Proceso terminado: {min(len(guiones), MAX_VIDEOS)} Shorts."
    )


if __name__ == "__main__":
    generar_videos()
