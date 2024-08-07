"""Progress bar components for metric visualization."""

from typing import Optional, Tuple

from .base import Component
from ..formatters import ColorFormatter


class ProgressBar(Component):
    """A horizontal progress bar component."""

    FILL_CHAR = "█"
    EMPTY_CHAR = "░"

    def __init__(
        self,
        value: float = 0.0,
        max_value: float = 100.0,
        width: int = 40,
        show_percentage: bool = True,
        color_thresholds: Optional[Tuple[float, float]] = None,
    ):
        """Initialize progress bar.

        Args:
            value: Current value.
            max_value: Maximum value (100%).
            width: Bar width in characters.
            show_percentage: Whether to show percentage label.
            color_thresholds: Tuple of (warning, critical) thresholds.
        """
        super().__init__(width=width)
        self._value = value
        self._max_value = max_value
        self._show_percentage = show_percentage
        self._color_thresholds = color_thresholds or (70.0, 90.0)

    @property
    def value(self) -> float:
        """Get current value."""
        return self._value

    @value.setter
    def value(self, val: float) -> None:
        """Set current value."""
        self._value = max(0.0, min(val, self._max_value))

    @property
    def percentage(self) -> float:
        """Get value as percentage."""
        if self._max_value == 0:
            return 0.0
        return (self._value / self._max_value) * 100.0

    def _get_color(self) -> str:
        """Get color based on current percentage."""
        pct = self.percentage
        warning, critical = self._color_thresholds

        if pct >= critical:
            return "red"
        elif pct >= warning:
            return "yellow"
        return "green"

    def render(self) -> str:
        """Render the progress bar."""
        bar_width = self._width
        if self._show_percentage:
            bar_width -= 7  # Space for " XXX.X%"

        filled = int((self.percentage / 100.0) * bar_width)
        empty = bar_width - filled

        bar = self.FILL_CHAR * filled + self.EMPTY_CHAR * empty
        color = self._get_color()
        colored_bar = ColorFormatter.colorize(bar, color)

        if self._show_percentage:
            return f"{colored_bar} {self.percentage:5.1f}%"
        return colored_bar


class CPUBar(ProgressBar):
    """Progress bar optimized for CPU usage display."""

    def __init__(
        self,
        value: float = 0.0,
        width: int = 40,
        core_id: Optional[int] = None,
    ):
        """Initialize CPU bar.

        Args:
            value: CPU usage percentage.
            width: Bar width.
            core_id: Optional core identifier.
        """
        super().__init__(
            value=value,
            max_value=100.0,
            width=width,
            show_percentage=True,
            color_thresholds=(60.0, 85.0),
        )
        self._core_id = core_id

    def render(self) -> str:
        """Render CPU bar with optional core label."""
        bar = super().render()
        if self._core_id is not None:
            return f"Core {self._core_id}: {bar}"
        return f"CPU: {bar}"


class MemoryBar(ProgressBar):
    """Progress bar for memory usage display."""

    def __init__(
        self,
        used: float = 0.0,
        total: float = 100.0,
        width: int = 40,
    ):
        """Initialize memory bar.

        Args:
            used: Used memory in bytes.
            total: Total memory in bytes.
            width: Bar width.
        """
        super().__init__(
            value=used,
            max_value=total,
            width=width,
            show_percentage=True,
            color_thresholds=(70.0, 90.0),
        )
        self._used = used
        self._total = total

    def _format_size(self, size: float) -> str:
        """Format size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024.0:
                return f"{size:.1f}{unit}"
            size /= 1024.0
        return f"{size:.1f}PB"

    def render(self) -> str:
        """Render memory bar with size labels."""
        bar = super().render()
        used_str = self._format_size(self._used)
        total_str = self._format_size(self._total)
        return f"MEM: {bar} ({used_str}/{total_str})"
