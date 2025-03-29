"""Alert system for threshold-based notifications."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional
import time


class AlertLevel(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Alert:
    """Represents a triggered alert."""
    level: AlertLevel
    metric: str
    message: str
    value: float
    threshold: float
    timestamp: float = field(default_factory=time.time)
    acknowledged: bool = False
    
    def acknowledge(self) -> None:
        """Mark alert as acknowledged."""
        self.acknowledged = True
    
    def age_seconds(self) -> float:
        """Get alert age in seconds."""
        return time.time() - self.timestamp
    
    def __str__(self) -> str:
        return f"[{self.level.value.upper()}] {self.message}"


@dataclass
class AlertThreshold:
    """Configuration for an alert threshold."""
    metric: str
    warning_threshold: float
    critical_threshold: float
    message_template: str = "{metric} is at {value:.1f}% (threshold: {threshold:.1f}%)"
    cooldown_seconds: float = 60.0  # Don't re-alert for same condition
    
    def check(self, value: float) -> Optional[AlertLevel]:
        """Check if value exceeds thresholds."""
        if value >= self.critical_threshold:
            return AlertLevel.CRITICAL
        elif value >= self.warning_threshold:
            return AlertLevel.WARNING
        return None
    
    def create_alert(self, value: float, level: AlertLevel) -> Alert:
        """Create an alert for the given value and level."""
        threshold = self.critical_threshold if level == AlertLevel.CRITICAL else self.warning_threshold
        message = self.message_template.format(
            metric=self.metric,
            value=value,
            threshold=threshold
        )
        return Alert(
            level=level,
            metric=self.metric,
            message=message,
            value=value,
            threshold=threshold
        )


class AlertManager:
    """Manages alert thresholds and triggered alerts."""
    
    def __init__(self, max_alerts: int = 100):
        self.thresholds: list[AlertThreshold] = []
        self.active_alerts: list[Alert] = []
        self.alert_history: list[Alert] = []
        self.max_alerts = max_alerts
        self._last_alert_time: dict[str, float] = {}
        self._callbacks: list[Callable[[Alert], None]] = []
        self._enabled = True
    
    def add_threshold(self, threshold: AlertThreshold) -> None:
        """Add an alert threshold."""
        self.thresholds.append(threshold)
    
    def remove_threshold(self, metric: str) -> None:
        """Remove all thresholds for a metric."""
        self.thresholds = [t for t in self.thresholds if t.metric != metric]
    
    def add_callback(self, callback: Callable[[Alert], None]) -> None:
        """Add a callback to be called when an alert is triggered."""
        self._callbacks.append(callback)
    
    def enable(self) -> None:
        """Enable alert checking."""
        self._enabled = True
    
    def disable(self) -> None:
        """Disable alert checking."""
        self._enabled = False
    
    def toggle(self) -> bool:
        """Toggle alert checking. Returns new state."""
        self._enabled = not self._enabled
        return self._enabled
    
    @property
    def is_enabled(self) -> bool:
        return self._enabled
    
    def check_metric(self, metric: str, value: float) -> Optional[Alert]:
        """Check a metric value against thresholds."""
        if not self._enabled:
            return None
        
        for threshold in self.thresholds:
            if threshold.metric != metric:
                continue
            
            level = threshold.check(value)
            if level is None:
                # Value is below thresholds, clear any active alerts
                self._clear_metric_alerts(metric)
                continue
            
            # Check cooldown
            last_time = self._last_alert_time.get(metric, 0)
            if time.time() - last_time < threshold.cooldown_seconds:
                continue
            
            # Create and register alert
            alert = threshold.create_alert(value, level)
            self._register_alert(alert)
            return alert
        
        return None
    
    def check_all(self, metrics: dict[str, float]) -> list[Alert]:
        """Check multiple metrics at once."""
        alerts = []
        for metric, value in metrics.items():
            alert = self.check_metric(metric, value)
            if alert:
                alerts.append(alert)
        return alerts
    
    def _register_alert(self, alert: Alert) -> None:
        """Register a new alert."""
        self._last_alert_time[alert.metric] = alert.timestamp
        self.active_alerts.append(alert)
        self.alert_history.append(alert)
        
        # Trim history if needed
        if len(self.alert_history) > self.max_alerts:
            self.alert_history = self.alert_history[-self.max_alerts:]
        
        # Call callbacks
        for callback in self._callbacks:
            try:
                callback(alert)
            except Exception:
                pass  # Don't let callback errors break the alert system
    
    def _clear_metric_alerts(self, metric: str) -> None:
        """Clear active alerts for a metric."""
        self.active_alerts = [a for a in self.active_alerts if a.metric != metric]
    
    def acknowledge_all(self) -> int:
        """Acknowledge all active alerts. Returns count acknowledged."""
        count = len(self.active_alerts)
        for alert in self.active_alerts:
            alert.acknowledge()
        self.active_alerts.clear()
        return count
    
    def get_active_alerts(self, level: Optional[AlertLevel] = None) -> list[Alert]:
        """Get active alerts, optionally filtered by level."""
        if level is None:
            return list(self.active_alerts)
        return [a for a in self.active_alerts if a.level == level]
    
    def get_highest_level(self) -> Optional[AlertLevel]:
        """Get the highest severity level among active alerts."""
        if not self.active_alerts:
            return None
        
        if any(a.level == AlertLevel.CRITICAL for a in self.active_alerts):
            return AlertLevel.CRITICAL
        if any(a.level == AlertLevel.WARNING for a in self.active_alerts):
            return AlertLevel.WARNING
        return AlertLevel.INFO
    
    def clear_all(self) -> None:
        """Clear all active alerts and history."""
        self.active_alerts.clear()
        self.alert_history.clear()
        self._last_alert_time.clear()


def create_default_thresholds() -> list[AlertThreshold]:
    """Create default alert thresholds for common metrics."""
    return [
        AlertThreshold(
            metric="cpu",
            warning_threshold=80.0,
            critical_threshold=95.0,
            message_template="CPU usage is at {value:.1f}%"
        ),
        AlertThreshold(
            metric="memory",
            warning_threshold=85.0,
            critical_threshold=95.0,
            message_template="Memory usage is at {value:.1f}%"
        ),
        AlertThreshold(
            metric="disk",
            warning_threshold=80.0,
            critical_threshold=90.0,
            message_template="Disk usage is at {value:.1f}%"
        ),
        AlertThreshold(
            metric="swap",
            warning_threshold=50.0,
            critical_threshold=80.0,
            message_template="Swap usage is at {value:.1f}%"
        ),
    ]
