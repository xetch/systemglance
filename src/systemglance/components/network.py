"""Network I/O monitoring component."""

from typing import Dict, Optional, Tuple
import time

from .base import Component
from .bars import ProgressBar
from ..metrics import MetricsCollector
from ..formatters import format_bytes


class NetworkMonitor(Component):
    """Component for monitoring network I/O statistics."""
    
    def __init__(
        self,
        metrics_collector: MetricsCollector,
        width: int = 50,
        show_totals: bool = True,
        max_bandwidth: int = 100 * 1024 * 1024  # 100 MB/s default max
    ):
        super().__init__()
        self.metrics = metrics_collector
        self.width = width
        self.show_totals = show_totals
        self.max_bandwidth = max_bandwidth
        
        # For calculating rates
        self._last_stats: Optional[Dict] = None
        self._last_time: Optional[float] = None
        self._current_rates: Dict[str, Tuple[float, float]] = {}
    
    def _calculate_rates(self, current_stats: Dict) -> Dict[str, Tuple[float, float]]:
        """Calculate bytes per second for each interface."""
        current_time = time.time()
        rates = {}
        
        if self._last_stats is None or self._last_time is None:
            self._last_stats = current_stats
            self._last_time = current_time
            return {iface: (0.0, 0.0) for iface in current_stats}
        
        time_delta = current_time - self._last_time
        if time_delta <= 0:
            return self._current_rates
        
        for iface, stats in current_stats.items():
            if iface in self._last_stats:
                last = self._last_stats[iface]
                bytes_sent_delta = stats['bytes_sent'] - last['bytes_sent']
                bytes_recv_delta = stats['bytes_recv'] - last['bytes_recv']
                
                send_rate = bytes_sent_delta / time_delta
                recv_rate = bytes_recv_delta / time_delta
                rates[iface] = (send_rate, recv_rate)
            else:
                rates[iface] = (0.0, 0.0)
        
        self._last_stats = current_stats
        self._last_time = current_time
        self._current_rates = rates
        
        return rates
    
    def _get_rate_color(self, rate: float) -> str:
        """Get color based on transfer rate."""
        if rate > 50 * 1024 * 1024:  # > 50 MB/s
            return "\033[91m"  # Red (high activity)
        elif rate > 10 * 1024 * 1024:  # > 10 MB/s
            return "\033[93m"  # Yellow
        elif rate > 1 * 1024 * 1024:  # > 1 MB/s
            return "\033[92m"  # Green
        else:
            return "\033[94m"  # Blue (low activity)
    
    def render(self) -> str:
        """Render network statistics display."""
        network_stats = self.metrics.get_network_stats()
        rates = self._calculate_rates(network_stats)
        
        lines = []
        lines.append(self._apply_style("\033[1m── Network I/O ──\033[0m"))
        lines.append("")
        
        # Filter out loopback and inactive interfaces
        active_interfaces = {
            iface: stats for iface, stats in network_stats.items()
            if not iface.startswith('lo') and (
                stats['bytes_sent'] > 0 or stats['bytes_recv'] > 0
            )
        }
        
        if not active_interfaces:
            lines.append("  No active network interfaces")
            return "\n".join(lines)
        
        for iface, stats in active_interfaces.items():
            send_rate, recv_rate = rates.get(iface, (0.0, 0.0))
            
            # Interface header
            lines.append(f"  \033[1m{iface}\033[0m")
            
            # Upload rate
            send_color = self._get_rate_color(send_rate)
            send_percent = min(100, (send_rate / self.max_bandwidth) * 100)
            send_bar = ProgressBar(
                percentage=send_percent,
                width=self.width - 20,
                filled_char="▲",
                empty_char="░"
            )
            lines.append(
                f"    ↑ {send_color}{format_bytes(send_rate)}/s\033[0m "
                f"{send_bar.render()}"
            )
            
            # Download rate
            recv_color = self._get_rate_color(recv_rate)
            recv_percent = min(100, (recv_rate / self.max_bandwidth) * 100)
            recv_bar = ProgressBar(
                percentage=recv_percent,
                width=self.width - 20,
                filled_char="▼",
                empty_char="░"
            )
            lines.append(
                f"    ↓ {recv_color}{format_bytes(recv_rate)}/s\033[0m "
                f"{recv_bar.render()}"
            )
            
            # Total transferred (optional)
            if self.show_totals:
                lines.append(
                    f"    Total: ↑ {format_bytes(stats['bytes_sent'])} "
                    f"↓ {format_bytes(stats['bytes_recv'])}"
                )
            
            lines.append("")
        
        return "\n".join(lines)


class NetworkSummary(Component):
    """Compact network summary component."""
    
    def __init__(self, metrics_collector: MetricsCollector):
        super().__init__()
        self.metrics = metrics_collector
        self._last_total: Optional[Tuple[int, int]] = None
        self._last_time: Optional[float] = None
    
    def render(self) -> str:
        """Render compact network summary."""
        stats = self.metrics.get_network_stats()
        
        total_sent = sum(s['bytes_sent'] for s in stats.values())
        total_recv = sum(s['bytes_recv'] for s in stats.values())
        
        current_time = time.time()
        send_rate = recv_rate = 0.0
        
        if self._last_total and self._last_time:
            time_delta = current_time - self._last_time
            if time_delta > 0:
                send_rate = (total_sent - self._last_total[0]) / time_delta
                recv_rate = (total_recv - self._last_total[1]) / time_delta
        
        self._last_total = (total_sent, total_recv)
        self._last_time = current_time
        
        return (
            f"Net: ↑{format_bytes(send_rate)}/s "
            f"↓{format_bytes(recv_rate)}/s"
        )
