import os
import sys
import json
import uuid
import time
import subprocess
import logging
import urllib.request

# Setup paths so we can import app modules directly
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, backend_dir)

from app.core.database import SessionLocal
from app.models import User, Project, Video, ProcessingJob, Clip, Transcript, TranscriptSegment, TranscriptWord
from app.workers.tasks import process_video_task

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("e2e_pipeline_test")

def verify_environment():
    logger.info("=== VERIFYING ENVIRONMENT ===")
    
    # 1. FFmpeg & FFprobe
    try:
        subprocess.run(["ffmpeg", "-version"], check=True, capture_output=True)
        logger.info("FFmpeg: Installed")
    except Exception as e:
        logger.error(f"FFmpeg not found: {e}")
        return False
        
    try:
        subprocess.run(["ffprobe", "-version"], check=True, capture_output=True)
        logger.info("FFprobe: Installed")
    except Exception as e:
        logger.error(f"FFprobe not found: {e}")
        return False
        
    # 2. Database
    from sqlalchemy import text
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        logger.info("PostgreSQL: Reachable")
    except Exception as e:
        logger.error(f"PostgreSQL connection failed: {e}")
        return False
    finally:
        db.close()
        
    # 3. Redis (Check via celery broker url)
    import redis
    try:
        redis_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
        r = redis.from_url(redis_url)
        r.ping()
        logger.info("Redis: Reachable")
    except Exception as e:
        logger.error(f"Redis connection failed: {e}")
        return False
        
    # 4. Storage Directories
    storage_path = os.environ.get("STORAGE_PATH", "./storage_data")
    if not os.path.exists(storage_path):
        os.makedirs(storage_path, exist_ok=True)
    if not os.access(storage_path, os.W_OK):
        logger.error(f"Storage directory {storage_path} is not writable.")
        return False
        
    logger.info("Environment verified successfully.\n")
    return True

def setup_test_data(db, video_file_path):
    logger.info("=== SETTING UP TEST DATA ===")
    
    # Create test user
    user = db.query(User).filter(User.email == "test_e2e@example.com").first()
    if not user:
        # Avoid passlib depending on bcrypt version in tests by using a fake hash
        user = User(email="test_e2e@example.com", hashed_password="fake")
        db.add(user)
        db.commit()
        
    # Create test project
    project = db.query(Project).filter(Project.name == "E2E Test Project").first()
    if not project:
        project = Project(name="E2E Test Project", user_id=user.id)
        db.add(project)
        db.commit()
        
    # Create test video entry
    video = Video(
        project_id=project.id,
        filename="test_video.mp4",
        file_path=video_file_path
    )
    db.add(video)
    db.commit()
    
    # Create test job
    job_id = str(uuid.uuid4())
    job = ProcessingJob(
        id=job_id,
        video_id=video.id,
        status="pending",
        custom_instruction="Find interesting moments."
    )
    db.add(job)
    db.commit()
    
    logger.info(f"Test Video ID: {video.id}")
    logger.info(f"Test Job ID: {job_id}")
    return video.id, job_id

def validate_clip(clip_path):
    if not os.path.exists(clip_path):
        return False, "File does not exist"
        
    size = os.path.getsize(clip_path)
    if size == 0:
        return False, "File size is 0 bytes"
        
    # Verify streams with ffprobe
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height,duration", "-of", "json", clip_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        
        streams = data.get("streams", [])
        has_video = False
        has_audio = False
        width, height = 0, 0
        
        for s in streams:
            if s.get("codec_type") == "video":
                has_video = True
                width = s.get("width", 0)
                height = s.get("height", 0)
            if s.get("codec_type") == "audio":
                has_audio = True
                
        if not has_video:
            return False, "No video stream"
        if not has_audio:
            return False, "No audio stream"
            
        # Verify vertical reframing (9:16)
        if width > height:
            return False, f"Clip is not vertical (Resolution: {width}x{height})"
            
        return True, "Valid vertical clip"
        
    except Exception as e:
        return False, f"FFprobe failed: {e}"

