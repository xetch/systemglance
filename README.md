# SystemGlance

A terminal-based dashboard that displays real-time system metrics at a glance.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Real-time CPU and memory usage bars** - Visual progress bars with color coding
- **Disk space visualization** - Color-coded warnings for low disk space
- **Auto-refreshing display** - Configurable refresh intervals
- **Network monitoring** - Real-time upload/download statistics
- **Process list** - Top processes by CPU or memory usage
- **Alert system** - Configurable threshold alerts
- **Export functionality** - Export metrics to JSON or CSV
- **Multiple themes** - Dark, light, and minimal themes
- **Keyboard navigation** - Full keyboard control

## Installation

```bash
pip install systemglance
```

Or install from source:

```bash
git clone https://github.com/username/systemglance.git
cd systemglance
pip install -e .
```

## Quick Start

```bash
# Basic usage
systemglance

# With custom refresh interval
systemglance --interval 2

# Enable all panels
systemglance --all

# Use a specific theme
systemglance --theme dark
```

## Screenshots

```
┌─ SystemGlance ──────────────────────────────────────────────┐
│                                                             │
│  CPU  [████████████░░░░░░░░░░░░░░░░░░]  42%                │
│  MEM  [██████████████████░░░░░░░░░░░░]  62%  (4.2/8.0 GB)  │
│                                                             │
│  Disk Usage:                                                │
│  /     [████████████████████░░░░░░░░░░]  68%  (136/200 GB) │
│  /home [██████████░░░░░░░░░░░░░░░░░░░░]  35%  (70/200 GB)  │
│                                                             │
│  Network: eth0                                              │
│  ↓ 1.2 MB/s  ↑ 256 KB/s                                    │
│                                                             │
│  Press 'h' for help, 'q' to quit                           │
└─────────────────────────────────────────────────────────────┘
```

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` | Quit |
| `h` | Toggle help |
| `p` | Pause/resume |
| `r` | Force refresh |
| `t` | Change theme |
| `+`/`-` | Adjust interval |

See [docs/SHORTCUTS.md](docs/SHORTCUTS.md) for the complete list.

## Configuration

SystemGlance can be configured via:

1. Command-line arguments
2. Configuration file (`~/.config/systemglance/config.toml`)
3. Environment variables

See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for details.

## Documentation

- [Usage Guide](docs/USAGE.md) - Comprehensive usage documentation
- [Configuration](docs/CONFIGURATION.md) - Configuration options
- [Keyboard Shortcuts](docs/SHORTCUTS.md) - Complete shortcuts reference
- [Changelog](CHANGELOG.md) - Version history

## Requirements

- Python 3.8+
- psutil
- curses (included with Python on Unix systems)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [psutil](https://github.com/giampaolo/psutil) for system metrics
- Inspired by htop and gtop
