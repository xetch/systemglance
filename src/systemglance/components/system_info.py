"""System information component for uptime and load average."""

import time
from datetime import timedelta
from typing import Tuple

from .base import Component

try:
    import psutil
except ImportError:
    psutil = None


def get_uptime() -> timedelta:
    """Get system uptime as a timedelta."""
    if psutil is None:
        return timedelta(seconds=0)
    
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time
    return timedelta(seconds=int(uptime_seconds))


def get_load_average() -> Tuple[float, float, float]:
    """Get system load average (1, 5, 15 minutes).
    
    Returns (0, 0, 0) on Windows where load average is not available.
    """
    try:
        return psutil.getloadavg() if psutil else (0.0, 0.0, 0.0)
    except (AttributeError, OSError):
        # Windows doesn't support getloadavg
        return (0.0, 0.0, 0.0)


def format_uptime(uptime: timedelta) -> str:
    """Format uptime into a human-readable string."""
    total_seconds = int(uptime.total_seconds())
    
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0 or days > 0:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    
    return " ".join(parts)


class SystemInfoPanel(Component):
    """Panel displaying system uptime and load average."""
    
    def __init__(self, width: int = 40):
        super().__init__()
        self.width = width
        self.title = "System Info"
    
    def _get_load_color(self, load: float, cpu_count: int) -> str:
        """Get color code based on load relative to CPU count."""
        ratio = load / cpu_count if cpu_count > 0 else load
        
        if ratio < 0.7:
            return "\033[32m"  # Green
        elif ratio < 1.0:
            return "\033[33m"  # Yellow
        else:
            return "\033[31m"  # Red
    
    def render(self) -> str:
        """Render the system info panel."""
        lines = []
        reset = "\033[0m"
        bold = "\033[1m"
        cyan = "\033[36m"
        
        # Top border with title
        title_str = f" {self.title} "
        border_left = "─" * 2
        border_right = "─" * (self.width - len(title_str) - 4)
        lines.append(f"┌{border_left}{bold}{cyan}{title_str}{reset}{border_right}┐")
        
        # Uptime
        uptime = get_uptime()
        uptime_str = format_uptime(uptime)
        uptime_line = f"  Uptime: {bold}{uptime_str}{reset}"
        padding = self.width - len(f"  Uptime: {uptime_str}") - 2
        lines.append(f"│{uptime_line}{' ' * padding}│")
        
        # Load average
        load_avg = get_load_average()
        cpu_count = psutil.cpu_count() if psutil else 1
        
        load_parts = []
        for load in load_avg:
            color = self._get_load_color(load, cpu_count)
            load_parts.append(f"{color}{load:.2f}{reset}")
        
        load_display = " ".join(load_parts)
        load_label = "  Load Avg: "
        load_raw = f"{load_avg[0]:.2f} {load_avg[1]:.2f} {load_avg[2]:.2f}"
        padding = self.width - len(load_label) - len(load_raw) - 2
        lines.append(f"│{load_label}{load_display}{' ' * padding}│")
        
        # CPU count info
        cpu_info = f"  CPUs: {cpu_count}"
        padding = self.width - len(cpu_info) - 2
        lines.append(f"│{cpu_info}{' ' * padding}│")
        
        # Bottom border
        lines.append(f"└{'─' * (self.width - 2)}┘")
        
        return "\n".join(lines)
    
    def get_height(self) -> int:
        """Return the height of the panel."""
        return 5  # Border + 3 info lines + border
