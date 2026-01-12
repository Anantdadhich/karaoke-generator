import os
import torch
import torchaudio
from torchaudio.pipelines import HDEMUCS_HIGH_MUSDB_PLUS
import soundfile as sf
from config import TEMP_DIR
import logging

logger = logging.getLogger(__name__)

# Global model cache to avoid reloading
_model = None
_device = None

def _get_model():
    """Load and cache the HDemucs model."""
    global _model, _device
    if _model is None:
        logger.info("Loading HDemucs model (first time, this may take a moment)...")
        _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        bundle = HDEMUCS_HIGH_MUSDB_PLUS
        _model = bundle.get_model().to(_device)
        _model.eval()
        logger.info(f"HDemucs model loaded on {_device}")
    return _model, _device

def separate_vocals(input_path: str) -> str:
    """
    Separate vocals using torchaudio's HDemucs for high-quality music source separation.
    Returns the path to the instrumental track (no vocals).
    """
    try:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        final_output_path = os.path.join(TEMP_DIR, base_name + '_instrumental.wav')
        
        logger.info(f"Running HDemucs vocal separation on {input_path}")
        
        # Load audio
        waveform, sample_rate = torchaudio.load(input_path)
        
        # Resample to 44100 Hz if needed (HDemucs expects 44.1kHz)
        if sample_rate != 44100:
            resampler = torchaudio.transforms.Resample(orig_freq=sample_rate, new_freq=44100)
            waveform = resampler(waveform)
            sample_rate = 44100
        
        # Ensure stereo (HDemucs expects stereo input)
        if waveform.shape[0] == 1:
            waveform = waveform.repeat(2, 1)
        elif waveform.shape[0] > 2:
            waveform = waveform[:2, :]
        
        # Get model
        model, device = _get_model()
        
        # Add batch dimension and move to device
        waveform = waveform.unsqueeze(0).to(device)
        
        # Separate sources
        with torch.no_grad():
            # HDemucs outputs: drums, bass, other, vocals
            sources = model(waveform)
        
        # Sources shape: [batch, 4, channels, samples]
        # Index 3 is vocals, we want everything except vocals (instrumental)
        drums = sources[0, 0]   # drums
        bass = sources[0, 1]    # bass
        other = sources[0, 2]   # other instruments
        # vocals = sources[0, 3]  # vocals (we exclude this)
        
        # Combine non-vocal sources for instrumental
        instrumental = drums + bass + other
        
        # Move back to CPU and save
        instrumental = instrumental.cpu()
        
        # Save as WAV
        torchaudio.save(final_output_path, instrumental, sample_rate)
        
        logger.info(f"HDemucs vocal separation completed, instrumental saved to {final_output_path}")
        return final_output_path

    except Exception as e:
        logger.error(f"HDemucs vocal separation failed: {str(e)}")
        logger.warning("Falling back to basic vocal reduction")
        return _basic_vocal_reduction(input_path)

def _basic_vocal_reduction(input_path: str) -> str:
    """
    Basic vocal removal using center channel removal (vocals are often centered in stereo).
    This is a simple but effective technique for many songs.
    """
    try:
        import numpy as np
        
        # Load audio
        waveform, sample_rate = torchaudio.load(input_path)
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_path = os.path.join(TEMP_DIR, base_name + '_instrumental.wav')
        
        # If stereo, use center channel removal technique
        if waveform.shape[0] >= 2:
            left = waveform[0].numpy()
            right = waveform[1].numpy()
            
            # Vocals are typically centered (same in both channels)
            # Subtracting channels removes centered content
            instrumental = left - right
            
            # Normalize to prevent clipping
            max_val = np.abs(instrumental).max()
            if max_val > 0:
                instrumental = instrumental / max_val * 0.95
            
            # Convert back to stereo (duplicate the mono result)
            instrumental_tensor = torch.tensor(instrumental).float().unsqueeze(0)
            instrumental_tensor = instrumental_tensor.repeat(2, 1)
        else:
            # Mono audio - can't do center removal, just return original
            logger.warning("Mono audio detected, center removal not possible")
            instrumental_tensor = waveform
        
        torchaudio.save(output_path, instrumental_tensor, sample_rate)
        
        logger.info(f"Applied basic vocal reduction, instrumental saved to {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Basic vocal reduction also failed: {str(e)}")
        raise
