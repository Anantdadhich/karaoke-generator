import subprocess
import os
from config import SAMPLE_RATE, AUDIO_FORMAT, TEMP_DIR, FFMPEG_PATH
import logging

logger = logging.getLogger(__name__)

def convert_to_wav(input_path: str) -> str:
    """
    Converts audio file to WAV format using FFmpeg.
    Returns the path to the converted file.
    """
    try:
        output_path = os.path.join(TEMP_DIR, os.path.splitext(os.path.basename(input_path))[0] + '.wav')

        cmd = [
            FFMPEG_PATH,
            '-i', input_path,
            '-ar', str(SAMPLE_RATE),
            '-ac', '2',  # Stereo
            '-y',  # Overwrite
            output_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        logger.info(f"Converted audio to WAV: {output_path}")
        return output_path
    except subprocess.CalledProcessError as e:
        logger.error(f"FFmpeg conversion failed: {e.stderr}")
        raise
