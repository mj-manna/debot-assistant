"""CLI entry point."""

import argparse

from debot.core.app import Application


def run() -> None:
    parser = argparse.ArgumentParser(prog="debot")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )
    args = parser.parse_args()
    Application(debug=args.debug).run()


if __name__ == "__main__":
    run()
