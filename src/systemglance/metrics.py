"""System metrics collection module."""

import psutil
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class CPUMetrics:
    """CPU metrics data."""
    overall_percent: float
    per_cpu_percent: List[float]
    load_average: tuple
    cpu_count: int
    cpu_freq: Optional[float] = None


@dataclass
class MemoryMetrics:
    """Memory metrics data."""
    total: int
    available: int
    used: int
    percent: float
    swap_total: int
    swap_used: int
    swap_percent: float


@dataclass
class DiskMetrics:
    """Disk metrics for a single partition."""
    device: str
    mountpoint: str
    fstype: str
    total: int
    used: int
    free: int
    percent: float


@dataclass
class NetworkStats:
    """Network interface statistics."""
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    errors_in: int
    errors_out: int


class MetricsCollector:
    """Collects system metrics using psutil."""
    
    def __init__(self):
        self._last_cpu_percent = 0.0
        # Initialize CPU percent measurement
        psutil.cpu_percent(interval=None)
    
    def get_cpu_metrics(self) -> CPUMetrics:
        """Collect CPU metrics."""
        cpu_freq = psutil.cpu_freq()
        
        return CPUMetrics(
            overall_percent=psutil.cpu_percent(interval=None),
            per_cpu_percent=psutil.cpu_percent(interval=None, percpu=True),
            load_average=psutil.getloadavg(),
            cpu_count=psutil.cpu_count(),
            cpu_freq=cpu_freq.current if cpu_freq else None
        )
    
    def get_memory_metrics(self) -> MemoryMetrics:
        """Collect memory metrics."""
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return MemoryMetrics(
            total=mem.total,
            available=mem.available,
            used=mem.used,
            percent=mem.percent,
            swap_total=swap.total,
            swap_used=swap.used,
            swap_percent=swap.percent
        )
    
    def get_disk_metrics(self) -> List[DiskMetrics]:
        """Collect disk metrics for all partitions."""
        disks = []
        
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append(DiskMetrics(
                    device=partition.device,
                    mountpoint=partition.mountpoint,
                    fstype=partition.fstype,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent
                ))
            except (PermissionError, OSError):
                # Skip partitions we can't access
                continue
        
        return disks
    
    def get_network_stats(self) -> Dict[str, Dict[str, int]]:
        """Collect network I/O statistics per interface."""
        net_io = psutil.net_io_counters(pernic=True)
        
        stats = {}
        for iface, counters in net_io.items():
            stats[iface] = {
                'bytes_sent': counters.bytes_sent,
                'bytes_recv': counters.bytes_recv,
                'packets_sent': counters.packets_sent,
                'packets_recv': counters.packets_recv,
                'errors_in': counters.errin,
                'errors_out': counters.errout
            }
        
        return stats
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Collect all system metrics."""
        return {
            'cpu': self.get_cpu_metrics(),
            'memory': self.get_memory_metrics(),
            'disks': self.get_disk_metrics(),
            'network': self.get_network_stats()
        }
