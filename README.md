# SystemGlance 🖥️

A terminal-based dashboard that displays real-time system metrics at a glance.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Real-time CPU and Memory Monitoring** - Visual progress bars with color-coded thresholds
- **Disk Space Visualization** - Color-coded warnings for low disk space
- **Network Statistics** - Monitor bandwidth usage and connections
- **Process Management** - View top processes by CPU/memory usage
- **Customizable Themes** - Multiple built-in themes (default, dark, light, solarized, nord, monokai)
- **Alert System** - Configurable alerts for resource thresholds
- **Data Export** - Export metrics to JSON or CSV format
- **Auto-refresh** - Configurable refresh intervals

## Installation

### From PyPI (recommended)

```bash
pip install systemglance
```

### From source

```bash
git clone https://github.com/yourusername/systemglance.git
cd systemglance
pip install -e .
```

## Quick Start

```bash
# Run with default settings
systemglance

# Or using Python module
python -m systemglance
```

## Usage

### Command Line Options

```bash
systemglance [OPTIONS]
```

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--interval` | `-i` | Refresh interval in seconds | 1.0 |
| `--theme` | `-t` | Color theme | default |
| `--no-color` | | Disable colored output | False |
| `--compact` | `-c` | Use compact display mode | False |
| `--config` | | Path to config file | None |
| `--version` | `-v` | Show version | |
| `--help` | `-h` | Show help message | |

### Examples

```bash
# Custom refresh interval (2 seconds)
systemglance --interval 2

# Use dark theme
systemglance --theme dark

# Compact mode with nord theme
systemglance --compact --theme nord

# Use custom config file
systemglance --config ~/.config/systemglance/config.json
```

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` / `Esc` | Quit application |
| `h` / `?` | Toggle help panel |
| `r` | Force refresh |
| `t` | Cycle through themes |
| `c` | Toggle compact mode |
| `p` | Toggle process panel |
| `n` | Toggle network panel |
| `a` | Toggle alerts panel |
| `e` | Open export panel |
| `+` / `=` | Increase refresh interval |
| `-` | Decrease refresh interval |
| `1-5` | Set alert threshold level |

## Configuration

SystemGlance can be configured via a JSON configuration file:

```json
{
    "refresh_interval": 1.0,
    "theme": "default",
    "compact_mode": false,
    "show_network": true,
    "show_processes": true,
    "process_count": 5,
    "alerts": {
        "cpu_warning": 70,
        "cpu_critical": 90,
        "memory_warning": 75,
        "memory_critical": 90,
        "disk_warning": 80,
        "disk_critical": 95
    }
}
```

### Config File Locations

SystemGlance looks for configuration in the following order:

1. Path specified with `--config` option
2. `./systemglance.json`
3. `~/.config/systemglance/config.json`
4. `~/.systemglance.json`

## Themes

### Available Themes

- **default** - Balanced colors for most terminals
- **dark** - Optimized for dark backgrounds
- **light** - Optimized for light backgrounds
- **solarized** - Solarized color palette
- **nord** - Nord color palette
- **monokai** - Monokai-inspired colors

### Creating Custom Themes

You can define custom themes in your config file:

```json
{
    "custom_themes": {
        "mytheme": {
            "primary": "#ff6600",
            "secondary": "#0066ff",
            "success": "#00ff00",
            "warning": "#ffff00",
            "danger": "#ff0000",
            "info": "#00ffff",
            "muted": "#888888"
        }
    }
}
```

## Alerts

SystemGlance includes a configurable alert system that notifies you when system resources exceed defined thresholds.

### Alert Levels

- **Warning** - Resource usage is elevated (yellow indicator)
- **Critical** - Resource usage is high (red indicator)

### Alert Types

- CPU usage alerts
- Memory usage alerts
- Disk space alerts
- Network bandwidth alerts (optional)

## Data Export

Export system metrics for analysis or logging:

```bash
# Interactive export (press 'e' in dashboard)
# Or use the export module directly:
python -c "from systemglance.exporter import MetricsExporter; MetricsExporter().export_json('metrics.json')"
```

### Export Formats

- **JSON** - Full metrics with timestamps
- **CSV** - Tabular format for spreadsheets

## API Usage

You can also use SystemGlance as a library:

```python
from systemglance.metrics import MetricsCollector
from systemglance.config import Config

# Create metrics collector
config = Config()
collector = MetricsCollector(config)

# Get current metrics
metrics = collector.collect()

print(f"CPU Usage: {metrics['cpu']['percent']}%")
print(f"Memory Usage: {metrics['memory']['percent']}%")
print(f"Disk Usage: {metrics['disk']['percent']}%")
```

## Requirements

- Python 3.8+
- psutil >= 5.9.0

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [psutil](https://github.com/giampaolo/psutil) - Cross-platform process and system utilities
- Inspired by htop, glances, and other system monitoring tools

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for a list of changes.
