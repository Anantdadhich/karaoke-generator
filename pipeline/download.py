import yt_dlp
import os
from config import TEMP_DIR
import logging

logger = logging.getLogger(__name__)

def download_audio(youtube_url: str) -> str:
    """
    Downloads audio from YouTube URL using yt-dlp.
    Returns the path to the downloaded audio file.
    """
    try:
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(TEMP_DIR, '%(id)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            audio_path = ydl.prepare_filename(info).replace('.webm', '.mp3').replace('.m4a', '.mp3')

        logger.info(f"Downloaded audio to {audio_path}")
        return audio_path
    except Exception as e:
        logger.error(f"Failed to download audio: {str(e)}")
        raise
