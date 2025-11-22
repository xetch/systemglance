# SystemGlance API Reference

This document provides detailed API documentation for developers who want to extend or integrate with SystemGlance.

## Core Modules

### systemglance.metrics

The metrics module provides functions for collecting system metrics.

#### Functions

##### `get_cpu_percent() -> float`
Returns the current CPU usage as a percentage (0-100).

```python
from systemglance.metrics import get_cpu_percent

cpu = get_cpu_percent()
print(f"CPU Usage: {cpu}%")
```

##### `get_memory_info() -> dict`
Returns memory information including total, used, available, and percentage.

```python
from systemglance.metrics import get_memory_info

mem = get_memory_info()
# Returns: {'total': int, 'used': int, 'available': int, 'percent': float}
```

##### `get_disk_info() -> list[dict]`
Returns information about all mounted disk partitions.

```python
from systemglance.metrics import get_disk_info

disks = get_disk_info()
# Returns list of: {'mountpoint': str, 'total': int, 'used': int, 'free': int, 'percent': float}
```

##### `get_network_info() -> dict`
Returns network I/O statistics.

```python
from systemglance.metrics import get_network_info

net = get_network_info()
# Returns: {'bytes_sent': int, 'bytes_recv': int, 'packets_sent': int, 'packets_recv': int}
```

##### `get_process_list(limit: int = 10) -> list[dict]`
Returns top processes sorted by CPU usage.

```python
from systemglance.metrics import get_process_list

procs = get_process_list(limit=5)
# Returns list of: {'pid': int, 'name': str, 'cpu_percent': float, 'memory_percent': float}
```

---

### systemglance.config

Configuration management for SystemGlance.

#### Classes

##### `Config`

Main configuration class that handles loading and saving settings.

```python
from systemglance.config import Config

# Load default config
config = Config()

# Load from file
config = Config.from_file('~/.config/systemglance/config.yaml')

# Access settings
interval = config.refresh_interval
theme = config.theme
```

###### Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `refresh_interval` | float | 1.0 | Update interval in seconds |
| `theme` | str | "default" | Active color theme |
| `show_network` | bool | True | Display network panel |
| `show_processes` | bool | True | Display process panel |
| `show_disk` | bool | True | Display disk panel |
| `disk_warning_threshold` | int | 80 | Warning threshold (%) |
| `disk_critical_threshold` | int | 90 | Critical threshold (%) |

###### Methods

- `save(path: str) -> None` - Save configuration to file
- `reload() -> None` - Reload configuration from disk
- `reset_defaults() -> None` - Reset to default values

---

### systemglance.themes

Theme management for customizing appearance.

#### Classes

##### `Theme`

Represents a color theme.

```python
from systemglance.themes import Theme, ThemeManager

# Get a theme
manager = ThemeManager()
theme = manager.get_theme('dracula')

# Access colors
print(theme.colors['primary'])
print(theme.colors['warning'])
```

##### `ThemeManager`

Manages available themes.

###### Methods

- `list_themes() -> list[str]` - Get available theme names
- `get_theme(name: str) -> Theme` - Get theme by name
- `register_theme(name: str, theme: Theme) -> None` - Register custom theme

---

### systemglance.alerts

Alert system for threshold monitoring.

#### Classes

##### `Alert`

Represents a single alert.

```python
from systemglance.alerts import Alert, AlertLevel

alert = Alert(
    level=AlertLevel.WARNING,
    message="CPU usage high",
    source="cpu",
    value=85.5
)
```

##### `AlertManager`

Manages alert rules and active alerts.

```python
from systemglance.alerts import AlertManager

manager = AlertManager()

# Add custom rule
manager.add_rule(
    name="high_memory",
    condition=lambda m: m['memory']['percent'] > 90,
    level=AlertLevel.CRITICAL,
    message="Memory usage critical!"
)

# Check alerts
active = manager.check_alerts(metrics)
```

---

### systemglance.exporter

Export metrics to various formats.

#### Classes

##### `MetricsExporter`

Exports metrics data.

```python
from systemglance.exporter import MetricsExporter

exporter = MetricsExporter()

# Export to JSON
exporter.export_json(metrics, 'metrics.json')

# Export to CSV
exporter.export_csv(metrics_history, 'metrics.csv')
```

###### Methods

