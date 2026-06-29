import json
import time
import os
import logging
from typing import Any, Dict, List
from app.core.config import settings

logger = logging.getLogger("pipeline")

class PipelineLogger:
    def __init__(self, job_id: str, storage_path: str):
        self.job_id = job_id
        self.storage_path = storage_path
        self.start_time = time.time()
        self.stages = {}
        self.decisions = []
        self.rejected = []
        self.metadata = {}
        
        # Ensure log directory exists
        self.log_dir = os.path.join(storage_path, "logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self.log_file = os.path.join(self.log_dir, f"{job_id}_pipeline.json")

    def start_stage(self, stage_name: str):
        self.stages[stage_name] = {"start": time.time(), "end": None, "duration": 0}
        logger.info(f"Job {self.job_id} | Stage {stage_name} started.")

    def end_stage(self, stage_name: str):
        if stage_name in self.stages:
            self.stages[stage_name]["end"] = time.time()
            self.stages[stage_name]["duration"] = self.stages[stage_name]["end"] - self.stages[stage_name]["start"]
            logger.info(f"Job {self.job_id} | Stage {stage_name} finished in {self.stages[stage_name]['duration']:.2f}s")

    def log_decision(self, segment: Dict[str, Any], is_selected: bool, reason: str):
        decision = {
            "start": segment.get("start_time"),
            "end": segment.get("end_time"),
            "category": segment.get("category"),
            "scores": segment.get("evaluation", {}),
            "is_selected": is_selected,
            "reason": reason,
            "text_preview": segment.get("text", "")[:100] + "..."
        }
        if is_selected:
            self.decisions.append(decision)
        else:
            self.rejected.append(decision)

    def log_intermediate(self, key: str, data: Any):
        if settings.DEBUG:
            intermediate_file = os.path.join(self.log_dir, f"{self.job_id}_debug_{key}.json")
            with open(intermediate_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.debug(f"Job {self.job_id} | Intermediate data saved for {key}")

    def save_report(self):
        report = {
            "job_id": self.job_id,
            "total_duration": time.time() - self.start_time,
            "stages": self.stages,
            "selection_summary": {
                "selected_count": len(self.decisions),
                "rejected_count": len(self.rejected)
            },
            "decisions": self.decisions,
            "rejected_segments": self.rejected
        }
        
        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Job {self.job_id} | Pipeline report saved to {self.log_file}")
        return self.log_file
