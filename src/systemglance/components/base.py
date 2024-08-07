"""Base component class for UI elements."""

from abc import ABC, abstractmethod
from typing import Optional


class Component(ABC):
    """Abstract base class for all UI components."""

    def __init__(self, width: Optional[int] = None):
        """Initialize component.

        Args:
            width: Component width in characters. None for auto.
        """
        self._width = width
        self._visible = True

    @property
    def width(self) -> Optional[int]:
        """Get component width."""
        return self._width

    @width.setter
    def width(self, value: Optional[int]) -> None:
        """Set component width."""
        if value is not None and value < 1:
            raise ValueError("Width must be at least 1")
        self._width = value

    @property
    def visible(self) -> bool:
        """Check if component is visible."""
        return self._visible

    def show(self) -> None:
        """Make component visible."""
        self._visible = True

    def hide(self) -> None:
        """Hide component."""
        self._visible = False

    @abstractmethod
    def render(self) -> str:
        """Render the component to a string.

        Returns:
            String representation of the component.
        """
        pass

    def __str__(self) -> str:
        """Return rendered component."""
        if not self._visible:
            return ""
        return self.render()
