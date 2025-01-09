"""Keyboard input handling for interactive controls."""

import sys
import select
import termios
import tty
from typing import Optional, Callable, Dict
from dataclasses import dataclass
from enum import Enum, auto


class KeyAction(Enum):
    """Available keyboard actions."""
    QUIT = auto()
    REFRESH = auto()
    PAUSE = auto()
    INCREASE_INTERVAL = auto()
    DECREASE_INTERVAL = auto()
    TOGGLE_HELP = auto()
    SCROLL_UP = auto()
    SCROLL_DOWN = auto()
    NEXT_PANEL = auto()
    PREV_PANEL = auto()


@dataclass
class KeyBinding:
    """A key binding configuration."""
    key: str
    action: KeyAction
    description: str


DEFAULT_BINDINGS: Dict[str, KeyBinding] = {
    'q': KeyBinding('q', KeyAction.QUIT, 'Quit application'),
    'Q': KeyBinding('Q', KeyAction.QUIT, 'Quit application'),
    'r': KeyBinding('r', KeyAction.REFRESH, 'Force refresh'),
    'R': KeyBinding('R', KeyAction.REFRESH, 'Force refresh'),
    ' ': KeyBinding('space', KeyAction.PAUSE, 'Pause/resume updates'),
    'p': KeyBinding('p', KeyAction.PAUSE, 'Pause/resume updates'),
    '+': KeyBinding('+', KeyAction.INCREASE_INTERVAL, 'Increase refresh interval'),
    '=': KeyBinding('=', KeyAction.INCREASE_INTERVAL, 'Increase refresh interval'),
    '-': KeyBinding('-', KeyAction.DECREASE_INTERVAL, 'Decrease refresh interval'),
    'h': KeyBinding('h', KeyAction.TOGGLE_HELP, 'Toggle help display'),
    '?': KeyBinding('?', KeyAction.TOGGLE_HELP, 'Toggle help display'),
    'k': KeyBinding('k', KeyAction.SCROLL_UP, 'Scroll up'),
    'j': KeyBinding('j', KeyAction.SCROLL_DOWN, 'Scroll down'),
    '\t': KeyBinding('tab', KeyAction.NEXT_PANEL, 'Next panel'),
    'n': KeyBinding('n', KeyAction.NEXT_PANEL, 'Next panel'),
    'N': KeyBinding('N', KeyAction.PREV_PANEL, 'Previous panel'),
}


class InputHandler:
    """Non-blocking keyboard input handler."""
    
    def __init__(self, bindings: Optional[Dict[str, KeyBinding]] = None):
        """Initialize the input handler.
        
        Args:
            bindings: Custom key bindings, uses defaults if None
        """
        self.bindings = bindings or DEFAULT_BINDINGS
        self._old_settings = None
        self._is_raw_mode = False
        self._callbacks: Dict[KeyAction, Callable] = {}
    
    def register_callback(self, action: KeyAction, callback: Callable) -> None:
        """Register a callback for a specific action.
        
        Args:
            action: The action to handle
            callback: Function to call when action is triggered
        """
        self._callbacks[action] = callback
    
    def enter_raw_mode(self) -> None:
        """Enter raw terminal mode for character-by-character input."""
        if self._is_raw_mode:
            return
        
        try:
            self._old_settings = termios.tcgetattr(sys.stdin)
            tty.setcbreak(sys.stdin.fileno())
            self._is_raw_mode = True
        except (termios.error, AttributeError):
            # Not a terminal or termios not available
            pass
    
    def exit_raw_mode(self) -> None:
        """Restore terminal to normal mode."""
        if self._old_settings is not None:
            try:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._old_settings)
            except termios.error:
                pass
            self._is_raw_mode = False
            self._old_settings = None
    
    def check_input(self, timeout: float = 0.0) -> Optional[KeyAction]:
        """Check for keyboard input without blocking.
        
        Args:
            timeout: How long to wait for input (0 = non-blocking)
            
        Returns:
            The action corresponding to the pressed key, or None
        """
        if not self._is_raw_mode:
            self.enter_raw_mode()
        
        try:
            if select.select([sys.stdin], [], [], timeout)[0]:
                key = sys.stdin.read(1)
                
                # Handle escape sequences (arrow keys, etc.)
                if key == '\x1b':
                    if select.select([sys.stdin], [], [], 0.01)[0]:
                        key += sys.stdin.read(2)
                        return self._handle_escape_sequence(key)
                
                if key in self.bindings:
                    action = self.bindings[key].action
                    self._trigger_callback(action)
                    return action
        except (IOError, OSError):
            pass
        
        return None
    
    def _handle_escape_sequence(self, seq: str) -> Optional[KeyAction]:
        """Handle escape sequences for special keys.
        
        Args:
            seq: The escape sequence
            
        Returns:
            The corresponding action or None
        """
        escape_map = {
            '\x1b[A': KeyAction.SCROLL_UP,    # Up arrow
            '\x1b[B': KeyAction.SCROLL_DOWN,  # Down arrow
            '\x1b[C': KeyAction.NEXT_PANEL,   # Right arrow
            '\x1b[D': KeyAction.PREV_PANEL,   # Left arrow
        }
        
        action = escape_map.get(seq)
        if action:
            self._trigger_callback(action)
        return action
    
    def _trigger_callback(self, action: KeyAction) -> None:
        """Trigger the callback for an action if registered.
        
        Args:
            action: The action to trigger
        """
        if action in self._callbacks:
            self._callbacks[action]()
    
    def get_help_text(self) -> str:
        """Get formatted help text for all key bindings.
        
        Returns:
            Formatted help string
        """
        lines = ["Keyboard Controls:", ""]
        
        # Group by action to avoid duplicates
        action_keys: Dict[KeyAction, list] = {}
        for binding in self.bindings.values():
            if binding.action not in action_keys:
                action_keys[binding.action] = []
            action_keys[binding.action].append(binding.key)
        
        for action, keys in action_keys.items():
            key_str = '/'.join(keys[:2])  # Show at most 2 keys per action
            description = next(
                b.description for b in self.bindings.values() 
                if b.action == action
            )
            lines.append(f"  {key_str:12} {description}")
        
        lines.extend(["", "  Arrow keys also work for navigation"])
        return '\n'.join(lines)
    
    def __enter__(self):
        """Context manager entry."""
        self.enter_raw_mode()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.exit_raw_mode()
        return False
