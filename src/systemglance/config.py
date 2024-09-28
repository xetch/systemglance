"""Configuration management for SystemGlance."""

from dataclasses import dataclass, field
from typing import Optional

DEFAULT_REFRESH_INTERVAL = 1.0
DEFAULT_DISK_WARNING = 80
DEFAULT_DISK_CRITICAL = 90
DEFAULT_BAR_WIDTH = 40


@dataclass
class Config:
    """Configuration settings for the SystemGlance dashboard."""
    
    refresh_interval: float = DEFAULT_REFRESH_INTERVAL
    color_enabled: bool = True
    disk_warning_threshold: int = DEFAULT_DISK_WARNING
    disk_critical_threshold: int = DEFAULT_DISK_CRITICAL
    bar_width: int = DEFAULT_BAR_WIDTH
    show_header: bool = True
    compact_mode: bool = False
    
    def __post_init__(self):
        """Validate configuration values."""
        self._validate()
    
    def _validate(self):
        """Validate all configuration values."""
        if self.refresh_interval < 0.1:
            raise ValueError("Refresh interval must be at least 0.1 seconds")
        
        if self.refresh_interval > 3600:
            raise ValueError("Refresh interval cannot exceed 3600 seconds")
        
        if not 0 <= self.disk_warning_threshold <= 100:
            raise ValueError("Disk warning threshold must be between 0 and 100")
        
        if not 0 <= self.disk_critical_threshold <= 100:
            raise ValueError("Disk critical threshold must be between 0 and 100")
        
        if self.disk_warning_threshold >= self.disk_critical_threshold:
            raise ValueError("Disk warning threshold must be less than critical threshold")
        
        if self.bar_width < 10:
            raise ValueError("Bar width must be at least 10 characters")
    
    def update(self, **kwargs) -> 'Config':
        """Create a new Config with updated values.
        
        Args:
            **kwargs: Configuration values to update
            
        Returns:
            New Config instance with updated values
        """
        current = {
            'refresh_interval': self.refresh_interval,
            'color_enabled': self.color_enabled,
            'disk_warning_threshold': self.disk_warning_threshold,
            'disk_critical_threshold': self.disk_critical_threshold,
            'bar_width': self.bar_width,
            'show_header': self.show_header,
            'compact_mode': self.compact_mode,
        }
        current.update(kwargs)
        return Config(**current)
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary.
        
        Returns:
            Dictionary representation of config
        """
        return {
            'refresh_interval': self.refresh_interval,
            'color_enabled': self.color_enabled,
            'disk_warning_threshold': self.disk_warning_threshold,
            'disk_critical_threshold': self.disk_critical_threshold,
            'bar_width': self.bar_width,
            'show_header': self.show_header,
            'compact_mode': self.compact_mode,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Config':
        """Create Config from dictionary.
        
        Args:
            data: Dictionary with configuration values
            
        Returns:
            New Config instance
        """
        valid_keys = {
            'refresh_interval', 'color_enabled', 'disk_warning_threshold',
            'disk_critical_threshold', 'bar_width', 'show_header', 'compact_mode'
        }
        filtered = {k: v for k, v in data.items() if k in valid_keys}
        return cls(**filtered)
