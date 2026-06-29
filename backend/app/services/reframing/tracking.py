def _frange(start, end, step):
    times = []
    t = start
    while t <= end + (step*0.1): # handle float precision
        times.append(t)
        t += step
    return times

def interpolate_missing_detections(detections: list, start_time: float, end_time: float, sample_interval: float = 0.5):
    """
    Fill in missing timestamps where no face was detected by holding the last known position.
    If no detections at all, return centered track.
    """
    times = _frange(start_time, end_time, sample_interval)
    
    if not detections:
        # Default center crop if no faces detected
        return [{"time": t, "x": 0.5, "y": 0.5} for t in times]
        
    track = []
    # Sort detections by time just in case
    detections = sorted(detections, key=lambda d: d["time"])
    
    last_known = detections[0]
    
    for current_time in times:
        # Find exact or nearest detection for this timestamp
        matching = [d for d in detections if abs(d["time"] - current_time) < (sample_interval * 0.1)]
        if matching:
            last_known = matching[0]
        
        track.append({
            "time": current_time,
            "x": last_known["x"],
            "y": last_known["y"]
        })
        
    return track
