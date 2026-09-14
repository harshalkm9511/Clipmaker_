import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from app.api import deps
from app.services.rendering_delivery_client import (
    RenderingDeliveryClient,
    RenderingDeliveryError,
)


router = APIRouter()

@router.get("/download/{clip_id}")
def download_clip(
    clip_id: str,
    _db=Depends(deps.get_db),
    # Skipping auth here to allow simple <video src=""> tags, in production use signed URLs
):
    try:
        clip = RenderingDeliveryClient().get_clip(clip_id)
    except RenderingDeliveryError as error:
        raise HTTPException(status_code=error.status_code, detail=error.detail) from error
    if not clip or not clip.get("file_path") or not os.path.exists(clip["file_path"]):
        raise HTTPException(status_code=404, detail="Clip file not found")

    return FileResponse(
        clip["file_path"],
        media_type="video/mp4",
        filename=os.path.basename(clip["file_path"]),
    )
