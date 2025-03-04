"""Progress bar components for metric visualization."""

from typing import Optional

from .base import Component
from ..themes import get_theme


class ProgressBar(Component):
    """Horizontal progress bar with percentage display."""
    
    def __init__(
        self,
        width: int = 40,
        fill_char: str = "█",
        empty_char: str = "░",
        show_percentage: bool = True,
    ):
        super().__init__()
        self.width = width
        self.fill_char = fill_char
        self.empty_char = empty_char
        self.show_percentage = show_percentage
        self._percentage = 0.0
        self._label = ""
    
    def set_value(self, percentage: float, label: str = "") -> None:
        """Update the bar value."""
        self._percentage = max(0.0, min(100.0, percentage))
        self._label = label
    
    def render(self) -> str:
        """Render the progress bar."""
        theme = get_theme()
        
        filled_width = int((self._percentage / 100) * self.width)
        empty_width = self.width - filled_width
        
        # Get color based on percentage
        color = theme.get_status_color(self._percentage)
        reset = "\033[0m"
        
        bar = f"{color}{self.fill_char * filled_width}{reset}"
        bar += f"{theme.muted}{self.empty_char * empty_width}{reset}"
        
        result = ""
        if self._label:
            result += f"{theme.foreground}{self._label}: {reset}"
        
        result += f"[{bar}]"
        
        if self.show_percentage:
            result += f" {color}{self._percentage:5.1f}%{reset}"
        
        return result


class VerticalBar(Component):
    """Vertical bar for compact displays."""
    
    BLOCKS = [" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    
    def __init__(self, height: int = 8):
        super().__init__()
        self.height = height
        self._percentage = 0.0
    
    def set_value(self, percentage: float) -> None:
        """Update the bar value."""
        self._percentage = max(0.0, min(100.0, percentage))
    
    def render(self) -> str:
        """Render single character representing the value."""
        theme = get_theme()
        index = int((self._percentage / 100) * (len(self.BLOCKS) - 1))
        color = theme.get_status_color(self._percentage)
        reset = "\033[0m"
        return f"{color}{self.BLOCKS[index]}{reset}"


class SparkLine(Component):
    """Sparkline chart for historical data."""
    
    BLOCKS = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    
    def __init__(self, width: int = 20):
        super().__init__()
        self.width = width
        self._values: list = []
    
    def add_value(self, value: float) -> None:
        """Add a value to the sparkline."""
        self._values.append(value)
        if len(self._values) > self.width:
            self._values.pop(0)
    
    def set_values(self, values: list) -> None:
        """Set all values at once."""
        self._values = list(values[-self.width:])
    
    def render(self) -> str:
        """Render the sparkline."""
        if not self._values:
            return " " * self.width
        
        theme = get_theme()
        min_val = min(self._values)
        max_val = max(self._values)
        val_range = max_val - min_val if max_val != min_val else 1
        
        result = ""
        reset = "\033[0m"
        
        for value in self._values:
            normalized = (value - min_val) / val_range
            index = int(normalized * (len(self.BLOCKS) - 1))
            color = theme.get_status_color(value)
            result += f"{color}{self.BLOCKS[index]}{reset}"
        
        # Pad with spaces if needed
        result += " " * (self.width - len(self._values))
        
        return result


class DualBar(Component):
    """Dual progress bar for comparing two values."""
    
    def __init__(self, width: int = 40):
        super().__init__()
        self.width = width
        self._value1 = 0.0
        self._value2 = 0.0
        self._label1 = ""
        self._label2 = ""
    
    def set_values(
        self,
        value1: float,
        value2: float,
        label1: str = "",
        label2: str = ""
    ) -> None:
        """Set both values."""
        self._value1 = max(0.0, min(100.0, value1))
        self._value2 = max(0.0, min(100.0, value2))
        self._label1 = label1
        self._label2 = label2
    
    def render(self) -> str:
        """Render the dual bar."""
        theme = get_theme()
        reset = "\033[0m"
        
        half_width = self.width // 2
        
        # First bar
        filled1 = int((self._value1 / 100) * half_width)
        color1 = theme.get_status_color(self._value1)
        bar1 = f"{color1}{'█' * filled1}{reset}{theme.muted}{'░' * (half_width - filled1)}{reset}"
        
        # Second bar
        filled2 = int((self._value2 / 100) * half_width)
        color2 = theme.get_status_color(self._value2)
        bar2 = f"{color2}{'█' * filled2}{reset}{theme.muted}{'░' * (half_width - filled2)}{reset}"
        
        return f"[{bar1}|{bar2}]"
