"""System metrics collection module."""

import psutil
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class CPUMetrics:
    """CPU usage metrics."""
    percent: float
    per_core: List[float]
    frequency_current: Optional[float] = None
    frequency_max: Optional[float] = None
    load_avg: Optional[tuple] = None


@dataclass
class MemoryMetrics:
    """Memory usage metrics."""
    total: int
    available: int
    used: int
    percent: float
    swap_total: int
    swap_used: int
    swap_percent: float


@dataclass
class DiskMetrics:
    """Disk usage metrics for a single partition."""
    mountpoint: str
    device: str
    total: int
    used: int
    free: int
    percent: float


@dataclass
class NetworkMetrics:
    """Network I/O metrics."""
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    errors_in: int
    errors_out: int


@dataclass
class ProcessMetrics:
    """Process information."""
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    status: str


class MetricsCollector:
    """Collects system metrics using psutil."""
    
    _cpu_percent_initialized: bool = False
    
    def __init__(self):
        """Initialize the metrics collector."""
        # Initialize CPU percent measurement (first call returns 0.0)
        if not MetricsCollector._cpu_percent_initialized:
            psutil.cpu_percent(interval=None)
            psutil.cpu_percent(interval=None, percpu=True)
            MetricsCollector._cpu_percent_initialized = True
    
    def get_cpu(self) -> CPUMetrics:
        """Collect CPU metrics."""
        # Use non-blocking call after initialization
        percent = psutil.cpu_percent(interval=None)
        per_core = psutil.cpu_percent(interval=None, percpu=True)
        
        # Ensure valid percentages (0-100 range)
        percent = max(0.0, min(100.0, percent))
        per_core = [max(0.0, min(100.0, p)) for p in per_core]
        
        # Get frequency if available
        freq = psutil.cpu_freq()
        freq_current = freq.current if freq else None
        freq_max = freq.max if freq else None
        
        # Get load average (Unix only)
        try:
            load_avg = psutil.getloadavg()
        except (AttributeError, OSError):
            load_avg = None
        
        return CPUMetrics(
            percent=percent,
            per_core=per_core,
            frequency_current=freq_current,
            frequency_max=freq_max,
            load_avg=load_avg
        )
    
    def get_memory(self) -> MemoryMetrics:
        """Collect memory metrics."""
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return MemoryMetrics(
            total=mem.total,
            available=mem.available,
            used=mem.used,
            percent=max(0.0, min(100.0, mem.percent)),
            swap_total=swap.total,
            swap_used=swap.used,
            swap_percent=max(0.0, min(100.0, swap.percent))
        )
    
    def get_disks(self) -> List[DiskMetrics]:
        """Collect disk metrics for all mounted partitions."""
        disks = []
        
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disks.append(DiskMetrics(
                    mountpoint=partition.mountpoint,
                    device=partition.device,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=max(0.0, min(100.0, usage.percent))
                ))
            except (PermissionError, OSError, FileNotFoundError):
                # Skip partitions we can't access
                continue
        
        return disks
    
    def get_network(self) -> NetworkMetrics:
        """Collect network I/O metrics."""
        net = psutil.net_io_counters()
        
        return NetworkMetrics(
            bytes_sent=net.bytes_sent,
            bytes_recv=net.bytes_recv,
            packets_sent=net.packets_sent,
            packets_recv=net.packets_recv,
            errors_in=net.errin,
            errors_out=net.errout
        )
    
    def get_processes(self, limit: int = 10, sort_by: str = 'cpu') -> List[ProcessMetrics]:
        """Collect top processes by CPU or memory usage."""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
            try:
                info = proc.info
                # Skip processes with None values
                if info['cpu_percent'] is None or info['memory_percent'] is None:
                    continue
                    
                processes.append(ProcessMetrics(
                    pid=info['pid'],
                    name=info['name'] or 'Unknown',
                    cpu_percent=max(0.0, info['cpu_percent']),
                    memory_percent=max(0.0, min(100.0, info['memory_percent'])),
                    status=info['status'] or 'unknown'
                ))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # Sort by requested field
        if sort_by == 'memory':
            processes.sort(key=lambda p: p.memory_percent, reverse=True)
        else:
            processes.sort(key=lambda p: p.cpu_percent, reverse=True)
        
        return processes[:limit]
