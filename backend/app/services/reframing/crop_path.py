def generate_crop_expression(track: list, video_width: int, video_height: int) -> str:
    """
    Generates a dynamic FFmpeg crop expression for the X coordinate.
    Since we are going 9:16, the height is full video_height, and width is video_height * 9/16.
    """
    target_w = int(video_height * 9 / 16)
    target_h = video_height
    
    max_x = video_width - target_w
    
    if not track:
        # Default center crop
        return f"crop={target_w}:{target_h}:(in_w-out_w)/2:0"
        
    # We shift timestamps relative to 0 because this filter will be applied after -ss
    start_time = track[0]["time"]
    
    keyframes = []
    for pt in track:
        rel_t = pt["time"] - start_time
        cx_pixels = pt["x"] * video_width
        crop_x = cx_pixels - (target_w / 2.0)
        crop_x = max(0, min(max_x, crop_x)) # Clamp
        
        keyframes.append((rel_t, crop_x))
        
    if len(keyframes) <= 1:
        x_val = int(keyframes[0][1]) if keyframes else int((video_width - target_w) / 2)
        return f"crop={target_w}:{target_h}:{x_val}:0"
        
    # Build expression
    # x='if(lt(t, 0.5), m*t+c, if(lt(t, 1.0), ... , last_val))'
    expr = ""
    for i in range(len(keyframes) - 1):
        t1, x1 = keyframes[i]
        t2, x2 = keyframes[i+1]
        dt = t2 - t1
        if dt <= 0:
            dt = 0.001
        
        slope = (x2 - x1) / dt
        # segment: x1 + (t - t1)*slope
        # Make sure not to use decimals excessively if not needed, but floats are fine
        seg_expr = f"{x1:.2f}+((t-{t1:.2f})*{slope:.2f})"
        
        if i == 0:
            expr = f"if(lt(t,{t2:.2f}),{seg_expr},"
        else:
            expr += f"if(lt(t,{t2:.2f}),{seg_expr},"
            
    # Add the final value for t > last keyframe
    expr += f"{keyframes[-1][1]:.2f}"
    
    # Close all parentheses
    expr += ")" * (len(keyframes) - 1)
    
    return f"crop={target_w}:{target_h}:'{expr}':0"
