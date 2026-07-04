# Install: pip install pytubefix
# Also install ffmpeg and make sure it's on your PATH:
#   Windows: https://ffmpeg.org/download.html (add to PATH)
#   Mac: brew install ffmpeg
#   Linux: sudo apt install ffmpeg

import os
import subprocess
from pytubefix import YouTube
from pytubefix.cli import on_progress


def download_video():
    link = input("Enter the YouTube video link: ").strip()

    try:
        yt = YouTube(link, on_progress_callback=on_progress)

        print(f"Title: {yt.title}")
        print(f"Length: {yt.length} seconds")

        # Try to get a progressive stream at 1080p or higher first (rare, but some videos have it)
        stream = yt.streams.filter(progressive=True, res="1080p").first()

        if stream:
            print("Downloading Full HD (progressive, with audio)...")
            stream.download(filename="video_1080p.mp4")
            print("Done! Saved as video_1080p.mp4")
            return

        # Otherwise, get the best video-only stream (usually 1080p, 1440p, or 4K)
        video_stream = yt.streams.filter(adaptive=True, file_extension="mp4", only_video=True) \
                                  .order_by("resolution").desc().first()
        audio_stream = yt.streams.filter(adaptive=True, only_audio=True) \
                                  .order_by("abr").desc().first()

        # Fallback: if no adaptive audio stream found, try any audio-only stream
        if audio_stream is None:
            audio_stream = yt.streams.filter(only_audio=True) \
                              .order_by("abr").desc().first()

        if video_stream is None:
            print("No suitable video stream found.")
            return

        print(f"Best available resolution: {video_stream.resolution}")
        print("Downloading video (no audio)...")
        video_path = video_stream.download(filename="/home/hrh/downloads/video_only.mp4")

        if audio_stream is None:
            print("No suitable audio stream found.")
            return

        print("Downloading audio...")
        audio_path = audio_stream.download(filename="/home/hrh/downloads/audio_only.mp4")

        # download() may return None in some implementations/types; ensure we have str paths
        if not video_path or not isinstance(video_path, str):
            raise Exception("Failed to download video stream or returned invalid path")
        if not audio_path or not isinstance(audio_path, str):
            raise Exception("Failed to download audio stream or returned invalid path")

        output_filename = f"{yt.title}.mp4".replace("/", "-")
        print("Merging video and audio with ffmpeg...")

        subprocess.run([
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            output_filename,
        ], check=True)

        # Clean up temp files
        os.remove(video_path)
        os.remove(audio_path)

        print("Video Downloaded Successfully:", output_filename)

    except subprocess.CalledProcessError:
        print("ffmpeg merge failed. Make sure ffmpeg is installed and on your PATH.")
    except Exception as e:
        print("An error occurred:", e)


if __name__ == "__main__":
    download_video()