
import json
import os
import subprocess
import textwrap

OUTPUT = "output/videos"
INPUT = "output/guiones.json"

def crear_video(guion, numero):
    os.makedirs(OUTPUT, exist_ok=True)

    texto = (
        guion["gancho"] + "\n\n" +
        guion["tema"]
    )

    texto = textwrap.fill(texto, width=22)

    text_file = f"{OUTPUT}/text_{numero}.txt"

    with open(text_file, "w", encoding="utf-8") as f:
        f.write(texto)

    video_file = f"{OUTPUT}/short_{numero}.mp4"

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
    with open(INPUT, encoding="utf-8") as f:
        guiones = json.load(f)

    for i, guion in enumerate(guiones[:3], 1):
        crear_video(guion, i)


if __name__ == "__main__":
    generar_videos()
