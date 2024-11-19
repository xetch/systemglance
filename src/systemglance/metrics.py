"""System metrics collection module for SystemGlance."""

import psutil
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class CPUMetrics:
    """CPU usage metrics."""
    percent: float
    per_cpu: List[float]
    count: int
    count_logical: int
    freq_current: Optional[float] = None
    freq_max: Optional[float] = None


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
    device: str
    mountpoint: str
    total: int
    used: int
    free: int
    percent: float
    fstype: str


@dataclass
class ProcessMetrics:
    """Process summary metrics."""
    total: int
    running: int
    sleeping: int
    stopped: int
    zombie: int


class MetricsCollector:
    """Collects system metrics from various sources."""
    
    def __init__(self):
        """Initialize the metrics collector."""
        self._last_collection: Optional[datetime] = None
    
    def get_cpu_metrics(self) -> CPUMetrics:
        """
        Collect CPU metrics.
        
        Returns:
            CPUMetrics object with current CPU stats
        """
        cpu_freq = psutil.cpu_freq()
        
        return CPUMetrics(
            percent=psutil.cpu_percent(interval=0.1),
            per_cpu=psutil.cpu_percent(percpu=True),
            count=psutil.cpu_count(logical=False) or 1,
            count_logical=psutil.cpu_count(logical=True) or 1,
            freq_current=cpu_freq.current if cpu_freq else None,
            freq_max=cpu_freq.max if cpu_freq else None
        )
    
    def get_memory_metrics(self) -> MemoryMetrics:
        """
        Collect memory metrics.
        
        Returns:
            MemoryMetrics object with current memory stats
        """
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
        """
        Collect disk metrics for all partitions.
        
        Returns:
            List of DiskMetrics objects for each partition
        """
        metrics = []
        
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                metrics.append(DiskMetrics(
                    device=partition.device,
                    mountpoint=partition.mountpoint,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent,
                    fstype=partition.fstype
                ))
            except (PermissionError, OSError):
                continue
        
        return metrics
    
    def get_process_metrics(self) -> ProcessMetrics:
        """
        Collect process summary metrics.
        
        Returns:
            ProcessMetrics object with process counts by state
        """
        total = 0
        running = 0
        sleeping = 0
        stopped = 0
        zombie = 0
        
        for proc in psutil.process_iter(['status']):
            try:
                status = proc.info['status']
                total += 1
                
                if status == psutil.STATUS_RUNNING:
                    running += 1
                elif status == psutil.STATUS_SLEEPING:
                    sleeping += 1
                elif status == psutil.STATUS_STOPPED:
                    stopped += 1
                elif status == psutil.STATUS_ZOMBIE:
                    zombie += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return ProcessMetrics(
            total=total,
            running=running,
            sleeping=sleeping,
            stopped=stopped,
            zombie=zombie
        )
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """
        Collect all system metrics.
        
        Returns:
            Dictionary containing all metrics
        """
        self._last_collection = datetime.now()
        
        return {
            'cpu': self.get_cpu_metrics(),
            'memory': self.get_memory_metrics(),
            'disks': self.get_disk_metrics(),
            'processes': self.get_process_metrics(),
            'timestamp': self._last_collection
        }
    
    @property
    def last_collection_time(self) -> Optional[datetime]:
        """Get the timestamp of the last collection."""
        return self._last_collection


# Module-level convenience functions
_collector = MetricsCollector()

def get_cpu_percent() -> float:
    """Get current CPU usage percentage."""
    return psutil.cpu_percent(interval=0.1)

def get_memory_percent() -> float:
    """Get current memory usage percentage."""
    return psutil.virtual_memory().percent

def get_disk_percent(path: str = "/") -> float:
    """Get disk usage percentage for the given path."""
    return psutil.disk_usage(path).percent

def get_all() -> Dict[str, Any]:
    """Get all system metrics."""
    return _collector.get_all_metrics()
