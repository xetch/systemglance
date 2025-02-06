"""Main dashboard controller for systemglance."""

import os
import sys
import time
from typing import Optional

from .config import Config
from .metrics import MetricsCollector
from .components import (
    CPUBar,
    MemoryBar,
    MetricsPanel,
    DiskPanel,
    NetworkPanel,
    ProcessPanel,
    HelpPanel,
    SystemInfoPanel,
)
from .input_handler import InputHandler


class Dashboard:
    """Main dashboard class that orchestrates the display."""
    
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.collector = MetricsCollector()
        self.running = False
        self.show_help = False
        self.input_handler = InputHandler()
        
        # Initialize components
        self.cpu_bar = CPUBar(width=50)
        self.memory_bar = MemoryBar(width=50)
        self.metrics_panel = MetricsPanel(width=60)
        self.disk_panel = DiskPanel(width=60)
        self.network_panel = NetworkPanel(width=60)
        self.process_panel = ProcessPanel(width=60, max_processes=10)
        self.help_panel = HelpPanel(width=60)
        self.system_info_panel = SystemInfoPanel(width=60)
    
    def clear_screen(self) -> None:
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def hide_cursor(self) -> None:
        """Hide the terminal cursor."""
        sys.stdout.write('\033[?25l')
        sys.stdout.flush()
    
    def show_cursor(self) -> None:
        """Show the terminal cursor."""
        sys.stdout.write('\033[?25h')
        sys.stdout.flush()
    
    def move_cursor_home(self) -> None:
        """Move cursor to top-left corner."""
        sys.stdout.write('\033[H')
        sys.stdout.flush()
    
    def render(self) -> str:
        """Render the complete dashboard."""
        if self.show_help:
            return self.help_panel.render()
        
        lines = []
        
        # Header
        header = "\033[1m\033[36m╔══════════════════════════════════════════════════════════╗\033[0m"
        title = "\033[1m\033[36m║          SYSTEMGLANCE - Real-time System Monitor         ║\033[0m"
        header_bottom = "\033[1m\033[36m╚══════════════════════════════════════════════════════════╝\033[0m"
        
        lines.append(header)
        lines.append(title)
        lines.append(header_bottom)
        lines.append("")
        
        # System info panel (uptime, load average)
        lines.append(self.system_info_panel.render())
        lines.append("")
        
        # CPU and Memory
        metrics = self.collector.collect_all()
        
        self.cpu_bar.value = metrics.get('cpu_percent', 0)
        self.memory_bar.value = metrics.get('memory_percent', 0)
        self.memory_bar.used = metrics.get('memory_used', 0)
        self.memory_bar.total = metrics.get('memory_total', 0)
        
        lines.append(self.cpu_bar.render())
        lines.append(self.memory_bar.render())
        lines.append("")
        
        # Disk usage
        lines.append(self.disk_panel.render())
        lines.append("")
        
        # Network stats
        lines.append(self.network_panel.render())
        lines.append("")
        
        # Top processes
        lines.append(self.process_panel.render())
        lines.append("")
        
        # Footer
        refresh_info = f"Refresh: {self.config.refresh_interval}s"
        footer = f"\033[90m[q] Quit  [h] Help  [r] Refresh  [+/-] Adjust interval  |  {refresh_info}\033[0m"
        lines.append(footer)
        
        return "\n".join(lines)
    
    def handle_input(self) -> bool:
        """Handle keyboard input. Returns False if should quit."""
        key = self.input_handler.get_key(timeout=0.1)
        
        if key is None:
            return True
        
        if key in ('q', 'Q'):
            return False
        elif key in ('h', 'H'):
            self.show_help = not self.show_help
        elif key in ('r', 'R'):
            pass  # Force refresh happens anyway
        elif key == '+':
            self.config.refresh_interval = min(30, self.config.refresh_interval + 1)
        elif key == '-':
            self.config.refresh_interval = max(1, self.config.refresh_interval - 1)
        
        return True
    
    def run(self) -> None:
        """Main loop for the dashboard."""
        self.running = True
        self.hide_cursor()
        self.clear_screen()
        
        try:
            last_refresh = 0
            
            while self.running:
                current_time = time.time()
                
                # Check for input
                if not self.handle_input():
                    break
                
                # Refresh display at configured interval
                if current_time - last_refresh >= self.config.refresh_interval:
                    self.move_cursor_home()
                    output = self.render()
                    sys.stdout.write(output)
                    sys.stdout.flush()
                    last_refresh = current_time
                
                # Small sleep to prevent CPU spinning
                time.sleep(0.05)
                
        except KeyboardInterrupt:
            pass
        finally:
            self.show_cursor()
            self.clear_screen()
            print("Thanks for using systemglance!")
    
    def stop(self) -> None:
        """Stop the dashboard."""
        self.running = False
