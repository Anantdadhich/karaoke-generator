from celery import Celery
from pipeline.pipeline import run_karaoke_pipeline
from config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND, CELERY_TIMEZONE, CELERY_TASK_TRACK_STARTED, CELERY_TASK_TIME_LIMIT, CELERY_TASK_SOFT_TIME_LIMIT
import logging

logger = logging.getLogger(__name__)

# Initialize Celery app
app = Celery('karaoke_generator',
             broker=CELERY_BROKER_URL,
             backend=CELERY_RESULT_BACKEND,
             timezone=CELERY_TIMEZONE,
             task_track_started=CELERY_TASK_TRACK_STARTED,
             task_time_limit=CELERY_TASK_TIME_LIMIT,
             task_soft_time_limit=CELERY_TASK_SOFT_TIME_LIMIT)

@app.task(bind=True)
def process_karaoke_job(self, youtube_url: str, generate_video: bool = False):
    """
    Celery task to process karaoke generation.
    Updates progress and returns result paths.
    """
    try:
        def update_progress(progress, status):
            self.update_state(state='PROGRESS', meta={'progress': progress, 'status': status})

        # Run pipeline with progress callback
        result = run_karaoke_pipeline(youtube_url, generate_video, update_progress)

        return result
    except Exception as e:
        logger.error(f"Task failed: {str(e)}")
        self.update_state(state='FAILURE', meta={'error': str(e)})
        raise e
