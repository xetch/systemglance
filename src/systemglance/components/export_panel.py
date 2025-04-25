"""Export panel component for SystemGlance."""

from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

from .base import Component
from ..exporter import DataExporter, MetricsHistory


class ExportPanel(Component):
    """Panel for exporting metrics data."""
    
    def __init__(self, history: MetricsHistory):
        super().__init__()
        self.history = history
        self.exporter = DataExporter(history)
        self.last_export: Optional[str] = None
        self.export_status: Optional[Tuple[bool, str]] = None
    
    def export_to_json(self, directory: Optional[Path] = None) -> bool:
        """Export current history to JSON."""
        if directory is None:
            directory = Path.home() / "systemglance_exports"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = directory / f"metrics_{timestamp}.json"
        
        success = self.exporter.export_json(filepath)
        
        if success:
            self.last_export = str(filepath)
            self.export_status = (True, f"Exported to {filepath.name}")
        else:
            self.export_status = (False, "Export failed")
        
        return success
    
    def export_to_csv(self, directory: Optional[Path] = None) -> bool:
        """Export current history to CSV."""
        if directory is None:
            directory = Path.home() / "systemglance_exports"
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = directory / f"metrics_{timestamp}.csv"
        
        success = self.exporter.export_csv(filepath)
        
        if success:
            self.last_export = str(filepath)
            self.export_status = (True, f"Exported to {filepath.name}")
        else:
            self.export_status = (False, "Export failed")
        
        return success
    
    def render(self, width: int = 40) -> str:
        """Render the export panel."""
        lines = []
        lines.append(self._create_border("Export", width))
        
        # History info
        summary = self.exporter.get_summary()
        lines.append(f"  Snapshots collected: {summary['snapshot_count']}")
        lines.append(f"  Duration: {summary['duration']}")
        lines.append("")
        
        # Averages
        if summary['snapshot_count'] > 0:
            lines.append(f"  Avg CPU: {summary['avg_cpu']:.1f}%")
            lines.append(f"  Avg Memory: {summary['avg_memory']:.1f}%")
            lines.append(f"  Max CPU: {summary['max_cpu']:.1f}%")
            lines.append(f"  Max Memory: {summary['max_memory']:.1f}%")
            lines.append("")
        
        # Export status
        if self.export_status:
            success, message = self.export_status
            status_color = "\033[32m" if success else "\033[31m"
            lines.append(f"  {status_color}{message}\033[0m")
        
        # Controls hint
        lines.append("")
        lines.append("  [E] Export JSON  [C] Export CSV")
        
        lines.append("─" * width)
        
        return "\n".join(lines)
    
    def _create_border(self, title: str, width: int) -> str:
        """Create a bordered title."""
        title_str = f"─ {title} "
        remaining = width - len(title_str)
        return title_str + "─" * remaining

    def clear_status(self) -> None:
        """Clear the export status message."""
        self.export_status = None
