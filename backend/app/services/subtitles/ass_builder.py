def format_time(seconds: float) -> str:
    """Format seconds into ASS time string H:MM:SS.cs"""
    total_cs = int(round(seconds * 100))
    hours = total_cs // 360000
    minutes = (total_cs % 360000) // 6000
    secs = (total_cs % 6000) // 100
    cs = total_cs % 100
    return f"{hours}:{minutes:02d}:{secs:02d}.{cs:02d}"

def generate_ass_script(blocks: list, style_line: str, style_name: str) -> str:
    """Generate the full content of an ASS subtitle file."""
    script = [
        "[Script Info]",
        "Title: Clipmaker Subtitles",
        "ScriptType: v4.00+",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        style_line,
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"
    ]
    
    for block in blocks:
        start_str = format_time(block["start"])
        end_str = format_time(block["end"])
        text = block["text"]
        # Layer=0, MarginL=0, MarginR=0, MarginV=0 (uses style margins), Effect=None
        event = f"Dialogue: 0,{start_str},{end_str},{style_name},,0,0,0,,{text}"
        script.append(event)
        
    return "\n".join(script) + "\n"
