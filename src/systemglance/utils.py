"""Utility functions for SystemGlance."""

import os
import sys
import shutil
from typing import Tuple


def get_terminal_size() -> Tuple[int, int]:
    """Get the current terminal size.
    
    Returns:
        Tuple of (columns, rows)
    """
    try:
        size = shutil.get_terminal_size()
        return size.columns, size.lines
    except (AttributeError, ValueError):
        return 80, 24  # Default fallback


def clear_screen() -> None:
    """Clear the terminal screen."""
    if sys.platform == 'win32':
        os.system('cls')
    else:
        sys.stdout.write('\033[2J\033[H')
        sys.stdout.flush()


def move_cursor(row: int, col: int) -> None:
    """Move cursor to specified position.
    
    Args:
        row: Row number (1-indexed)
        col: Column number (1-indexed)
    """
    sys.stdout.write(f'\033[{row};{col}H')
    sys.stdout.flush()


def hide_cursor() -> None:
    """Hide the terminal cursor."""
    sys.stdout.write('\033[?25l')
    sys.stdout.flush()


def show_cursor() -> None:
    """Show the terminal cursor."""
    sys.stdout.write('\033[?25h')
    sys.stdout.flush()


def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate a string to fit within max_length.
    
    Args:
        text: The string to truncate
        max_length: Maximum allowed length
        suffix: String to append when truncated
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
