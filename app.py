import streamlit as st
import time
from workers.tasks import process_karaoke_job
from config import OUTPUT_DIR
import os

st.set_page_config(page_title="Karaoke Generator", page_icon="🎤", layout="wide")

st.title("🎤 Karaoke Generator Platform")
st.markdown("Generate karaoke tracks from YouTube videos with AI-powered vocal removal and lyric transcription.")

# Input section
with st.form("karaoke_form"):
    youtube_url = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...")
    generate_video = st.checkbox("Generate karaoke video with synced lyrics (optional)")
    submitted = st.form_submit_button("Generate Karaoke")

if submitted and youtube_url:
    # Submit job to Celery
    job = process_karaoke_job.delay(youtube_url, generate_video)
    st.session_state['job_id'] = job.id
    st.success(f"Job submitted! ID: {job.id}")

# Progress and results section
if 'job_id' in st.session_state:
    job_id = st.session_state['job_id']
    job = process_karaoke_job.AsyncResult(job_id)

    st.subheader("Job Progress")
    progress_bar = st.progress(0)
    status_text = st.empty()

    while not job.ready():
        # Poll for progress (in a real app, use WebSocket for real-time updates)
        try:
            progress = job.info.get('progress', 0) if job.info else 0
            status = job.info.get('status', 'Processing...') if job.info else 'Processing...'
        except:
            progress = 0
            status = 'Processing...'

        progress_bar.progress(progress / 100)
        status_text.text(status)
        time.sleep(2)

    # Job completed
    progress_bar.progress(100)
    if job.successful():
        result = job.result
        status_text.text("Job completed successfully!")

        # Display results
        st.subheader("Results")
        instrumental_path = result.get('instrumental')
        lyrics_path = result.get('lyrics')
        video_path = result.get('video')

        if instrumental_path and os.path.exists(instrumental_path):
            st.audio(instrumental_path, format='audio/wav')
            st.download_button("Download Instrumental", data=open(instrumental_path, 'rb'), file_name="instrumental.wav")

        if lyrics_path and os.path.exists(lyrics_path):
            with open(lyrics_path, 'r') as f:
                lyrics_content = f.read()
            st.text_area("Lyrics", lyrics_content, height=200)
            st.download_button("Download Lyrics (.vtt)", data=lyrics_content, file_name="lyrics.vtt")

        if video_path and os.path.exists(video_path):
            st.video(video_path)
            st.download_button("Download Karaoke Video", data=open(video_path, 'rb'), file_name="karaoke.mp4")

    else:
        status_text.text("Job failed. Please try again.")
        st.error(str(job.result))

# Footer
st.markdown("---")
st.markdown("Built with Streamlit, Celery, and AI models. GPU-accelerated for fast processing.")
