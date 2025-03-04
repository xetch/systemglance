"""Configuration management for SystemGlance."""

import json
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


@dataclass
class DisplayConfig:
    """Display-related configuration."""
    refresh_interval: float = 1.0
    show_cpu: bool = True
    show_memory: bool = True
    show_disk: bool = True
    show_network: bool = True
    show_processes: bool = True
    compact_mode: bool = False
    theme: str = "default"


@dataclass
class ThresholdConfig:
    """Threshold values for warnings."""
    cpu_warning: float = 75.0
    cpu_critical: float = 90.0
    memory_warning: float = 75.0
    memory_critical: float = 90.0
    disk_warning: float = 80.0
    disk_critical: float = 95.0


@dataclass
class Config:
    """Main configuration container."""
    display: DisplayConfig = field(default_factory=DisplayConfig)
    thresholds: ThresholdConfig = field(default_factory=ThresholdConfig)
    
    @classmethod
    def load(cls, path: Optional[Path] = None) -> 'Config':
        """Load configuration from file."""
        if path is None:
            path = cls._get_default_config_path()
        
        if path.exists():
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
                return cls._from_dict(data)
            except (json.JSONDecodeError, KeyError):
                pass
        
        return cls()
    
    def save(self, path: Optional[Path] = None) -> None:
        """Save configuration to file."""
        if path is None:
            path = self._get_default_config_path()
        
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w') as f:
            json.dump(self._to_dict(), f, indent=2)
    
    @staticmethod
    def _get_default_config_path() -> Path:
        """Get default configuration file path."""
        config_dir = os.environ.get('XDG_CONFIG_HOME', '')
        if not config_dir:
            config_dir = Path.home() / '.config'
        else:
            config_dir = Path(config_dir)
        
        return config_dir / 'systemglance' / 'config.json'
    
    @classmethod
    def _from_dict(cls, data: dict) -> 'Config':
        """Create config from dictionary."""
        display_data = data.get('display', {})
        threshold_data = data.get('thresholds', {})
        
        return cls(
            display=DisplayConfig(**display_data),
            thresholds=ThresholdConfig(**threshold_data),
        )
    
    def _to_dict(self) -> dict:
        """Convert config to dictionary."""
        return {
            'display': asdict(self.display),
            'thresholds': asdict(self.thresholds),
        }


# Global configuration instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get global configuration instance."""
    global _config
    if _config is None:
        _config = Config.load()
    return _config


def set_config(config: Config) -> None:
    """Set global configuration instance."""
    global _config
    _config = config


def reload_config() -> Config:
    """Reload configuration from file."""
    global _config
    _config = Config.load()
    return _config
