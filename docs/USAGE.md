# SystemGlance Usage Guide

This guide covers the basic and advanced usage of SystemGlance.

## Quick Start

The simplest way to run SystemGlance:

```bash
systemglance
```

This starts the dashboard with default settings (1-second refresh interval).

## Command Line Options

### Basic Options

```bash
# Set refresh interval (in seconds)
systemglance --interval 2

# Use a specific theme
systemglance --theme dark
systemglance --theme light
systemglance --theme minimal

# Use a custom configuration file
systemglance --config /path/to/config.toml
```

### Display Options

```bash
# Enable all panels
systemglance --all

# Show specific panels
systemglance --network      # Include network panel
systemglance --processes    # Include process list
systemglance --alerts       # Enable alert monitoring
```

### Export Options

```bash
# Export current metrics to JSON
systemglance --export json --output metrics.json

# Export to CSV format
systemglance --export csv --output metrics.csv

# Continuous export while running
systemglance --export json --output metrics.json --continuous
```

## Keyboard Shortcuts

SystemGlance supports various keyboard shortcuts for interactive control:

| Key | Action |
|-----|--------|
| `q` / `Q` | Quit the application |
| `h` / `?` | Toggle help panel |
| `p` | Pause/resume auto-refresh |
| `r` | Force refresh metrics |
| `+` / `=` | Increase refresh interval |
| `-` / `_` | Decrease refresh interval |
| `t` | Cycle through themes |
| `e` | Open export panel |
| `a` | Toggle alerts panel |
| `n` | Toggle network panel |
| `d` | Toggle disk details |
| `↑` / `↓` | Scroll through panels |
| `1-9` | Quick switch to panel |

## Understanding the Display

### CPU Usage Bar

The CPU bar shows current processor utilization:

```
CPU  [████████████░░░░░░░░░░░░░░░░░░]  42%
```

- Green (0-50%): Normal usage
- Yellow (50-80%): Moderate load
- Red (80-100%): High load

### Memory Usage Bar

```
MEM  [██████████████████░░░░░░░░░░░░]  62%  (4.2GB / 8.0GB)
```

Shows both percentage and absolute values.

### Disk Space

```
/     [████████████████████░░░░░░░░░░]  68%  (136GB / 200GB)
/home [██████████░░░░░░░░░░░░░░░░░░░░]  35%  (70GB / 200GB)
```

Color coding:
- Green: < 70% used
- Yellow: 70-85% used
- Red: > 85% used (warning level)

### Network Panel

Displays real-time network statistics:

```
Network:
  Interface: eth0
  ↓ Download: 1.2 MB/s
  ↑ Upload:   256 KB/s
  Total: ↓ 4.5 GB  ↑ 1.2 GB
```

### Process List

Shows top processes by CPU or memory usage:

```
Top Processes (by CPU):
  PID    CPU%   MEM%   NAME
  1234   45.2   12.3   chrome
  5678   23.1    8.4   code
  9012   15.7    4.2   python
```

## Alert Configuration

Alerts can be configured to notify when thresholds are exceeded:

```toml
[alerts]
enabled = true
cpu_threshold = 80
memory_threshold = 85
disk_threshold = 90
network_threshold = 100  # MB/s
```

When thresholds are exceeded, the dashboard will:
1. Highlight the affected metric in red
2. Display an alert message
3. Optionally log to a file

## Export Formats

### JSON Export

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "cpu": {
    "percent": 42.5,
    "cores": 8
  },
  "memory": {
    "percent": 62.3,
    "used": 4294967296,
    "total": 8589934592
  },
  "disks": [...],
  "network": {...}
}
```

### CSV Export

```csv
timestamp,cpu_percent,memory_percent,memory_used,memory_total
2024-01-15T10:30:00Z,42.5,62.3,4294967296,8589934592
```

## Tips and Tricks

### Running in Background

Use `tmux` or `screen` to keep SystemGlance running:

```bash
tmux new-session -d -s sysglance 'systemglance --all'
```

### Minimal Resource Mode

For low-resource systems, use longer refresh intervals:

```bash
systemglance --interval 5 --theme minimal
```

### Monitoring Remote Systems

Combine with SSH for remote monitoring:

```bash
ssh user@server 'systemglance --interval 2'
```

### Integration with Other Tools

Export metrics for use with other monitoring tools:

```bash
# Continuous JSON export for Prometheus/Grafana
systemglance --export json --output /var/log/metrics.json --continuous
```

## Troubleshooting

### Display Issues

If the display appears corrupted:
1. Ensure your terminal supports Unicode
2. Try a different theme: `--theme minimal`
3. Resize the terminal to at least 80x24

### Permission Errors

Some metrics require elevated permissions:

```bash
# For full disk and process access
sudo systemglance
```

### High CPU Usage

If SystemGlance itself uses too much CPU:
1. Increase the refresh interval: `--interval 5`
2. Disable unnecessary panels
3. Use minimal theme

## See Also

- [Configuration Guide](CONFIGURATION.md)
- [README](../README.md)
- [Changelog](../CHANGELOG.md)
