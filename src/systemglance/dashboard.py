"""Main dashboard display for system metrics."""

import time
from dataclasses import dataclass
from typing import Optional

import psutil
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table
from rich.text import Text


# Thresholds for color-coded warnings
WARNING_THRESHOLD = 75
CRITICAL_THRESHOLD = 90


@dataclass
class SystemMetrics:
    """Container for system metrics data."""
    cpu_percent: float
    memory_percent: float
    memory_used: int
    memory_total: int
    disk_partitions: list
    net_bytes_sent: int
    net_bytes_recv: int


class SystemDashboard:
    """Terminal-based dashboard for displaying system metrics."""
    
    def __init__(
        self,
        refresh_interval: float = 1.0,
        show_network: bool = True,
    ) -> None:
        """Initialize the dashboard.
        
        Args:
            refresh_interval: Time between updates in seconds.
            show_network: Whether to display network statistics.
        """
        self.refresh_interval = refresh_interval
        self.show_network = show_network
        self.console = Console()
        self._last_net_io: Optional[tuple] = None
        self._last_time: Optional[float] = None
    
    def _get_color(self, percent: float) -> str:
        """Get color based on usage percentage."""
        if percent >= CRITICAL_THRESHOLD:
            return "red"
        elif percent >= WARNING_THRESHOLD:
            return "yellow"
        return "green"
    
    def _get_warning_icon(self, percent: float) -> str:
        """Get warning icon based on usage percentage."""
        if percent >= CRITICAL_THRESHOLD:
            return " 🔴"
        elif percent >= WARNING_THRESHOLD:
            return " ⚠️"
        return ""
    
    def _format_bytes(self, bytes_val: float) -> str:
        """Format bytes into human-readable string."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if bytes_val < 1024:
                return f"{bytes_val:.1f} {unit}"
            bytes_val /= 1024
        return f"{bytes_val:.1f} PB"
    
    def _create_bar(self, percent: float, width: int = 20) -> Text:
        """Create a colored progress bar."""
        filled = int(width * percent / 100)
        empty = width - filled
        color = self._get_color(percent)
        
        bar = Text()
        bar.append("[")
        bar.append("█" * filled, style=color)
        bar.append("░" * empty, style="dim")
        bar.append("]")
        return bar
    
    def _collect_metrics(self) -> SystemMetrics:
        """Collect current system metrics."""
        memory = psutil.virtual_memory()
        disk_partitions = []
        
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_partitions.append({
                    "mountpoint": partition.mountpoint,
                    "percent": usage.percent,
                    "used": usage.used,
                    "total": usage.total,
                })
            except PermissionError:
                continue
        
        net_io = psutil.net_io_counters()
        
        return SystemMetrics(
            cpu_percent=psutil.cpu_percent(interval=None),
            memory_percent=memory.percent,
            memory_used=memory.used,
            memory_total=memory.total,
            disk_partitions=disk_partitions,
            net_bytes_sent=net_io.bytes_sent,
            net_bytes_recv=net_io.bytes_recv,
        )
    
    def _calculate_network_speed(self, metrics: SystemMetrics) -> tuple:
        """Calculate network upload/download speeds."""
        current_time = time.time()
        
        if self._last_net_io is None or self._last_time is None:
            self._last_net_io = (metrics.net_bytes_sent, metrics.net_bytes_recv)
            self._last_time = current_time
            return 0.0, 0.0
        
        time_delta = current_time - self._last_time
        if time_delta == 0:
            return 0.0, 0.0
        
        upload_speed = (metrics.net_bytes_sent - self._last_net_io[0]) / time_delta
        download_speed = (metrics.net_bytes_recv - self._last_net_io[1]) / time_delta
        
        self._last_net_io = (metrics.net_bytes_sent, metrics.net_bytes_recv)
        self._last_time = current_time
        
        return upload_speed, download_speed
    
    def _build_display(self, metrics: SystemMetrics) -> Panel:
        """Build the dashboard display panel."""
        table = Table.grid(padding=(0, 2))
        table.add_column(justify="right", width=12)
        table.add_column(justify="left", width=30)
        table.add_column(justify="right", width=8)
        table.add_column(justify="left", width=6)
        
        # CPU Usage
        cpu_bar = self._create_bar(metrics.cpu_percent)
        cpu_warning = self._get_warning_icon(metrics.cpu_percent)
        table.add_row(
            "CPU Usage:",
            cpu_bar,
            f"{metrics.cpu_percent:5.1f}%",
            cpu_warning,
        )
        
        # Memory Usage
        mem_bar = self._create_bar(metrics.memory_percent)
        mem_warning = self._get_warning_icon(metrics.memory_percent)
        mem_info = f"{self._format_bytes(metrics.memory_used)}/{self._format_bytes(metrics.memory_total)}"
        table.add_row(
            "Memory:",
            mem_bar,
            f"{metrics.memory_percent:5.1f}%",
            mem_warning,
        )
        table.add_row("", Text(mem_info, style="dim"), "", "")
        
        # Disk Usage
        for disk in metrics.disk_partitions[:3]:  # Limit to 3 partitions
            disk_bar = self._create_bar(disk["percent"])
            disk_warning = self._get_warning_icon(disk["percent"])
            mountpoint = disk["mountpoint"]
            if len(mountpoint) > 10:
                mountpoint = "..." + mountpoint[-7:]
            table.add_row(
                f"Disk ({mountpoint}):",
                disk_bar,
                f"{disk['percent']:5.1f}%",
                disk_warning,
            )
        
        # Network (if enabled)
        if self.show_network:
            upload_speed, download_speed = self._calculate_network_speed(metrics)
            net_text = Text()
            net_text.append("↓ ", style="green")
            net_text.append(f"{self._format_bytes(download_speed)}/s")
            net_text.append("  ")
            net_text.append("↑ ", style="blue")
            net_text.append(f"{self._format_bytes(upload_speed)}/s")
            table.add_row("Network:", net_text, "", "")
        
        return Panel(
            table,
            title="[bold cyan]System Glance[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    
    def run(self) -> None:
        """Run the dashboard with live updates."""
        # Initial CPU measurement (psutil needs a prior call for accurate readings)
        psutil.cpu_percent(interval=None)
        
        with Live(
            self._build_display(self._collect_metrics()),
            console=self.console,
            refresh_per_second=4,
            screen=False,
        ) as live:
            while True:
                metrics = self._collect_metrics()
                live.update(self._build_display(metrics))
                time.sleep(self.refresh_interval)
