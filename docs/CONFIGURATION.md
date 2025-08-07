# Configuration Guide

This document provides detailed information about configuring SystemGlance.

## Configuration File

SystemGlance uses JSON configuration files. The application looks for configuration in the following locations (in order):

1. Path specified with `--config` command line option
2. `./systemglance.json` (current directory)
3. `~/.config/systemglance/config.json` (XDG standard)
4. `~/.systemglance.json` (home directory)

## Configuration Options

### General Settings

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `refresh_interval` | float | 1.0 | Update interval in seconds (0.1 - 60.0) |
| `theme` | string | "default" | Color theme name |
| `compact_mode` | boolean | false | Use compact display layout |
| `color_enabled` | boolean | true | Enable colored output |

### Display Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `show_network` | boolean | true | Show network statistics panel |
| `show_processes` | boolean | true | Show process list panel |
| `show_disk` | boolean | true | Show disk usage panel |
| `show_system_info` | boolean | true | Show system information panel |
| `process_count` | integer | 5 | Number of processes to display |

### Alert Thresholds

Configure when alerts are triggered:

```json
{
    "alerts": {
        "cpu_warning": 70,
        "cpu_critical": 90,
        "memory_warning": 75,
        "memory_critical": 90,
        "disk_warning": 80,
        "disk_critical": 95,
        "enabled": true,
        "sound": false
    }
}
```

### Theme Customization

Define custom color themes:

```json
{
    "custom_themes": {
        "corporate": {
            "primary": "#0066cc",
            "secondary": "#666666",
            "success": "#00aa00",
            "warning": "#ffaa00",
            "danger": "#cc0000",
            "info": "#0099cc",
            "muted": "#999999",
            "background": "#ffffff",
            "foreground": "#333333"
        }
    }
}
```

## Complete Example

```json
{
    "refresh_interval": 2.0,
    "theme": "nord",
    "compact_mode": false,
    "color_enabled": true,
    "show_network": true,
    "show_processes": true,
    "show_disk": true,
    "show_system_info": true,
    "process_count": 10,
    "alerts": {
        "cpu_warning": 60,
        "cpu_critical": 85,
        "memory_warning": 70,
        "memory_critical": 85,
        "disk_warning": 75,
        "disk_critical": 90,
        "enabled": true
    },
    "export": {
        "default_format": "json",
        "default_path": "~/systemglance_export",
        "include_timestamp": true
    }
}
```

## Environment Variables

SystemGlance also respects the following environment variables:

| Variable | Description |
|----------|-------------|
| `SYSTEMGLANCE_CONFIG` | Path to configuration file |
| `SYSTEMGLANCE_THEME` | Override theme setting |
| `NO_COLOR` | Disable colored output (standard) |
| `TERM` | Terminal type (affects color support) |

## Validating Configuration

To validate your configuration file:

```bash
python -c "from systemglance.config import Config; c = Config('path/to/config.json'); print('Valid!' if c.validate() else 'Invalid')"
```

## Troubleshooting

### Colors not displaying correctly

1. Ensure your terminal supports 256 colors or true color
2. Check that `TERM` is set correctly (e.g., `xterm-256color`)
3. Try a different theme or disable colors with `--no-color`

### High CPU usage

1. Increase the refresh interval
2. Disable panels you don't need
3. Use compact mode

### Configuration not loading

1. Check file permissions
2. Validate JSON syntax
3. Check the config file path
