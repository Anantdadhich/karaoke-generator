import webvtt
from config import OUTPUT_DIR
import os
import logging

logger = logging.getLogger(__name__)

def generate_subtitles(transcription_result: dict, output_filename: str) -> str:
    """
    Converts Whisper transcription to WebVTT format.
    Returns the path to the .vtt file.
    """
    try:
        vtt = webvtt.WebVTT()

        for segment in transcription_result['segments']:
            start = segment['start']
            end = segment['end']
            text = segment['text'].strip()

            cue = webvtt.Caption(
                start=format_timestamp(start),
                end=format_timestamp(end),
                text=text
            )
            vtt.captions.append(cue)

        output_path = os.path.join(OUTPUT_DIR, output_filename + '.vtt')
        vtt.save(output_path)

        logger.info(f"Generated subtitles: {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Subtitle generation failed: {str(e)}")
        raise

def format_timestamp(seconds: float) -> str:
    """Formats seconds to HH:MM:SS.mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"