def generate_report(job_id, db, start_time):
    logger.info("=== GENERATING PIPELINE DIAGNOSTIC REPORT ===")
    
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    clips = db.query(Clip).filter(Clip.job_id == job_id).all()
    
    total_time = time.time() - start_time
    
    report = {
        "job_id": job_id,
        "status": job.status,
        "error_message": job.error_message,
        "total_time_seconds": round(total_time, 2),
        "clips_generated": len(clips),
        "clips": []
    }
    
    for c in clips:
        valid, msg = validate_clip(c.file_path)
        
        # Check if subtitle ASS file was cleaned up
        ass_path = c.file_path.replace(".mp4", ".ass")
        ass_cleaned = not os.path.exists(ass_path)
        
        report["clips"].append({
            "id": c.id,
            "category": c.category,
            "score": c.score,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "duration": round(c.end_time - c.start_time, 2),
            "file_path": c.file_path,
            "is_valid_mp4": valid,
            "validation_msg": msg,
            "ass_cleaned_up": ass_cleaned
        })
        
    debug_dir = os.path.join(os.environ.get("STORAGE_PATH", "./storage_data"), "debug_reports")
    os.makedirs(debug_dir, exist_ok=True)
    report_path = os.path.join(debug_dir, f"e2e_report_{job_id}.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
        
    logger.info(f"Diagnostic report saved to: {report_path}")
    return report

def get_test_video(path):
    if not os.path.exists(path):
        logger.info(f"Downloading sample video to {path}...")
        # W3Schools Big Buck Bunny is public domain and fast to download.
        url = "https://www.w3schools.com/html/mov_bbb.mp4"
        urllib.request.urlretrieve(url, path)
        logger.info("Download complete.")
        
    # Since W3Schools video doesn't have much dialog, let's create a silent video 
    # but wait, the pipeline requires speech for Whisper to pick up subtitles!
    # If the video has no speech, Whisper outputs nothing, which means Subtitles generation
    # has nothing to do, which means clip text is empty.
    # The pipeline handles it gracefully, but it's not a full test of Subtitles.
    # We will test what we can.
    return path

def run_e2e_test():
    storage_path = os.environ.get("STORAGE_PATH", "./storage_data")
    video_file_path = os.path.join(storage_path, "test_video.mp4")
    
    get_test_video(video_file_path)
        
    if not verify_environment():
        logger.error("Environment verification failed. Aborting E2E test.")
        sys.exit(1)
        
    db = SessionLocal()
    
    # 1. Setup
    video_id, job_id = setup_test_data(db, video_file_path)
    
    # 2. Execute pipeline
    logger.info("=== STARTING FULL PIPELINE PROCESSING ===")
    start_time = time.time()
    
    try:
        # Run the celery task synchronously
        process_video_task(job_id)
        logger.info("Pipeline execution completed without unhandled exceptions.")
    except Exception as e:
        logger.error(f"Pipeline execution crashed: {e}")
        
    # 3. Validate
    report = generate_report(job_id, db, start_time)
    
    # 4. Evaluate Success
    logger.info("=== FINAL PIPELINE EVALUATION ===")
    if report["status"] == "completed" and report["clips_generated"] > 0:
        all_valid = all(c["is_valid_mp4"] for c in report["clips"])
        if all_valid:
            logger.info("✅ SUCCESS: The app successfully generated real, playable short-form clips end-to-end!")
            logger.info(f"Output clips: {[c['file_path'] for c in report['clips']]}")
            sys.exit(0)
        else:
            logger.error("❌ FAILURE: Clips were generated but failed validation (invalid MP4s or not vertical).")
            for c in report["clips"]:
                if not c["is_valid_mp4"]:
                    logger.error(f"Clip {c['file_path']} failed: {c['validation_msg']}")
            sys.exit(1)
    else:
        logger.error(f"❌ FAILURE: Pipeline did not complete successfully or no clips were generated.")
        logger.error(f"Job Status: {report['status']}")
        if report['error_message']:
            logger.error(f"Error Message: {report['error_message']}")
        sys.exit(1)

if __name__ == "__main__":
    run_e2e_test()