- `export_json(data: dict, path: str) -> None`
- `export_csv(data: list[dict], path: str) -> None`
- `export_snapshot() -> dict` - Get current metrics as dict

---

## Components

### Base Component

All UI components inherit from `BaseComponent`.

```python
from systemglance.components.base import BaseComponent

class CustomComponent(BaseComponent):
    def __init__(self, config):
        super().__init__(config)
        self.title = "Custom"
    
    def render(self, width: int, height: int) -> list[str]:
        # Return list of strings to display
        return ["Line 1", "Line 2"]
    
    def update(self, metrics: dict) -> None:
        # Update component with new metrics
        self.data = metrics.get('custom', {})
```

### Available Components

| Component | Module | Description |
|-----------|--------|-------------|
| `CPUBar` | `components.bars` | CPU usage progress bar |
| `MemoryBar` | `components.bars` | Memory usage progress bar |
| `DiskPanel` | `components.disk` | Disk usage visualization |
| `NetworkPanel` | `components.network` | Network I/O statistics |
| `ProcessPanel` | `components.processes` | Top processes list |
| `SystemInfoPanel` | `components.system_info` | System information |
| `AlertsPanel` | `components.alerts_panel` | Active alerts display |
| `HelpPanel` | `components.help_panel` | Keyboard shortcuts help |

---

## Dashboard

### systemglance.dashboard

Main dashboard controller.

```python
from systemglance.dashboard import Dashboard
from systemglance.config import Config

config = Config()
dashboard = Dashboard(config)

# Run the dashboard
dashboard.run()

# Or use programmatically
dashboard.start()
try:
    while True:
        dashboard.update()
        dashboard.render()
        time.sleep(config.refresh_interval)
finally:
    dashboard.stop()
```

---

## Extending SystemGlance

### Creating Custom Components

```python
from systemglance.components.base import BaseComponent

class GPUComponent(BaseComponent):
    """Custom GPU monitoring component."""
    
    def __init__(self, config):
        super().__init__(config)
        self.title = "GPU"
        self.gpu_data = {}
    
    def update(self, metrics: dict) -> None:
        # Fetch GPU metrics (using pynvml or similar)
        self.gpu_data = self._fetch_gpu_metrics()
    
    def render(self, width: int, height: int) -> list[str]:
        lines = [f"╭─ {self.title} ─╮"]
        lines.append(f"│ Usage: {self.gpu_data.get('usage', 0)}%")
        lines.append(f"│ Temp:  {self.gpu_data.get('temp', 0)}°C")
        lines.append("╰" + "─" * (width - 2) + "╯")
        return lines
    
    def _fetch_gpu_metrics(self) -> dict:
        # Implementation here
        return {'usage': 0, 'temp': 0}
```

### Registering Custom Themes

```python
from systemglance.themes import Theme, ThemeManager

custom_theme = Theme(
    name="cyberpunk",
    colors={
        'primary': '#ff00ff',
        'secondary': '#00ffff',
        'background': '#0a0a0a',
        'text': '#ffffff',
        'success': '#00ff00',
        'warning': '#ffff00',
        'error': '#ff0000',
        'critical': '#ff00ff',
    }
)

manager = ThemeManager()
manager.register_theme('cyberpunk', custom_theme)
```

---

## Error Handling

SystemGlance uses custom exceptions for error handling:

```python
from systemglance.exceptions import (
    SystemGlanceError,      # Base exception
    ConfigError,            # Configuration errors
    MetricsError,           # Metrics collection errors
    RenderError,            # Rendering errors
)

try:
    config = Config.from_file('invalid.yaml')
except ConfigError as e:
    print(f"Configuration error: {e}")
```

---

## Type Hints

SystemGlance uses type hints throughout. Key types:

```python
from typing import TypedDict

class MemoryInfo(TypedDict):
    total: int
    used: int
    available: int
    percent: float

class DiskInfo(TypedDict):
    mountpoint: str
    total: int
    used: int
    free: int
    percent: float

class ProcessInfo(TypedDict):
    pid: int
    name: str
    cpu_percent: float
    memory_percent: float
```

---

## See Also

- [Configuration Guide](CONFIGURATION.md)
- [Usage Guide](USAGE.md)
- [Keyboard Shortcuts](SHORTCUTS.md)
