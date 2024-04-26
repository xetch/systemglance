"""Entry point for running systemglance as a module."""

import argparse
import sys

from .dashboard import SystemDashboard


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="systemglance",
        description="A terminal-based dashboard for real-time system metrics",
    )
    parser.add_argument(
        "-i", "--interval",
        type=float,
        default=1.0,
        help="Refresh interval in seconds (default: 1.0)",
    )
    parser.add_argument(
        "--no-network",
        action="store_true",
        help="Disable network monitoring",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )
    return parser.parse_args()


def main() -> int:
    """Main entry point for the application."""
    args = parse_args()
    
    dashboard = SystemDashboard(
        refresh_interval=args.interval,
        show_network=not args.no_network,
    )
    
    try:
        dashboard.run()
    except KeyboardInterrupt:
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
