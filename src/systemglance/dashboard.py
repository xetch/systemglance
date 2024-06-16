"""Main dashboard module for SystemGlance."""

from .config import Config
from .metrics import MetricsCollector, CPUMetrics, MemoryMetrics


class Dashboard:
    """Terminal-based system metrics dashboard."""
    
    def __init__(self, config: Config = None):
        """Initialize the dashboard with optional config."""
        self.config = config or Config()
        self.collector = MetricsCollector()
        self._running = False
    
    def _format_cpu_display(self, cpu: CPUMetrics) -> str:
        """Format CPU metrics for display."""
        lines = [
            "CPU Usage",
            f"  Overall: {cpu.percent:5.1f}% {cpu.usage_bar}",
        ]
        
        if cpu.frequency:
            lines.append(f"  Frequency: {cpu.frequency:.0f} MHz")
        
        lines.append(f"  Cores: {cpu.count}")
        
        return "\n".join(lines)
    
    def _format_memory_display(self, mem: MemoryMetrics) -> str:
        """Format memory metrics for display."""
        return "\n".join([
            "Memory Usage",
            f"  Used: {mem.percent:5.1f}% {mem.usage_bar}",
            f"  {mem.used_gb:.1f} GB / {mem.total_gb:.1f} GB",
            f"  Available: {mem.available_gb:.1f} GB",
        ])
    
    def render_frame(self) -> str:
        """Render a single frame of the dashboard."""
        cpu = self.collector.get_cpu_metrics()
        memory = self.collector.get_memory_metrics()
        
        sections = [
            "═" * 40,
            "       SYSTEM GLANCE",
            "═" * 40,
            "",
            self._format_cpu_display(cpu),
            "",
            self._format_memory_display(memory),
            "",
            "═" * 40,
        ]
        
        return "\n".join(sections)
    
    def start(self) -> None:
        """Start the dashboard display loop."""
        self.collector.initialize_cpu_monitoring()
        self._running = True
    
    def stop(self) -> None:
        """Stop the dashboard display loop."""
        self._running = False
