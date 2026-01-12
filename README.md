# Karaoke Generator Platform

A production-ready web application that generates karaoke tracks from YouTube videos using AI-powered vocal removal and lyric transcription.

## Features

- 🎵 Download audio from YouTube videos
- 🤖 AI-powered vocal separation using **HDemucs** (via Torchaudio)
- 🎤 Automatic lyric transcription with **Whisper Large v3**
- 🎬 Optional karaoke video rendering with synced subtitles
- ⚡ Asynchronous processing with **Celery + Redis**
- 🎨 Modern Streamlit UI with real-time progress tracking

## Architecture

- **Frontend**: Streamlit (UI)
- **Backend**: Python with Celery workers
- **AI Models**: 
  - **HDemucs**: Local high-quality source separation
  - **Whisper**: High-accuracy speech-to-text transcription
- **Queue**: Redis + Celery
- **Storage**: Local filesystem with automatic cleanup

## Quick Start

### Prerequisites

- Python 3.10+ (Recommended 3.12 for best compatibility)
- FFmpeg (Required for audio/video processing)
- Redis Server
- NVIDIA GPU (Optional, but recommended for speed)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/Anantdadhich/karaoke-generator.git
cd karaoke-generator
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables (Create a `.env` file):
```bash
REDIS_URL="redis://localhost:6379/0"
```

### Running Locally

1. Start Redis server:
```bash
redis-server
```

2. Start Celery worker (in a separate terminal):
```bash
source venv/bin/activate
celery -A workers.tasks worker --loglevel=info
```

3. Start Streamlit app (in another terminal):
```bash
source venv/bin/activate
streamlit run app.py
```

4. Open http://localhost:8501 in your browser

## Project Structure

```
karaoke-generator/
├── app.py                 # Streamlit frontend
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── pipeline/              # AI processing pipeline
│   ├── download.py        # YouTube audio extraction
│   ├── audio.py           # Audio conversion (WAV)
│   ├── separation.py      # HDemucs Vocal Separation (Active)
│   ├── transcription.py   # Whisper Transcription
│   ├── subtitles.py       # VTT Subtitle generation
│   ├── render.py          # Video rendering with FFmpeg
│   └── pipeline.py        # Pipeline orchestrator
├── workers/               # Celery task management
│   ├── tasks.py           # Worker task definitions
│   └── worker.py          # Celery app initialization
└── storage/               # Temporary and Output files
```

## How it Works

1. **Extraction**: `yt-dlp` extracts the highest quality audio from the YouTube link.
2. **Separation**: A local **HDemucs** model separates the audio into four stems (drums, bass, other, vocals). We combine the first three to create the instrumental.
3. **Transcription**: The isolated vocal track is processed by **OpenAI Whisper** to generate time-synced lyrics.
4. **Rendering**: FFmpeg combines the instrumental audio with the generated lyrics to create a synchronized karaoke video.

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions, please open a GitHub issue or contact the maintainers.
