"""Input handling for SystemGlance dashboard."""

import sys
import termios
import tty
from typing import Optional, Callable, Dict, Any
from enum import Enum, auto


class Action(Enum):
    """Available user actions."""
    QUIT = auto()
    REFRESH = auto()
    HELP = auto()
    INCREASE_INTERVAL = auto()
    DECREASE_INTERVAL = auto()
    TOGGLE_ALERTS = auto()
    CLEAR_ALERTS = auto()
    EXPORT_JSON = auto()
    EXPORT_CSV = auto()
    NONE = auto()


KEY_BINDINGS: Dict[str, Action] = {
    'q': Action.QUIT,
    'Q': Action.QUIT,
    'r': Action.REFRESH,
    'R': Action.REFRESH,
    'h': Action.HELP,
    'H': Action.HELP,
    '?': Action.HELP,
    '+': Action.INCREASE_INTERVAL,
    '=': Action.INCREASE_INTERVAL,
    '-': Action.DECREASE_INTERVAL,
    '_': Action.DECREASE_INTERVAL,
    'a': Action.TOGGLE_ALERTS,
    'A': Action.TOGGLE_ALERTS,
    'c': Action.CLEAR_ALERTS,
    'C': Action.EXPORT_CSV,
    'e': Action.EXPORT_JSON,
    'E': Action.EXPORT_JSON,
}


class InputHandler:
    """Handle keyboard input for the dashboard."""
    
    def __init__(self):
        self._old_settings = None
        self._callbacks: Dict[Action, Callable] = {}
    
    def register_callback(self, action: Action, callback: Callable) -> None:
        """Register a callback for an action."""
        self._callbacks[action] = callback
    
    def setup(self) -> None:
        """Set up terminal for raw input."""
        try:
            self._old_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())
        except termios.error:
            pass
    
    def cleanup(self) -> None:
        """Restore terminal settings."""
        if self._old_settings:
            try:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._old_settings)
            except termios.error:
                pass
    
    def get_key(self, timeout: float = 0.1) -> Optional[str]:
        """Get a keypress with timeout."""
        import select
        
        try:
            ready, _, _ = select.select([sys.stdin], [], [], timeout)
            if ready:
                return sys.stdin.read(1)
        except (ValueError, OSError):
            pass
        
        return None
    
    def get_action(self, timeout: float = 0.1) -> Action:
        """Get the action corresponding to a keypress."""
        key = self.get_key(timeout)
        
        if key is None:
            return Action.NONE
        
        return KEY_BINDINGS.get(key, Action.NONE)
    
    def handle_input(self, timeout: float = 0.1) -> Action:
        """Handle input and execute registered callbacks."""
        action = self.get_action(timeout)
        
        if action != Action.NONE and action in self._callbacks:
            self._callbacks[action]()
        
        return action
    
    def __enter__(self):
        self.setup()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()
        return False


def get_key_description(action: Action) -> str:
    """Get the key(s) that trigger an action."""
    keys = [k for k, a in KEY_BINDINGS.items() if a == action]
    return "/".join(keys[:2]) if keys else "?"
