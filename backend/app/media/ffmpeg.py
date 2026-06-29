import subprocess
import logging
import time
from typing import List

logger = logging.getLogger(__name__)

def run_ffmpeg(command: List[str], timeout: int = 3600) -> str:
    """Run FFmpeg command with structured logging and error handling."""
    start_time = time.time()
    cmd_str = " ".join(command)
    logger.info(f"FFmpeg START: {cmd_str}")
    
    try:
        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            text=True
        )
        
        execution_time = time.time() - start_time
        if process.returncode != 0:
            logger.error(f"FFmpeg ERROR after {execution_time:.2f}s: {process.stderr}")
            raise RuntimeError(f"FFmpeg failed with code {process.returncode}: {process.stderr}")
            
        logger.info(f"FFmpeg SUCCESS in {execution_time:.2f}s")
        return process.stderr
        
    except subprocess.TimeoutExpired as e:
        logger.error(f"FFmpeg TIMEOUT after {timeout}s: {cmd_str}")
        raise RuntimeError(f"FFmpeg timeout: {e}")
