from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from app.models import Base
from app.core.database import engine

# Alembic handles schema migrations
# Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Video Clip Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api import router as api_router
app.include_router(api_router, prefix="/api")

@app.get("/")
def health_check():
    return {"status": "healthy"}
