
import json
import os
import subprocess
import textwrap

OUTPUT = "output/videos"

def crear_video(tema, numero):
    os.makedirs(OUTPUT, exist_ok=True)

    text = textwrap.fill(tema, width=22)

    text_file = f"{OUTPUT}/text_{numero}.txt"
    with open(text_file, "w", encoding="utf-8") as f:
        f.write(text)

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

    print("Vídeo creat:", video_file)


def generar_videos():
    with open("output/tendencias.json", encoding="utf-8") as f:
        datos = json.load(f)

    tendencias = datos["tendencias"][:3]

    for i, tendencia in enumerate(tendencias, 1):
        tema = tendencia["tema"]

        print("Creant vídeo sobre:", tema)

        crear_video(tema, i)


if __name__ == "__main__":
    generar_videos()
