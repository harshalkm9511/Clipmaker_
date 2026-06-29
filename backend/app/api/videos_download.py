from fastapi.responses import FileResponse

@router.get("/download/{clip_id}")
def download_clip(
    clip_id: str,
    db: Session = Depends(deps.get_db),
    # Skipping auth here to allow simple <video src=""> tags, in production use signed URLs
):
    clip = db.query(Clip).filter(Clip.id == clip_id).first()
    if not clip or not clip.file_path or not os.path.exists(clip.file_path):
        raise HTTPException(status_code=404, detail="Clip file not found")
        
    return FileResponse(clip.file_path, media_type="video/mp4", filename=os.path.basename(clip.file_path))
