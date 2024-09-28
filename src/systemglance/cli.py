"""Command-line interface argument parsing for SystemGlance."""

import argparse
import os
from typing import Optional

from systemglance.config import Config, DEFAULT_REFRESH_INTERVAL


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """Parse command-line arguments.
    
    Args:
        args: Optional list of arguments (defaults to sys.argv)
        
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog="systemglance",
        description="A terminal-based dashboard for real-time system metrics",
        epilog="Environment variables: SYSTEMGLANCE_REFRESH, SYSTEMGLANCE_NO_COLOR"
    )
    
    parser.add_argument(
        "-r", "--refresh",
        type=float,
        default=None,
        metavar="SECONDS",
        help=f"Refresh interval in seconds (default: {DEFAULT_REFRESH_INTERVAL})"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="Disable colored output"
    )
    
    parser.add_argument(
        "--disk-warning",
        type=int,
        default=None,
        metavar="PERCENT",
        help="Disk usage warning threshold (default: 80)"
    )
    
    parser.add_argument(
        "--disk-critical",
        type=int,
        default=None,
        metavar="PERCENT",
        help="Disk usage critical threshold (default: 90)"
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )
    
    parser.add_argument(
        "--compact",
        action="store_true",
        default=False,
        help="Use compact display mode"
    )
    
    return parser.parse_args(args)


def get_env_config() -> dict:
    """Get configuration from environment variables.
    
    Returns:
        Dictionary of configuration values from environment
    """
    config = {}
    
    refresh_env = os.environ.get("SYSTEMGLANCE_REFRESH")
    if refresh_env:
        try:
            config["refresh_interval"] = float(refresh_env)
        except ValueError:
            pass
    
    no_color_env = os.environ.get("SYSTEMGLANCE_NO_COLOR")
    if no_color_env and no_color_env.lower() in ("1", "true", "yes"):
        config["no_color"] = True
    
    # Also respect NO_COLOR standard
    if os.environ.get("NO_COLOR") is not None:
        config["no_color"] = True
    
    disk_warning_env = os.environ.get("SYSTEMGLANCE_DISK_WARNING")
    if disk_warning_env:
        try:
            config["disk_warning_threshold"] = int(disk_warning_env)
        except ValueError:
            pass
    
    disk_critical_env = os.environ.get("SYSTEMGLANCE_DISK_CRITICAL")
    if disk_critical_env:
        try:
            config["disk_critical_threshold"] = int(disk_critical_env)
        except ValueError:
            pass
    
    return config


def build_config_from_args(args: Optional[list] = None) -> Config:
    """Build a Config object from CLI args and environment variables.
    
    Priority: CLI args > Environment variables > Defaults
    
    Args:
        args: Optional list of arguments
        
    Returns:
        Configured Config object
    """
    parsed = parse_args(args)
    env_config = get_env_config()
    
    # Start with defaults
    config = Config()
    
    # Apply environment variables
    if "refresh_interval" in env_config:
        config.refresh_interval = env_config["refresh_interval"]
    if env_config.get("no_color"):
        config.color_enabled = False
    if "disk_warning_threshold" in env_config:
        config.disk_warning_threshold = env_config["disk_warning_threshold"]
    if "disk_critical_threshold" in env_config:
        config.disk_critical_threshold = env_config["disk_critical_threshold"]
    
    # Apply CLI arguments (highest priority)
    if parsed.refresh is not None:
        config.refresh_interval = parsed.refresh
    if parsed.no_color:
        config.color_enabled = False
    if parsed.disk_warning is not None:
        config.disk_warning_threshold = parsed.disk_warning
    if parsed.disk_critical is not None:
        config.disk_critical_threshold = parsed.disk_critical
    if parsed.compact:
        config.compact_mode = True
    
    return config
