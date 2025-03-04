"""Theme support for SystemGlance."""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Theme:
    """Color theme definition."""
    
    name: str
    
    # Base colors
    primary: str
    secondary: str
    accent: str
    
    # Status colors
    success: str
    warning: str
    danger: str
    
    # UI colors
    background: str
    foreground: str
    border: str
    muted: str
    
    # Component-specific
    bar_fill: str
    bar_empty: str
    header: str
    
    def get_status_color(self, percentage: float) -> str:
        """Get appropriate status color based on percentage."""
        if percentage >= 90:
            return self.danger
        elif percentage >= 75:
            return self.warning
        return self.success


# Built-in themes
DEFAULT_THEME = Theme(
    name="default",
    primary="\033[36m",      # Cyan
    secondary="\033[35m",    # Magenta
    accent="\033[33m",       # Yellow
    success="\033[32m",      # Green
    warning="\033[33m",      # Yellow
    danger="\033[31m",       # Red
    background="",
    foreground="\033[37m",   # White
    border="\033[90m",       # Dark gray
    muted="\033[90m",        # Dark gray
    bar_fill="\033[42m",     # Green background
    bar_empty="\033[100m",   # Dark gray background
    header="\033[1;36m",     # Bold cyan
)

MONOCHROME_THEME = Theme(
    name="monochrome",
    primary="\033[37m",
    secondary="\033[37m",
    accent="\033[1;37m",
    success="\033[37m",
    warning="\033[1;37m",
    danger="\033[7m",        # Inverted
    background="",
    foreground="\033[37m",
    border="\033[90m",
    muted="\033[90m",
    bar_fill="\033[47m",     # White background
    bar_empty="\033[100m",
    header="\033[1;37m",
)

SOLARIZED_THEME = Theme(
    name="solarized",
    primary="\033[38;5;37m",    # Cyan
    secondary="\033[38;5;136m", # Yellow
    accent="\033[38;5;166m",    # Orange
    success="\033[38;5;64m",    # Green
    warning="\033[38;5;136m",   # Yellow
    danger="\033[38;5;160m",    # Red
    background="",
    foreground="\033[38;5;246m",
    border="\033[38;5;240m",
    muted="\033[38;5;240m",
    bar_fill="\033[48;5;64m",
    bar_empty="\033[48;5;236m",
    header="\033[1;38;5;37m",
)

DRAKULA_THEME = Theme(
    name="dracula",
    primary="\033[38;5;141m",   # Purple
    secondary="\033[38;5;212m", # Pink
    accent="\033[38;5;228m",    # Yellow
    success="\033[38;5;84m",    # Green
    warning="\033[38;5;215m",   # Orange
    danger="\033[38;5;203m",    # Red
    background="",
    foreground="\033[38;5;253m",
    border="\033[38;5;61m",
    muted="\033[38;5;103m",
    bar_fill="\033[48;5;141m",
    bar_empty="\033[48;5;238m",
    header="\033[1;38;5;212m",
)

NORD_THEME = Theme(
    name="nord",
    primary="\033[38;5;110m",   # Frost blue
    secondary="\033[38;5;109m", # Frost cyan
    accent="\033[38;5;179m",    # Aurora yellow
    success="\033[38;5;108m",   # Aurora green
    warning="\033[38;5;179m",   # Aurora yellow
    danger="\033[38;5;174m",    # Aurora red
    background="",
    foreground="\033[38;5;254m",
    border="\033[38;5;60m",
    muted="\033[38;5;60m",
    bar_fill="\033[48;5;110m",
    bar_empty="\033[48;5;236m",
    header="\033[1;38;5;110m",
)

# Theme registry
THEMES: Dict[str, Theme] = {
    "default": DEFAULT_THEME,
    "monochrome": MONOCHROME_THEME,
    "solarized": SOLARIZED_THEME,
    "dracula": DRACULA_THEME,
    "nord": NORD_THEME,
}


class ThemeManager:
    """Manages theme selection and access."""
    
    _instance: Optional['ThemeManager'] = None
    _current_theme: Theme = DEFAULT_THEME
    
    def __new__(cls) -> 'ThemeManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @property
    def current(self) -> Theme:
        """Get current theme."""
        return self._current_theme
    
    def set_theme(self, name: str) -> bool:
        """Set current theme by name."""
        if name in THEMES:
            self._current_theme = THEMES[name]
            return True
        return False
    
    def next_theme(self) -> str:
        """Cycle to next theme."""
        theme_names = list(THEMES.keys())
        current_index = theme_names.index(self._current_theme.name)
        next_index = (current_index + 1) % len(theme_names)
        self._current_theme = THEMES[theme_names[next_index]]
        return self._current_theme.name
    
    @staticmethod
    def list_themes() -> list:
        """List available theme names."""
        return list(THEMES.keys())


# Global theme manager instance
theme_manager = ThemeManager()


def get_theme() -> Theme:
    """Get current theme."""
    return theme_manager.current
