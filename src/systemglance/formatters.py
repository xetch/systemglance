"""Output formatting utilities for systemglance."""

from typing import Union

# ANSI color codes
COLORS = {
    'reset': '\033[0m',
    'bold': '\033[1m',
    'dim': '\033[2m',
    'red': '\033[91m',
    'green': '\033[92m',
    'yellow': '\033[93m',
    'blue': '\033[94m',
    'magenta': '\033[95m',
    'cyan': '\033[96m',
    'white': '\033[97m',
}


def get_color_code(color_name: str) -> str:
    """Get ANSI color code by name."""
    return COLORS.get(color_name, COLORS['reset'])


def colorize(text: str, color: str) -> str:
    """Wrap text in ANSI color codes."""
    return f"{get_color_code(color)}{text}{COLORS['reset']}"


def format_bytes(bytes_value: Union[int, float], precision: int = 1) -> str:
    """Format bytes into human-readable string.
    
    Args:
        bytes_value: Number of bytes
        precision: Decimal places for the result
        
    Returns:
        Formatted string like '1.5 GB' or '256 MB'
    """
    if bytes_value < 0:
        return "Invalid"
    
    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
    unit_index = 0
    value = float(bytes_value)
    
    while value >= 1024 and unit_index < len(units) - 1:
        value /= 1024
        unit_index += 1
    
    if unit_index == 0:
        return f"{int(value)} {units[unit_index]}"
    
    return f"{value:.{precision}f} {units[unit_index]}"


def format_percentage(value: float, precision: int = 1) -> str:
    """Format a percentage value.
    
    Args:
        value: Percentage value (0-100)
        precision: Decimal places
        
    Returns:
        Formatted string like '45.5%'
    """
    return f"{value:.{precision}f}%"


def format_uptime(seconds: Union[int, float]) -> str:
    """Format uptime in seconds to human-readable string.
    
    Args:
        seconds: Uptime in seconds
        
    Returns:
        Formatted string like '2d 5h 30m'
    """
    seconds = int(seconds)
    
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or not parts:
        parts.append(f"{minutes}m")
    
    return " ".join(parts)


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate text to maximum length with suffix.
    
    Args:
        text: Text to truncate
        max_length: Maximum length including suffix
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def create_bar(percent: float, width: int = 20, filled_char: str = "█", 
               empty_char: str = "░", color: str = None) -> str:
    """Create a simple progress bar string.
    
    Args:
        percent: Percentage value (0-100)
        width: Total width of the bar
        filled_char: Character for filled portion
        empty_char: Character for empty portion
        color: Optional color name for filled portion
        
    Returns:
        Progress bar string
    """
    percent = max(0, min(100, percent))  # Clamp to 0-100
    filled_width = int((percent / 100) * width)
    empty_width = width - filled_width
    
    filled = filled_char * filled_width
    empty = empty_char * empty_width
    
    if color:
        filled = colorize(filled, color)
    
    return f"{filled}{empty}"
