"""Help panel component for displaying keyboard shortcuts."""

from typing import Optional
from .base import Component
from ..input_handler import InputHandler, DEFAULT_BINDINGS


class HelpPanel(Component):
    """Component that displays help information and keyboard shortcuts."""
    
    def __init__(self, input_handler: Optional[InputHandler] = None):
        """Initialize the help panel.
        
        Args:
            input_handler: Input handler to get bindings from
        """
        super().__init__("Help")
        self.input_handler = input_handler
        self._visible = False
    
    @property
    def visible(self) -> bool:
        """Check if help panel is visible."""
        return self._visible
    
    def toggle(self) -> None:
        """Toggle help panel visibility."""
        self._visible = not self._visible
    
    def show(self) -> None:
        """Show the help panel."""
        self._visible = True
    
    def hide(self) -> None:
        """Hide the help panel."""
        self._visible = False
    
    def render(self, width: Optional[int] = None) -> str:
        """Render the help panel.
        
        Args:
            width: Available width for rendering
            
        Returns:
            Rendered help panel string
        """
        if not self._visible:
            return ""
        
        width = width or 60
        lines = []
        
        # Header
        header = "╔" + "═" * (width - 2) + "╗"
        lines.append(header)
        
        title = " Help - Keyboard Shortcuts "
        title_line = "║" + title.center(width - 2) + "║"
        lines.append(title_line)
        
        separator = "╠" + "═" * (width - 2) + "╣"
        lines.append(separator)
        
        # Key bindings
        bindings = [
            ("q / Q", "Quit application"),
            ("r / R", "Force refresh"),
            ("Space / p", "Pause/resume auto-refresh"),
            ("+", "Increase refresh interval"),
            ("-", "Decrease refresh interval"),
            ("h / ?", "Toggle this help"),
            ("↑ / k", "Scroll up"),
            ("↓ / j", "Scroll down"),
            ("Tab / n", "Next panel"),
            ("N", "Previous panel"),
        ]
        
        for key, description in bindings:
            content = f"  {key:<14} {description}"
            padded = content.ljust(width - 2)
            lines.append(f"║{padded}║")
        
        # Empty line before footer
        lines.append("║" + " " * (width - 2) + "║")
        
        # Footer
        footer_text = " Press 'h' to close "
        footer_line = "║" + footer_text.center(width - 2) + "║"
        lines.append(footer_line)
        
        bottom = "╚" + "═" * (width - 2) + "╝"
        lines.append(bottom)
        
        return '\n'.join(lines)
    
    def get_overlay_position(self, screen_width: int, screen_height: int) -> tuple:
        """Calculate position to center the help panel.
        
        Args:
            screen_width: Total screen width
            screen_height: Total screen height
            
        Returns:
            Tuple of (x, y) position for top-left corner
        """
        panel_width = 60
        panel_height = 16  # Approximate height
        
        x = max(0, (screen_width - panel_width) // 2)
        y = max(0, (screen_height - panel_height) // 2)
        
        return (x, y)
