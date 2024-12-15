"""Progress bar components for visualizing metrics."""

from .base import Component
from ..formatters import get_color_for_percent


class ProgressBar(Component):
    """A horizontal progress bar component."""
    
    def __init__(self, width: int = 40, show_percent: bool = True,
                 fill_char: str = "█", empty_char: str = "░"):
        """Initialize progress bar.
        
        Args:
            width: Total width of the bar in characters
            show_percent: Whether to show percentage value
            fill_char: Character for filled portion
            empty_char: Character for empty portion
        """
        super().__init__(width=width, height=1)
        self.show_percent = show_percent
        self.fill_char = fill_char
        self.empty_char = empty_char
    
    def render(self, percent: float, label: str = "", color: bool = True) -> str:
        """Render the progress bar.
        
        Args:
            percent: Value between 0 and 100
            label: Optional label to show before the bar
            color: Whether to use color codes
            
        Returns:
            Formatted progress bar string
        """
        # Clamp percent to valid range
        percent = max(0.0, min(100.0, percent))
        
        # Calculate bar width accounting for label and percentage display
        bar_width = self.width
        if label:
            bar_width -= len(label) + 1
        if self.show_percent:
            bar_width -= 7  # " XXX.X%"
        
        # Ensure minimum bar width
        bar_width = max(10, bar_width)
        
        filled = int((percent / 100) * bar_width)
        # Handle edge case where percent rounds to more than bar_width
        filled = min(filled, bar_width)
        empty = bar_width - filled
        
        bar = self.fill_char * filled + self.empty_char * empty
        
        if color:
            color_code = get_color_for_percent(percent)
            bar = f"{color_code}{bar}\033[0m"
        
        parts = []
        if label:
            parts.append(label)
        parts.append(f"[{bar}]")
        if self.show_percent:
            parts.append(f"{percent:5.1f}%")
        
        return " ".join(parts)


class CPUBar(ProgressBar):
    """Progress bar specifically for CPU usage."""
    
    def __init__(self, width: int = 50):
        super().__init__(width=width)
    
    def render(self, cpu_percent: float, core_id: int = None) -> str:
        """Render CPU usage bar.
        
        Args:
            cpu_percent: CPU usage percentage
            core_id: Optional core number for per-core display
        """
        if core_id is not None:
            label = f"Core {core_id:2d}"
        else:
            label = "CPU    "
        return super().render(cpu_percent, label=label)


class MemoryBar(ProgressBar):
    """Progress bar specifically for memory usage."""
    
    def __init__(self, width: int = 50):
        super().__init__(width=width)
    
    def render(self, memory_percent: float, used_gb: float = None, 
               total_gb: float = None) -> str:
        """Render memory usage bar.
        
        Args:
            memory_percent: Memory usage percentage
            used_gb: Used memory in GB (optional)
            total_gb: Total memory in GB (optional)
        """
        label = "Memory "
        base = super().render(memory_percent, label=label)
        
        if used_gb is not None and total_gb is not None:
            return f"{base} ({used_gb:.1f}/{total_gb:.1f} GB)"
        return base


class SwapBar(ProgressBar):
    """Progress bar for swap usage."""
    
    def __init__(self, width: int = 50):
        super().__init__(width=width)
    
    def render(self, swap_percent: float, used_gb: float = None,
               total_gb: float = None) -> str:
        """Render swap usage bar."""
        label = "Swap   "
        base = super().render(swap_percent, label=label)
        
        if used_gb is not None and total_gb is not None:
            return f"{base} ({used_gb:.1f}/{total_gb:.1f} GB)"
        return base
