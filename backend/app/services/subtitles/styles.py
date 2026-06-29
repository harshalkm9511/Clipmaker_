def get_style_preset(preset_name: str) -> dict:
    """
    Returns ASS style configurations for various presets.
    ASS Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour,
                Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle,
                Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
    """
    
    # Modern short-form style: Bold, bottom-center alignment, clean outline
    shorts = {
        "Name": "Shorts",
        "Fontname": "Arial",
        "Fontsize": "24",
        "PrimaryColour": "&H00FFFFFF", # White
        "SecondaryColour": "&H000000FF",
        "OutlineColour": "&H00000000", # Black
        "BackColour": "&H80000000",    # Transparent black
        "Bold": "-1",                  # True
        "Italic": "0",
        "Underline": "0",
        "StrikeOut": "0",
        "ScaleX": "100",
        "ScaleY": "100",
        "Spacing": "0",
        "Angle": "0",
        "BorderStyle": "1",            # 1=Outline+drop shadow, 3=Opaque box
        "Outline": "2",
        "Shadow": "0",
        "Alignment": "2",              # 2=Bottom center
        "MarginL": "10",
        "MarginR": "10",
        "MarginV": "20",
        "Encoding": "1"
    }
    
    # Classic movie subtitle
    classic = shorts.copy()
    classic.update({
        "Name": "Classic",
        "Fontsize": "18",
        "Bold": "0",
        "Outline": "1",
        "MarginV": "15"
    })
    
    # Podcast: Larger, bolder, slightly higher
    podcast = shorts.copy()
    podcast.update({
        "Name": "Podcast",
        "Fontname": "Impact",
        "Fontsize": "28",
        "Outline": "3",
        "MarginV": "30"
    })
    
    presets = {
        "shorts": shorts,
        "classic": classic,
        "podcast": podcast
    }
    
    return presets.get(preset_name.lower(), shorts)

def format_style_line(style: dict) -> str:
    fields = [
        "Name", "Fontname", "Fontsize", "PrimaryColour", "SecondaryColour", "OutlineColour", "BackColour",
        "Bold", "Italic", "Underline", "StrikeOut", "ScaleX", "ScaleY", "Spacing", "Angle", "BorderStyle",
        "Outline", "Shadow", "Alignment", "MarginL", "MarginR", "MarginV", "Encoding"
    ]
    values = [str(style.get(f, "")) for f in fields]
    return "Style: " + ",".join(values)
