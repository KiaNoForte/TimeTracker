import time

def format_duration(total_seconds):
    """
    Converts a total number of seconds into an HH:MM:SS string format.
    """
    total_seconds = int(total_seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

# Example: format_duration(3661) -> "01:01:01"
