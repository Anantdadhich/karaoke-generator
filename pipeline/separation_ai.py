import torch
import numpy as np
from demucs import pretrained
from demucs.apply import apply_model
from config import TEMP_DIR, DEVICE
import os
import logging

logger = logging.getLogger(__name__)

def separate_vocals(input_path: str) -> str:
    """
    Separate vocals from audio using Demucs v4 (htdemucs model).
    Returns path to instrumental track (no vocals).
    """
    try:
        logger.info("Loading Demucs htdemucs model...")

        # Load the pre-trained htdemucs model (Demucs v4)
        model = pretrained.get_model('htdemucs')
        model.to(DEVICE)

        logger.info("Starting vocal separation with Demucs...")

        # Apply the model to separate sources
        # htdemucs separates into: drums, bass, other, vocals
        sources = apply_model(model, input_path, device=DEVICE)

        # Extract the instrumental parts (everything except vocals)
        # sources[0] = drums, sources[1] = bass, sources[2] = other, sources[3] = vocals
        instrumental = sources[0] + sources[1] + sources[2]  # drums + bass + other = instrumental

        # Save the instrumental track
        output_path = os.path.join(TEMP_DIR, os.path.splitext(os.path.basename(input_path))[0] + '_instrumental.wav')

        # Save as WAV with proper sample rate
        import soundfile as sf
        sf.write(output_path, instrumental.T, 44100)

        logger.info(f"Demucs vocal separation completed: {output_path}")
        return output_path

    except Exception as e:
        logger.error(f"Demucs vocal separation failed: {str(e)}")
        raise
