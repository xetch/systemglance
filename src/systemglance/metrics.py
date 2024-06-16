"""System metrics collection module."""

import psutil
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class CPUMetrics:
    """CPU usage metrics."""
    percent: float
    per_core: List[float]
    count: int
    frequency: Optional[float] = None
    
    @property
    def usage_bar(self) -> str:
        """Generate a text-based usage bar."""
        bar_width = 20
        filled = int(self.percent / 100 * bar_width)
        return f"[{'█' * filled}{'░' * (bar_width - filled)}]"


@dataclass
class MemoryMetrics:
    """Memory usage metrics."""
    total: int
    available: int
    used: int
    percent: float
    
    @property
    def usage_bar(self) -> str:
        """Generate a text-based usage bar."""
        bar_width = 20
        filled = int(self.percent / 100 * bar_width)
        return f"[{'█' * filled}{'░' * (bar_width - filled)}]"
    
    @property
    def total_gb(self) -> float:
        """Total memory in GB."""
        return self.total / (1024 ** 3)
    
    @property
    def used_gb(self) -> float:
        """Used memory in GB."""
        return self.used / (1024 ** 3)
    
    @property
    def available_gb(self) -> float:
        """Available memory in GB."""
        return self.available / (1024 ** 3)


class MetricsCollector:
    """Collects system metrics using psutil."""
    
    def __init__(self):
        """Initialize the metrics collector."""
        self._cpu_count = psutil.cpu_count()
    
    def get_cpu_metrics(self) -> CPUMetrics:
        """Collect current CPU metrics."""
        cpu_percent = psutil.cpu_percent(interval=None)
        per_core = psutil.cpu_percent(interval=None, percpu=True)
        
        freq = psutil.cpu_freq()
        frequency = freq.current if freq else None
        
        return CPUMetrics(
            percent=cpu_percent,
            per_core=per_core,
            count=self._cpu_count,
            frequency=frequency
        )
    
    def get_memory_metrics(self) -> MemoryMetrics:
        """Collect current memory metrics."""
        mem = psutil.virtual_memory()
        
        return MemoryMetrics(
            total=mem.total,
            available=mem.available,
            used=mem.used,
            percent=mem.percent
        )
    
    def initialize_cpu_monitoring(self) -> None:
        """Initialize CPU monitoring for accurate readings.
        
        Call this once at startup to prime the CPU percent calculation.
        """
        psutil.cpu_percent(interval=None)
        psutil.cpu_percent(interval=None, percpu=True)
