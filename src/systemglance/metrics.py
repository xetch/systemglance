"""System metrics collection module."""

import psutil
import time
import threading
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field


@dataclass
class CPUMetrics:
    """CPU metrics data."""
    percent: float
    per_cpu: List[float]
    frequency: Optional[float] = None
    load_avg: tuple = field(default_factory=lambda: (0.0, 0.0, 0.0))


@dataclass
class MemoryMetrics:
    """Memory metrics data."""
    total: int
    available: int
    used: int
    percent: float
    swap_total: int = 0
    swap_used: int = 0
    swap_percent: float = 0.0


@dataclass
class DiskMetrics:
    """Disk metrics data."""
    mountpoint: str
    device: str
    total: int
    used: int
    free: int
    percent: float
    fstype: str = ""


@dataclass
class NetworkMetrics:
    """Network metrics data."""
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    bytes_sent_rate: float = 0.0
    bytes_recv_rate: float = 0.0


@dataclass
class ProcessMetrics:
    """Process metrics data."""
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
    status: str
    username: str = ""


class MetricsCollector:
    """Collects system metrics with thread safety."""
    
    def __init__(self):
        self._last_net_io = None
        self._last_net_time = None
        self._lock = threading.RLock()
        self._cache = {}
        self._cache_ttl = 0.5  # Cache TTL in seconds
        self._cache_timestamps = {}
    
    def _is_cache_valid(self, key: str) -> bool:
        """Check if cached value is still valid."""
        if key not in self._cache_timestamps:
            return False
        return (time.time() - self._cache_timestamps[key]) < self._cache_ttl
    
    def _set_cache(self, key: str, value: Any) -> None:
        """Set a cached value with timestamp."""
        self._cache[key] = value
        self._cache_timestamps[key] = time.time()
    
    def get_cpu_metrics(self) -> CPUMetrics:
        """Get CPU metrics."""
        with self._lock:
            if self._is_cache_valid('cpu'):
                return self._cache['cpu']
            
            try:
                percent = psutil.cpu_percent(interval=0.1)
                per_cpu = psutil.cpu_percent(interval=0, percpu=True)
                
                freq = None
                try:
                    freq_info = psutil.cpu_freq()
                    if freq_info:
                        freq = freq_info.current
                except (AttributeError, NotImplementedError):
                    pass
                
                try:
                    load_avg = psutil.getloadavg()
                except (AttributeError, OSError):
                    load_avg = (0.0, 0.0, 0.0)
                
                metrics = CPUMetrics(
                    percent=percent,
                    per_cpu=per_cpu,
                    frequency=freq,
                    load_avg=load_avg
                )
                self._set_cache('cpu', metrics)
                return metrics
            except Exception:
                # Return safe defaults on error
                return CPUMetrics(percent=0.0, per_cpu=[], load_avg=(0.0, 0.0, 0.0))
    
    def get_memory_metrics(self) -> MemoryMetrics:
        """Get memory metrics."""
        with self._lock:
            if self._is_cache_valid('memory'):
                return self._cache['memory']
            
            try:
                mem = psutil.virtual_memory()
                
                swap_total = 0
                swap_used = 0
                swap_percent = 0.0
                try:
                    swap = psutil.swap_memory()
                    swap_total = swap.total
                    swap_used = swap.used
                    swap_percent = swap.percent
                except (AttributeError, RuntimeError):
                    pass
                
                metrics = MemoryMetrics(
                    total=mem.total,
                    available=mem.available,
                    used=mem.used,
                    percent=mem.percent,
                    swap_total=swap_total,
                    swap_used=swap_used,
                    swap_percent=swap_percent
                )
                self._set_cache('memory', metrics)
                return metrics
            except Exception:
                return MemoryMetrics(
                    total=0, available=0, used=0, percent=0.0
                )
    
    def get_disk_metrics(self) -> List[DiskMetrics]:
        """Get disk metrics for all partitions."""
        with self._lock:
            if self._is_cache_valid('disk'):
                return self._cache['disk']
            
            disks = []
            try:
                partitions = psutil.disk_partitions(all=False)
                
                for partition in partitions:
                    try:
                        # Skip certain filesystem types that may cause issues
                        if partition.fstype in ('squashfs', 'tmpfs', 'devtmpfs'):
                            continue
                        
                        usage = psutil.disk_usage(partition.mountpoint)
                        disks.append(DiskMetrics(
                            mountpoint=partition.mountpoint,
                            device=partition.device,
                            total=usage.total,
                            used=usage.used,
                            free=usage.free,
                            percent=usage.percent,
                            fstype=partition.fstype
                        ))
                    except (PermissionError, OSError, FileNotFoundError):
                        # Skip partitions we can't access or that disappeared
                        continue
            except Exception:
                pass
            
            self._set_cache('disk', disks)
            return disks
    
    def get_network_metrics(self) -> NetworkMetrics:
        """Get network metrics with rate calculation."""
        with self._lock:
            try:
                net_io = psutil.net_io_counters()
                current_time = time.time()
                
                bytes_sent_rate = 0.0
                bytes_recv_rate = 0.0
                
                if self._last_net_io is not None and self._last_net_time is not None:
                    time_delta = current_time - self._last_net_time
                    if time_delta > 0:
                        bytes_sent_rate = (net_io.bytes_sent - self._last_net_io.bytes_sent) / time_delta
                        bytes_recv_rate = (net_io.bytes_recv - self._last_net_io.bytes_recv) / time_delta
                
                self._last_net_io = net_io
                self._last_net_time = current_time
                
                return NetworkMetrics(
                    bytes_sent=net_io.bytes_sent,
                    bytes_recv=net_io.bytes_recv,
                    packets_sent=net_io.packets_sent,
                    packets_recv=net_io.packets_recv,
                    bytes_sent_rate=max(0.0, bytes_sent_rate),
                    bytes_recv_rate=max(0.0, bytes_recv_rate)
                )
            except Exception:
                return NetworkMetrics(
                    bytes_sent=0, bytes_recv=0,
                    packets_sent=0, packets_recv=0
                )
    
    def get_process_metrics(self, limit: int = 10, sort_by: str = 'cpu') -> List[ProcessMetrics]:
        """Get top processes sorted by CPU or memory usage."""
        with self._lock:
            processes = []
            
            try:
                for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status', 'username']):
                    try:
                        info = proc.info
                        if info['cpu_percent'] is None:
                            info['cpu_percent'] = 0.0
                        if info['memory_percent'] is None:
                            info['memory_percent'] = 0.0
                        
                        processes.append(ProcessMetrics(
                            pid=info['pid'],
                            name=info['name'] or 'unknown',
                            cpu_percent=info['cpu_percent'],
                            memory_percent=info['memory_percent'],
                            status=info['status'] or 'unknown',
                            username=info.get('username') or ''
                        ))
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
                
                # Sort processes
                if sort_by == 'memory':
                    processes.sort(key=lambda p: p.memory_percent, reverse=True)
                else:
                    processes.sort(key=lambda p: p.cpu_percent, reverse=True)
            except Exception:
                pass
            
            return processes[:limit]
    
    def clear_cache(self) -> None:
        """Clear all cached metrics."""
        with self._lock:
            self._cache.clear()
            self._cache_timestamps.clear()


# Global collector instance
_collector = None
_collector_lock = threading.Lock()


def get_collector() -> MetricsCollector:
    """Get the global metrics collector instance (thread-safe singleton)."""
    global _collector
    if _collector is None:
        with _collector_lock:
            if _collector is None:
                _collector = MetricsCollector()
    return _collector


# Convenience functions
def get_cpu_metrics() -> CPUMetrics:
    """Get CPU metrics."""
    return get_collector().get_cpu_metrics()


def get_memory_metrics() -> MemoryMetrics:
    """Get memory metrics."""
    return get_collector().get_memory_metrics()


def get_disk_metrics() -> List[DiskMetrics]:
    """Get disk metrics."""
    return get_collector().get_disk_metrics()


def get_network_metrics() -> NetworkMetrics:
    """Get network metrics."""
    return get_collector().get_network_metrics()


def get_process_metrics(limit: int = 10, sort_by: str = 'cpu') -> List[ProcessMetrics]:
    """Get process metrics."""
    return get_collector().get_process_metrics(limit, sort_by)
