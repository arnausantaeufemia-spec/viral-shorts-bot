
import json
import os
import subprocess

OUTPUT = "output/videos"
INPUT = "output/guiones.json"

def crear_video(guion, numero):
    os.makedirs(OUTPUT, exist_ok=True)

    texto = guion["gancho"] + "\n" + guion["tema"]

    text_file = f"{OUTPUT}/text_{numero}.txt"
    video_file = f"{OUTPUT}/short_{numero}.mp4"

    with open(text_file, "w", encoding="utf-8") as archivo:
        archivo.write(texto)

    comando = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=#10182b:s=1080x1920:d=15:r=30",
        "-vf",
        "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
        f"textfile={text_file}:"
        "fontcolor=white:fontsize=75:"
        "x=(w-text_w)/2:y=(h-text_h)/2:"
        "box=1:boxcolor=#263c65@0.9:boxborderw=35",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-an",
        video_file
    ]

    subprocess.run(comando, check=True)

    print("Vídeo creado:", video_file)


def generar_videos():
    with open(INPUT, "r", encoding="utf-8") as archivo:
        guiones = json.load(archivo)

    for i, guion in enumerate(guiones[:1], 1):
        crear_video(guion, i)


if __name__ == "__main__":
    generar_videos()
