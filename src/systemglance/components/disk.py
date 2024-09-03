"""Disk space visualization components with color-coded warnings."""

from typing import List, Tuple, Optional
import psutil

from .base import BaseComponent
from ..formatters import format_bytes, get_color_code, COLORS


class DiskUsageBar(BaseComponent):
    """Displays disk usage for a single partition with color-coded warnings."""
    
    # Threshold percentages for color coding
    WARNING_THRESHOLD = 70
    CRITICAL_THRESHOLD = 90
    
    def __init__(self, mount_point: str = "/", width: int = 40, show_details: bool = True):
        super().__init__(width=width)
        self.mount_point = mount_point
        self.show_details = show_details
    
    def get_usage_color(self, percent: float) -> str:
        """Get color based on usage percentage."""
        if percent >= self.CRITICAL_THRESHOLD:
            return COLORS['red']
        elif percent >= self.WARNING_THRESHOLD:
            return COLORS['yellow']
        return COLORS['green']
    
    def get_disk_usage(self) -> Optional[Tuple[int, int, int, float]]:
        """Get disk usage statistics for the mount point."""
        try:
            usage = psutil.disk_usage(self.mount_point)
            return usage.total, usage.used, usage.free, usage.percent
        except (PermissionError, FileNotFoundError):
            return None
    
    def render(self) -> str:
        """Render the disk usage bar."""
        usage = self.get_disk_usage()
        
        if usage is None:
            return f"Disk ({self.mount_point}): [Unavailable]"
        
        total, used, free, percent = usage
        color = self.get_usage_color(percent)
        reset = COLORS['reset']
        
        # Calculate bar segments
        bar_width = self.width - 2  # Account for brackets
        filled = int((percent / 100) * bar_width)
        empty = bar_width - filled
        
        # Build the bar
        bar = f"[{color}{'█' * filled}{reset}{'░' * empty}]"
        
        # Build the label
        label = f"Disk ({self.mount_point})"
        
        if self.show_details:
            details = f" {format_bytes(used)}/{format_bytes(total)} ({percent:.1f}%)"
            return f"{label}: {bar}{details}"
        
        return f"{label}: {bar} {percent:.1f}%"


class DiskPanel(BaseComponent):
    """Panel displaying all disk partitions."""
    
    def __init__(self, width: int = 60, show_removable: bool = False):
        super().__init__(width=width)
        self.show_removable = show_removable
        self._disk_bars: List[DiskUsageBar] = []
        self._refresh_partitions()
    
    def _refresh_partitions(self) -> None:
        """Refresh the list of disk partitions."""
        self._disk_bars = []
        
        partitions = psutil.disk_partitions(all=self.show_removable)
        
        for partition in partitions:
            # Skip certain filesystem types
            if partition.fstype in ('squashfs', 'tmpfs', 'devtmpfs'):
                continue
            
            # Skip if we can't access the partition
            try:
                psutil.disk_usage(partition.mountpoint)
            except (PermissionError, FileNotFoundError):
                continue
            
            bar = DiskUsageBar(
                mount_point=partition.mountpoint,
                width=self.width - 4,
                show_details=True
            )
            self._disk_bars.append(bar)
    
    def render(self) -> str:
        """Render the disk panel."""
        lines = []
        
        # Header
        header = "═" * self.width
        title = " Disk Usage "
        title_pos = (self.width - len(title)) // 2
        header = header[:title_pos] + title + header[title_pos + len(title):]
        lines.append(header)
        
        # Render each disk bar
        for disk_bar in self._disk_bars:
            lines.append(f"  {disk_bar.render()}")
        
        if not self._disk_bars:
            lines.append("  No disk partitions available")
        
        # Footer
        lines.append("═" * self.width)
        
        return "\n".join(lines)
    
    def refresh(self) -> None:
        """Refresh partition list."""
        self._refresh_partitions()


def get_disk_warning_status() -> Tuple[bool, List[str]]:
    """Check if any disks are in warning or critical state.
    
    Returns:
        Tuple of (has_warning, list of warning messages)
    """
    warnings = []
    
    for partition in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            
            if usage.percent >= DiskUsageBar.CRITICAL_THRESHOLD:
                warnings.append(
                    f"CRITICAL: {partition.mountpoint} is {usage.percent:.1f}% full"
                )
            elif usage.percent >= DiskUsageBar.WARNING_THRESHOLD:
                warnings.append(
                    f"WARNING: {partition.mountpoint} is {usage.percent:.1f}% full"
                )
        except (PermissionError, FileNotFoundError):
            continue
    
    return len(warnings) > 0, warnings
