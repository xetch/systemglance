"""Process monitoring component for SystemGlance."""

from typing import List, Dict, Any, Optional
import psutil

from .base import BaseComponent
from ..formatters import format_bytes, format_percentage


class ProcessComponent(BaseComponent):
    """Component for displaying top processes by resource usage."""
    
    def __init__(self, num_processes: int = 5, sort_by: str = "cpu"):
        """
        Initialize process component.
        
        Args:
            num_processes: Number of top processes to display
            sort_by: Sort criteria - 'cpu', 'memory', or 'name'
        """
        super().__init__("Processes")
        self.num_processes = num_processes
        self.sort_by = sort_by
        self._process_cache: List[Dict[str, Any]] = []
    
    def get_processes(self) -> List[Dict[str, Any]]:
        """
        Get list of processes with their resource usage.
        
        Returns:
            List of process dictionaries with pid, name, cpu, memory info
        """
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info', 'status']):
            try:
                info = proc.info
                processes.append({
                    'pid': info['pid'],
                    'name': info['name'][:20] if info['name'] else 'Unknown',
                    'cpu_percent': info['cpu_percent'] or 0.0,
                    'memory_percent': info['memory_percent'] or 0.0,
                    'memory_bytes': info['memory_info'].rss if info['memory_info'] else 0,
                    'status': info['status'] or 'unknown'
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return processes
    
    def get_top_processes(self) -> List[Dict[str, Any]]:
        """
        Get top processes sorted by the specified criteria.
        
        Returns:
            List of top N processes
        """
        processes = self.get_processes()
        
        if self.sort_by == "cpu":
            key = lambda p: p['cpu_percent']
        elif self.sort_by == "memory":
            key = lambda p: p['memory_percent']
        else:
            key = lambda p: p['name'].lower()
        
        sorted_processes = sorted(processes, key=key, reverse=(self.sort_by != "name"))
        self._process_cache = sorted_processes[:self.num_processes]
        
        return self._process_cache
    
    def set_sort_by(self, sort_by: str) -> None:
        """
        Set the sort criteria.
        
        Args:
            sort_by: New sort criteria
        """
        if sort_by in ("cpu", "memory", "name"):
            self.sort_by = sort_by
    
    def set_num_processes(self, num: int) -> None:
        """
        Set number of processes to display.
        
        Args:
            num: Number of processes (1-20)
        """
        self.num_processes = max(1, min(20, num))
    
    def render(self, width: Optional[int] = None) -> str:
        """
        Render the process list as a formatted string.
        
        Args:
            width: Optional width for rendering
        
        Returns:
            Formatted process list string
        """
        display_width = width or 60
        processes = self.get_top_processes()
        
        lines = []
        lines.append(self._create_header(display_width))
        lines.append("")
        
        # Column headers
        header = f"{'PID':>7} {'Name':<20} {'CPU%':>7} {'MEM%':>7} {'Memory':>10}"
        lines.append(header)
        lines.append("-" * min(len(header), display_width - 4))
        
        if not processes:
            lines.append("  No process data available")
        else:
            for proc in processes:
                line = (
                    f"{proc['pid']:>7} "
                    f"{proc['name']:<20} "
                    f"{proc['cpu_percent']:>6.1f}% "
                    f"{proc['memory_percent']:>6.1f}% "
                    f"{format_bytes(proc['memory_bytes']):>10}"
                )
                lines.append(line)
        
        lines.append("")
        lines.append(f"  Sort: {self.sort_by.upper()} | Showing top {self.num_processes}")
        
        return "\n".join(lines)
    
    def get_data(self) -> Dict[str, Any]:
        """
        Get process data as dictionary.
        
        Returns:
            Dictionary with process information
        """
        processes = self.get_top_processes()
        total_count = len(list(psutil.process_iter()))
        
        return {
            'top_processes': processes,
            'total_count': total_count,
            'sort_by': self.sort_by,
            'num_displayed': len(processes)
        }


class ProcessSummary:
    """Provides summary statistics about running processes."""
    
    @staticmethod
    def get_summary() -> Dict[str, Any]:
        """
        Get summary of all processes.
        
        Returns:
            Dictionary with process summary statistics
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
        
        return {
            'total': total,
            'running': running,
            'sleeping': sleeping,
            'stopped': stopped,
            'zombie': zombie
        }
    
    @staticmethod
    def format_summary() -> str:
        """
        Get formatted summary string.
        
        Returns:
            Formatted summary of process states
        """
        summary = ProcessSummary.get_summary()
        return (
            f"Total: {summary['total']} | "
            f"Running: {summary['running']} | "
            f"Sleeping: {summary['sleeping']} | "
            f"Stopped: {summary['stopped']} | "
            f"Zombie: {summary['zombie']}"
        )
