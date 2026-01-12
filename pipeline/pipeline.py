from .download import download_audio
from .audio import convert_to_wav
from .separation import separate_vocals
from .transcription import transcribe_audio
from .subtitles import generate_subtitles
from .render import render_karaoke_video
import os
import logging

logger = logging.getLogger(__name__)

def run_karaoke_pipeline(youtube_url: str, generate_video: bool = False, progress_callback=None) -> dict:
    """
    Orchestrates the full karaoke generation pipeline.
    Returns a dict with paths to generated files.
    """
    try:
        filename_base = youtube_url.split('v=')[-1] if 'v=' in youtube_url else 'karaoke'

        if progress_callback:
            progress_callback(10, "Downloading audio...")
        # Step 1: Download audio
        logger.info("Starting audio download...")
        audio_path = download_audio(youtube_url)

        if progress_callback:
            progress_callback(30, "Converting to WAV...")
        # Step 2: Convert to WAV
        logger.info("Converting to WAV...")
        wav_path = convert_to_wav(audio_path)

        if progress_callback:
            progress_callback(50, "Separating vocals with Demucs...")
        # Step 3: Separate vocals
        logger.info("Separating vocals...")
        instrumental_path = separate_vocals(wav_path)

        if progress_callback:
            progress_callback(70, "Transcribing lyrics...")
        # Step 4: Transcribe lyrics
        logger.info("Transcribing lyrics...")
        transcription = transcribe_audio(instrumental_path)

        if progress_callback:
            progress_callback(90, "Generating subtitles...")
        # Step 5: Generate subtitles
        logger.info("Generating subtitles...")
        subtitles_path = generate_subtitles(transcription, filename_base)

        result = {
            'instrumental': instrumental_path,
            'lyrics': subtitles_path,
            'video': None
        }

        # Step 6: Render video (optional)
        if generate_video:
            if progress_callback:
                progress_callback(95, "Rendering karaoke video...")
            logger.info("Rendering karaoke video...")
            video_path = render_karaoke_video(instrumental_path, subtitles_path, filename_base)
            result['video'] = video_path

        if progress_callback:
            progress_callback(100, "Pipeline completed successfully")
        logger.info("Pipeline completed successfully")
        return result

    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")
        raise
