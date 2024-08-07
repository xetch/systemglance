"""Panel components for grouping and displaying metrics."""

from typing import List, Optional

from .base import Component
from ..formatters import ColorFormatter


class Panel(Component):
    """A bordered panel component for grouping content."""

    BORDER_CHARS = {
        "top_left": "┌",
        "top_right": "┐",
        "bottom_left": "└",
        "bottom_right": "┘",
        "horizontal": "─",
        "vertical": "│",
    }

    def __init__(
        self,
        title: str = "",
        width: int = 60,
        content: Optional[List[str]] = None,
    ):
        """Initialize panel.

        Args:
            title: Panel title.
            width: Panel width.
            content: List of content lines.
        """
        super().__init__(width=width)
        self._title = title
        self._content: List[str] = content or []

    @property
    def title(self) -> str:
        """Get panel title."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Set panel title."""
        self._title = value

    def add_line(self, line: str) -> None:
        """Add a content line."""
        self._content.append(line)

    def clear(self) -> None:
        """Clear all content."""
        self._content.clear()

    def set_content(self, content: List[str]) -> None:
        """Set content lines."""
        self._content = list(content)

    def _render_border_top(self) -> str:
        """Render top border with title."""
        bc = self.BORDER_CHARS
        inner_width = self._width - 2

        if self._title:
            title = f" {self._title} "
            padding = inner_width - len(title)
            left_pad = padding // 2
            right_pad = padding - left_pad
            line = bc["horizontal"] * left_pad + title + bc["horizontal"] * right_pad
        else:
            line = bc["horizontal"] * inner_width

        return bc["top_left"] + line + bc["top_right"]

    def _render_border_bottom(self) -> str:
        """Render bottom border."""
        bc = self.BORDER_CHARS
        inner_width = self._width - 2
        return bc["bottom_left"] + bc["horizontal"] * inner_width + bc["bottom_right"]

    def _render_content_line(self, line: str) -> str:
        """Render a content line with borders."""
        bc = self.BORDER_CHARS
        inner_width = self._width - 2
        
        # Strip ANSI codes for length calculation
        visible_len = len(ColorFormatter.strip_ansi(line))
        padding = inner_width - visible_len
        
        if padding < 0:
            # Truncate if too long
            line = line[:inner_width]
            padding = 0

        return bc["vertical"] + line + " " * padding + bc["vertical"]

    def render(self) -> str:
        """Render the complete panel."""
        lines = [self._render_border_top()]

        for content_line in self._content:
            lines.append(self._render_content_line(content_line))

        # Add empty line if no content
        if not self._content:
            lines.append(self._render_content_line(""))

        lines.append(self._render_border_bottom())

        return "\n".join(lines)


class MetricPanel(Panel):
    """Panel specialized for displaying system metrics."""

    def __init__(
        self,
        title: str = "Metrics",
        width: int = 60,
    ):
        """Initialize metric panel.

        Args:
            title: Panel title.
            width: Panel width.
        """
        super().__init__(title=title, width=width)
        self._components: List[Component] = []

    def add_component(self, component: Component) -> None:
        """Add a component to display."""
        self._components.append(component)

    def clear_components(self) -> None:
        """Clear all components."""
        self._components.clear()

    def render(self) -> str:
        """Render panel with all components."""
        self._content.clear()
        for component in self._components:
            if component.visible:
                rendered = component.render()
                for line in rendered.split("\n"):
                    self._content.append(line)
        return super().render()
