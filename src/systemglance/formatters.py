"""Formatters for rendering visual elements in the terminal."""

from typing import Tuple


class Colors:
    """ANSI color codes for terminal output."""
    
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"
    DIM = "\033[2m"


def get_color_for_percentage(percentage: float) -> str:
    """Get appropriate color based on usage percentage.
    
    Args:
        percentage: Usage percentage (0-100)
        
    Returns:
        ANSI color code string
    """
    if percentage >= 90:
        return Colors.RED
    elif percentage >= 70:
        return Colors.YELLOW
    elif percentage >= 50:
        return Colors.CYAN
    else:
        return Colors.GREEN


def format_progress_bar(
    percentage: float,
    width: int = 30,
    fill_char: str = "█",
    empty_char: str = "░",
    show_percentage: bool = True,
    colorize: bool = True
) -> str:
    """Create a progress bar string.
    
    Args:
        percentage: Fill percentage (0-100)
        width: Total width of the bar in characters
        fill_char: Character for filled portion
        empty_char: Character for empty portion
        show_percentage: Whether to append percentage value
        colorize: Whether to apply color based on percentage
        
    Returns:
        Formatted progress bar string
    """
    percentage = max(0, min(100, percentage))
    filled_width = int(width * percentage / 100)
    empty_width = width - filled_width
    
    bar = fill_char * filled_width + empty_char * empty_width
    
    if colorize:
        color = get_color_for_percentage(percentage)
        bar = f"{color}{bar}{Colors.RESET}"
    
    if show_percentage:
        return f"[{bar}] {percentage:5.1f}%"
    return f"[{bar}]"


def format_bytes(bytes_value: int) -> str:
    """Format bytes into human-readable string.
    
    Args:
        bytes_value: Number of bytes
        
    Returns:
        Human-readable size string (e.g., '4.5 GB')
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if abs(bytes_value) < 1024.0:
            return f"{bytes_value:6.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:6.1f} EB"


def format_header(title: str, width: int = 50) -> str:
    """Create a formatted section header.
    
    Args:
        title: Header title text
        width: Total width of the header
        
    Returns:
        Formatted header string
    """
    padding = (width - len(title) - 2) // 2
    line = "─" * padding
    return f"{Colors.BOLD}{Colors.CYAN}{line} {title} {line}{Colors.RESET}"


def format_label_value(label: str, value: str, label_width: int = 15) -> str:
    """Format a label-value pair with consistent spacing.
    
    Args:
        label: The label text
        value: The value text
        label_width: Width to pad the label to
        
    Returns:
        Formatted label-value string
    """
    return f"{Colors.WHITE}{label:<{label_width}}{Colors.RESET}: {value}"
