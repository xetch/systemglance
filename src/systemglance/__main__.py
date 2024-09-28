"""Entry point for running SystemGlance as a module."""

import sys

from systemglance.cli import build_config_from_args
from systemglance.dashboard import Dashboard


def main():
    """Main entry point for SystemGlance."""
    try:
        config = build_config_from_args()
        dashboard = Dashboard(config)
        dashboard.run()
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
