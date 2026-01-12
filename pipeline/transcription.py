import whisper
import torch
from config import DEVICE, WHISPER_MODEL
import logging

logger = logging.getLogger(__name__)

def transcribe_audio(audio_path: str) -> dict:
    """
    Transcribes audio using OpenAI Whisper Large v3.
    Returns transcription result with timestamps.
    """
    try:
        # Load Whisper model
        model = whisper.load_model(WHISPER_MODEL, device=DEVICE)

        # Transcribe with timestamps
        result = model.transcribe(audio_path, verbose=False)

        logger.info(f"Transcription completed for {audio_path}")
        return result
    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        raise
