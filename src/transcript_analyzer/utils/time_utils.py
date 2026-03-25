def timestamp_to_seconds(timestamp: str) -> int:
    """Convert HH:MM:SS or MM:SS to total seconds."""
    parts = [int(p.split(".")[0].split(",")[0]) for p in timestamp.split(":")]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    elif len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return 0
 
 
def seconds_to_timestamp(seconds: int) -> str:
    """Convert total seconds to HH:MM:SS string."""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02}:{m:02}:{s:02}"