"""Data export functionality for SystemGlance metrics."""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class MetricSnapshot:
    """A snapshot of system metrics at a point in time."""
    timestamp: str
    cpu_percent: float
    memory_percent: float
    memory_used_gb: float
    memory_total_gb: float
    disk_usage: Dict[str, Dict[str, Any]]
    network_sent_bytes: int
    network_recv_bytes: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert snapshot to dictionary."""
        return asdict(self)


class MetricsHistory:
    """Maintains a history of metric snapshots."""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._snapshots: List[MetricSnapshot] = []
    
    def add_snapshot(self, snapshot: MetricSnapshot) -> None:
        """Add a new snapshot to history."""
        self._snapshots.append(snapshot)
        if len(self._snapshots) > self.max_size:
            self._snapshots.pop(0)
    
    def get_snapshots(self, count: Optional[int] = None) -> List[MetricSnapshot]:
        """Get recent snapshots."""
        if count is None:
            return self._snapshots.copy()
        return self._snapshots[-count:]
    
    def clear(self) -> None:
        """Clear all snapshots."""
        self._snapshots.clear()
    
    def __len__(self) -> int:
        return len(self._snapshots)


class DataExporter:
    """Export metrics data to various formats."""
    
    def __init__(self, history: MetricsHistory):
        self.history = history
    
    def export_json(self, filepath: Path, count: Optional[int] = None) -> bool:
        """Export metrics history to JSON file."""
        try:
            snapshots = self.history.get_snapshots(count)
            data = {
                "exported_at": datetime.now().isoformat(),
                "snapshot_count": len(snapshots),
                "snapshots": [s.to_dict() for s in snapshots]
            }
            
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except (IOError, OSError):
            return False
    
    def export_csv(self, filepath: Path, count: Optional[int] = None) -> bool:
        """Export metrics history to CSV file."""
        try:
            snapshots = self.history.get_snapshots(count)
            if not snapshots:
                return False
            
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            fieldnames = [
                'timestamp', 'cpu_percent', 'memory_percent',
                'memory_used_gb', 'memory_total_gb',
                'network_sent_bytes', 'network_recv_bytes'
            ]
            
            with open(filepath, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for snapshot in snapshots:
                    row = {
                        'timestamp': snapshot.timestamp,
                        'cpu_percent': snapshot.cpu_percent,
                        'memory_percent': snapshot.memory_percent,
                        'memory_used_gb': snapshot.memory_used_gb,
                        'memory_total_gb': snapshot.memory_total_gb,
                        'network_sent_bytes': snapshot.network_sent_bytes,
                        'network_recv_bytes': snapshot.network_recv_bytes
                    }
                    writer.writerow(row)
            
            return True
        except (IOError, OSError):
            return False
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of collected metrics."""
        snapshots = self.history.get_snapshots()
        
        if not snapshots:
            return {
                "snapshot_count": 0,
                "duration": "N/A",
                "avg_cpu": 0,
                "avg_memory": 0,
                "max_cpu": 0,
                "max_memory": 0
            }
        
        cpu_values = [s.cpu_percent for s in snapshots]
        memory_values = [s.memory_percent for s in snapshots]
        
        first_time = datetime.fromisoformat(snapshots[0].timestamp)
        last_time = datetime.fromisoformat(snapshots[-1].timestamp)
        duration = last_time - first_time
        
        return {
            "snapshot_count": len(snapshots),
            "duration": str(duration),
            "avg_cpu": sum(cpu_values) / len(cpu_values),
            "avg_memory": sum(memory_values) / len(memory_values),
            "max_cpu": max(cpu_values),
            "max_memory": max(memory_values),
            "min_cpu": min(cpu_values),
            "min_memory": min(memory_values)
        }


def create_snapshot(metrics_collector) -> MetricSnapshot:
    """Create a metric snapshot from current system state."""
    from .metrics import get_cpu_percent, get_memory_info, get_disk_info, get_network_info
    
    memory = get_memory_info()
    disk = get_disk_info()
    network = get_network_info()
    
    disk_usage = {}
    for d in disk:
        disk_usage[d['mountpoint']] = {
            'percent': d['percent'],
            'used_gb': d['used'] / (1024**3),
            'total_gb': d['total'] / (1024**3)
        }
    
    return MetricSnapshot(
        timestamp=datetime.now().isoformat(),
        cpu_percent=get_cpu_percent(),
        memory_percent=memory['percent'],
        memory_used_gb=memory['used'] / (1024**3),
        memory_total_gb=memory['total'] / (1024**3),
        disk_usage=disk_usage,
        network_sent_bytes=network['bytes_sent'],
        network_recv_bytes=network['bytes_recv']
    )
