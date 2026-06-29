from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class ClipBase(BaseModel):
    category: str
    score: int
    start_time: float
    end_time: float
    reason: str
    file_path: Optional[str]

class Clip(ClipBase):
    id: str
    job_id: str
    created_at: datetime
    class Config:
        orm_mode = True
        from_attributes = True

class JobBase(BaseModel):
    custom_instruction: Optional[str] = None

class Job(JobBase):
    id: str
    video_id: str
    status: str
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    clips: List[Clip] = []
    class Config:
        orm_mode = True
        from_attributes = True

class VideoBase(BaseModel):
    filename: str

class Video(VideoBase):
    id: str
    project_id: str
    uploaded_at: datetime
    jobs: List[Job] = []
    class Config:
        orm_mode = True
        from_attributes = True

class ProjectBase(BaseModel):
    name: str

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: str
    user_id: str
    created_at: datetime
    videos: List[Video] = []
    class Config:
        orm_mode = True
        from_attributes = True

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    created_at: datetime
    class Config:
        orm_mode = True
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
