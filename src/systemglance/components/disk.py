"""Disk space visualization components."""

from typing import List
from .base import Component
from .bars import ProgressBar
from ..metrics import DiskMetrics
from ..formatters import format_bytes, get_color_for_percent


class DiskPanel(Component):
    """Panel displaying disk usage for all mounted partitions."""
    
    # Warning thresholds
    WARNING_THRESHOLD = 70
    CRITICAL_THRESHOLD = 90
    
    def __init__(self, width: int = 60):
        super().__init__(width=width, height=10)
        self.bar = ProgressBar(width=30)
    
    def get_status_indicator(self, percent: float) -> str:
        """Get status indicator based on usage percentage."""
        # Clamp percent to valid range
        percent = max(0.0, min(100.0, percent))
        
        if percent >= self.CRITICAL_THRESHOLD:
            return "\033[91m●\033[0m"  # Red dot
        elif percent >= self.WARNING_THRESHOLD:
            return "\033[93m●\033[0m"  # Yellow dot
        else:
            return "\033[92m●\033[0m"  # Green dot
    
    def render(self, disks: List[DiskMetrics]) -> str:
        """Render disk usage panel.
        
        Args:
            disks: List of disk metrics to display
            
        Returns:
            Formatted multi-line string
        """
        lines = []
        lines.append("\033[1m📁 Disk Usage\033[0m")
        lines.append("─" * self.width)
        
        if not disks:
            lines.append("  No disk information available")
            return "\n".join(lines)
        
        for disk in disks:
            # Clamp percent to valid range
            percent = max(0.0, min(100.0, disk.percent))
            
            status = self.get_status_indicator(percent)
            
            # Truncate long mountpoints
            mountpoint = disk.mountpoint
            max_mount_len = 15
            if len(mountpoint) > max_mount_len:
                mountpoint = "..." + mountpoint[-(max_mount_len - 3):]
            
            # Format sizes safely
            try:
                used_str = format_bytes(disk.used)
                total_str = format_bytes(disk.total)
            except (ValueError, TypeError):
                used_str = "N/A"
                total_str = "N/A"
            
            bar = self.bar.render(percent, color=True)
            
            line = f"{status} {mountpoint:<15} {bar} {used_str:>8}/{total_str:<8}"
            lines.append(line)
        
        lines.append("─" * self.width)
        lines.append(self._render_legend())
        
        return "\n".join(lines)
    
    def _render_legend(self) -> str:
        """Render the color legend."""
        return (
            f"\033[92m●\033[0m <{self.WARNING_THRESHOLD}%  "
            f"\033[93m●\033[0m {self.WARNING_THRESHOLD}-{self.CRITICAL_THRESHOLD}%  "
            f"\033[91m●\033[0m >{self.CRITICAL_THRESHOLD}%"
        )


class DiskCompact(Component):
    """Compact single-line disk display."""
    
    def __init__(self):
        super().__init__(width=40, height=1)
    
    def render(self, disk: DiskMetrics) -> str:
        """Render compact disk info."""
        if disk is None:
            return "Disk: N/A"
            
        # Clamp percent to valid range
        percent = max(0.0, min(100.0, disk.percent))
        color = get_color_for_percent(percent)
        
        try:
            free_str = format_bytes(disk.free)
        except (ValueError, TypeError):
            free_str = "N/A"
        
        return f"Disk: {color}{percent:.1f}%\033[0m free: {free_str}"
