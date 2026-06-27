import yt_dlp

video_url = "https://youtu.be/5sEPzNrIkSA?si=kN4Kxx4E2E0IEdpY"

ydl_opts = {
    "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]",
    "merge_output_format": "mp4",
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([video_url])