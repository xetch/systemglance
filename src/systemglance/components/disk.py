"""Disk usage component with color-coded warnings."""

from typing import List, Tuple
from .base import Component
from ..metrics import get_disk_metrics, DiskMetrics
from ..formatters import format_bytes


class DiskComponent(Component):
    """Displays disk usage with color-coded warnings."""
    
    def __init__(self):
        super().__init__("Disk Usage")
        self.warning_threshold = 70
        self.critical_threshold = 90
        self._last_metrics: List[DiskMetrics] = []
    
    def _get_color(self, percent: float) -> str:
        """Get color based on usage percentage."""
        if percent >= self.critical_threshold:
            return "\033[91m"  # Red
        elif percent >= self.warning_threshold:
            return "\033[93m"  # Yellow
        else:
            return "\033[92m"  # Green
    
    def _reset_color(self) -> str:
        """Reset terminal color."""
        return "\033[0m"
    
    def _create_bar(self, percent: float, width: int = 20) -> str:
        """Create a progress bar with color."""
        filled = int(width * percent / 100)
        empty = width - filled
        color = self._get_color(percent)
        reset = self._reset_color()
        return f"{color}{'█' * filled}{'░' * empty}{reset}"
    
    def _truncate_path(self, path: str, max_length: int = 15) -> str:
        """Truncate path to fit in display."""
        if len(path) <= max_length:
            return path.ljust(max_length)
        return "..." + path[-(max_length - 3):]
    
    def update(self) -> None:
        """Update disk metrics."""
        try:
            self._last_metrics = get_disk_metrics()
        except Exception:
            # Keep last known metrics on error
            pass
    
    def render(self, width: int, height: int) -> List[str]:
        """Render disk usage display."""
        lines = [self._render_header(width)]
        
        metrics = self._last_metrics
        
        if not metrics:
            lines.append("  No disk partitions found")
            return self._pad_lines(lines, height)
        
        # Calculate available space for disk entries
        available_height = height - 2  # Header + padding
        
        for i, disk in enumerate(metrics):
            if i >= available_height:
                remaining = len(metrics) - i
                lines.append(f"  ... and {remaining} more")
                break
            
            try:
                mount = self._truncate_path(disk.mountpoint)
                bar = self._create_bar(disk.percent)
                used = format_bytes(disk.used)
                total = format_bytes(disk.total)
                percent = disk.percent
                
                color = self._get_color(percent)
                reset = self._reset_color()
                
                line = f"  {mount} {bar} {color}{percent:5.1f}%{reset} ({used}/{total})"
                lines.append(line)
            except Exception:
                # Skip problematic disk entries
                continue
        
        return self._pad_lines(lines, height)
    
    def get_warnings(self) -> List[Tuple[str, str, float]]:
        """Get list of disk warnings.
        
        Returns:
            List of tuples: (mountpoint, severity, percent)
        """
        warnings = []
        for disk in self._last_metrics:
            try:
                if disk.percent >= self.critical_threshold:
                    warnings.append((disk.mountpoint, "critical", disk.percent))
                elif disk.percent >= self.warning_threshold:
                    warnings.append((disk.mountpoint, "warning", disk.percent))
            except Exception:
                continue
        return warnings
    
    def set_thresholds(self, warning: int, critical: int) -> None:
        """Set warning and critical thresholds."""
        self.warning_threshold = max(0, min(100, warning))
        self.critical_threshold = max(0, min(100, critical))
        # Ensure critical is always >= warning
        if self.critical_threshold < self.warning_threshold:
            self.critical_threshold = self.warning_threshold
