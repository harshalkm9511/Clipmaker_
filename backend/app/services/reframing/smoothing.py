def smooth_track(track: list, window_size: int = 5):
    """
    Applies a moving average to smooth out the face tracking, avoiding jerky movements.
    """
    if not track or len(track) < window_size:
        return track
        
    smoothed = []
    for i in range(len(track)):
        start_idx = max(0, i - window_size // 2)
        end_idx = min(len(track), i + window_size // 2 + 1)
        
        window = track[start_idx:end_idx]
        avg_x = sum(d["x"] for d in window) / len(window)
        avg_y = sum(d["y"] for d in window) / len(window)
        
        smoothed.append({
            "time": track[i]["time"],
            "x": avg_x,
            "y": avg_y
        })
        
    return smoothed
