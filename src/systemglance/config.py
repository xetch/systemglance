"""Configuration management for SystemGlance."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


DEFAULT_CONFIG = {
    "refresh_interval": 2.0,
    "display": {
        "show_cpu": True,
        "show_memory": True,
        "show_disk": True,
        "show_network": False,
    },
    "thresholds": {
        "cpu_warning": 70,
        "cpu_critical": 90,
        "memory_warning": 70,
        "memory_critical": 90,
        "disk_warning": 80,
        "disk_critical": 95,
    },
    "colors": {
        "normal": "green",
        "warning": "yellow",
        "critical": "red",
    },
}


def get_config_path() -> Path:
    """Get the default configuration file path."""
    xdg_config = os.environ.get("XDG_CONFIG_HOME", "")
    if xdg_config:
        config_dir = Path(xdg_config) / "systemglance"
    else:
        config_dir = Path.home() / ".config" / "systemglance"
    return config_dir / "config.yaml"


def load_config(config_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load configuration from file, falling back to defaults.
    
    Args:
        config_path: Optional path to config file. Uses default if not provided.
        
    Returns:
        Dictionary containing configuration values.
    """
    config = DEFAULT_CONFIG.copy()
    
    if config_path is None:
        config_path = get_config_path()
    
    if config_path.exists():
        try:
            with open(config_path, "r") as f:
                user_config = yaml.safe_load(f)
                if user_config:
                    config = _merge_config(config, user_config)
        except (yaml.YAMLError, IOError) as e:
            print(f"Warning: Could not load config file: {e}")
    
    return config


def _merge_config(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively merge override config into base config.
    
    Args:
        base: Base configuration dictionary.
        override: Override values to merge.
        
    Returns:
        Merged configuration dictionary.
    """
    result = base.copy()
    
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _merge_config(result[key], value)
        else:
            result[key] = value
    
    return result


def save_config(config: Dict[str, Any], config_path: Optional[Path] = None) -> None:
    """Save configuration to file.
    
    Args:
        config: Configuration dictionary to save.
        config_path: Optional path to config file. Uses default if not provided.
    """
    if config_path is None:
        config_path = get_config_path()
    
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)


class Config:
    """Configuration container with attribute access."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration.
        
        Args:
            config_path: Optional path to config file.
        """
        self._data = load_config(config_path)
    
    @property
    def refresh_interval(self) -> float:
        """Get refresh interval in seconds."""
        return float(self._data.get("refresh_interval", 2.0))
    
    @property
    def display(self) -> Dict[str, bool]:
        """Get display settings."""
        return self._data.get("display", DEFAULT_CONFIG["display"])
    
    @property
    def thresholds(self) -> Dict[str, int]:
        """Get threshold settings."""
        return self._data.get("thresholds", DEFAULT_CONFIG["thresholds"])
    
    @property
    def colors(self) -> Dict[str, str]:
        """Get color settings."""
        return self._data.get("colors", DEFAULT_CONFIG["colors"])
    
    def get_color_for_value(self, value: float, metric: str) -> str:
        """Get the appropriate color based on value and thresholds.
        
        Args:
            value: The current value (0-100).
            metric: The metric type ('cpu', 'memory', or 'disk').
            
        Returns:
            Color name string.
        """
        warning_key = f"{metric}_warning"
        critical_key = f"{metric}_critical"
        
        warning = self.thresholds.get(warning_key, 70)
        critical = self.thresholds.get(critical_key, 90)
        
        if value >= critical:
            return self.colors.get("critical", "red")
        elif value >= warning:
            return self.colors.get("warning", "yellow")
        else:
            return self.colors.get("normal", "green")
