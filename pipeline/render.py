import subprocess
import os
from config import OUTPUT_DIR, FFMPEG_PATH
import logging

logger = logging.getLogger(__name__)

def render_karaoke_video(instrumental_path: str, subtitles_path: str, filename_base: str) -> str:
    """
    Renders karaoke video with synced subtitles using FFmpeg.
    Returns the path to the rendered video.
    """
    try:
        output_path = os.path.join(OUTPUT_DIR, filename_base + '_karaoke.mp4')

        cmd = [
            FFMPEG_PATH,
            '-i', instrumental_path,
            '-vf', f"subtitles={subtitles_path}:force_style='FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000'",
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-y',  # Overwrite
            output_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info(f"Rendered karaoke video: {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        logger.error(f"Video rendering failed: {e.stderr}")
        raise
