"""Alert display panel component."""

from typing import Optional
import time

from .base import Component
from ..alerts import AlertManager, AlertLevel, Alert
from ..themes import Theme


class AlertsPanel(Component):
    """Panel for displaying active alerts."""
    
    def __init__(self, alert_manager: AlertManager, theme: Theme):
        self.alert_manager = alert_manager
        self.theme = theme
        self._blink_state = True
        self._last_blink = time.time()
        self._blink_interval = 0.5
    
    def _get_level_color(self, level: AlertLevel) -> str:
        """Get color code for alert level."""
        colors = {
            AlertLevel.INFO: self.theme.info_color,
            AlertLevel.WARNING: self.theme.warning_color,
            AlertLevel.CRITICAL: self.theme.critical_color,
        }
        return colors.get(level, self.theme.text_color)
    
    def _get_level_icon(self, level: AlertLevel) -> str:
        """Get icon for alert level."""
        icons = {
            AlertLevel.INFO: "ℹ",
            AlertLevel.WARNING: "⚠",
            AlertLevel.CRITICAL: "✖",
        }
        return icons.get(level, "●")
    
    def _format_age(self, alert: Alert) -> str:
        """Format alert age for display."""
        age = alert.age_seconds()
        if age < 60:
            return f"{int(age)}s ago"
        elif age < 3600:
            return f"{int(age / 60)}m ago"
        else:
            return f"{int(age / 3600)}h ago"
    
    def _update_blink(self) -> None:
        """Update blink state for critical alerts."""
        now = time.time()
        if now - self._last_blink >= self._blink_interval:
            self._blink_state = not self._blink_state
            self._last_blink = now
    
    def render(self, width: int, height: int) -> list[str]:
        """Render the alerts panel."""
        self._update_blink()
        lines = []
        
        # Header
        status_indicator = "●" if self.alert_manager.is_enabled else "○"
        status_color = self.theme.ok_color if self.alert_manager.is_enabled else self.theme.dim_color
        header = f"{status_color}{status_indicator}{self.theme.reset} Alerts"
        
        active_count = len(self.alert_manager.active_alerts)
        if active_count > 0:
            highest = self.alert_manager.get_highest_level()
            count_color = self._get_level_color(highest) if highest else self.theme.text_color
            header += f" {count_color}({active_count}){self.theme.reset}"
        
        lines.append(self._center_text(header, width))
        lines.append(self.theme.dim_color + "─" * width + self.theme.reset)
        
        available_height = height - 2
        
        if not self.alert_manager.is_enabled:
            lines.append(self._center_text(
                f"{self.theme.dim_color}Alerts disabled{self.theme.reset}",
                width
            ))
            return lines
        
        if not self.alert_manager.active_alerts:
            lines.append(self._center_text(
                f"{self.theme.ok_color}No active alerts{self.theme.reset}",
                width
            ))
            return lines
        
        # Sort alerts by level (critical first)
        sorted_alerts = sorted(
            self.alert_manager.active_alerts,
            key=lambda a: (a.level == AlertLevel.CRITICAL, a.level == AlertLevel.WARNING),
            reverse=True
        )
        
        for i, alert in enumerate(sorted_alerts[:available_height]):
            line = self._format_alert_line(alert, width)
            lines.append(line)
        
        remaining = len(sorted_alerts) - available_height
        if remaining > 0:
            lines.append(self._center_text(
                f"{self.theme.dim_color}+{remaining} more...{self.theme.reset}",
                width
            ))
        
        return lines
    
    def _format_alert_line(self, alert: Alert, width: int) -> str:
        """Format a single alert line."""
        color = self._get_level_color(alert.level)
        icon = self._get_level_icon(alert.level)
        age = self._format_age(alert)
        
        # Blink critical alerts
        if alert.level == AlertLevel.CRITICAL and not self._blink_state:
            icon = " "
        
        # Truncate message if needed
        age_width = len(age) + 2
        icon_width = 3
        available = width - age_width - icon_width
        
        message = alert.message
        if len(message) > available:
            message = message[:available - 3] + "..."
        
        return (
            f"{color}{icon}{self.theme.reset} "
            f"{message:<{available}} "
            f"{self.theme.dim_color}{age}{self.theme.reset}"
        )
    
    def _center_text(self, text: str, width: int) -> str:
        """Center text within width, accounting for ANSI codes."""
        # Strip ANSI codes to get visible length
        import re
        visible = re.sub(r'\x1b\[[0-9;]*m', '', text)
        padding = (width - len(visible)) // 2
        return " " * padding + text
    
    def get_min_height(self) -> int:
        return 4
    
    def get_min_width(self) -> int:
        return 30
