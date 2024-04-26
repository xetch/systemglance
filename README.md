# systemglance

A terminal-based dashboard that displays real-time system metrics at a glance. Monitor CPU, memory, disk, and network usage without leaving your terminal.

## Features

- Real-time CPU and memory usage bars
- Disk space visualization with color-coded warnings
- Auto-refreshing display with configurable intervals

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/systemglance.git
cd systemglance

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

## Usage

```bash
# Run with default settings (1 second refresh)
python -m systemglance

# Custom refresh interval (in seconds)
python -m systemglance --interval 2

# Show help
python -m systemglance --help
```

## Example Output

```
╔══════════════════ System Glance ══════════════════╗
║ CPU Usage:  [████████░░░░░░░░░░░░]  42%           ║
║ Memory:     [██████████████░░░░░░]  71%           ║
║ Disk (/):   [████████████████░░░░]  82%  ⚠️       ║
║ Network:    ↓ 1.2 MB/s  ↑ 0.3 MB/s                ║
╚═══════════════════════════════════════════════════╝
```

## Requirements

- Python 3.8+
- psutil
- rich

## License

MIT License
