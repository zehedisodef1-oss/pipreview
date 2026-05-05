"""CLI entry point for pipreview."""

import argparse
import sys

from .cli import cmd_check, cmd_compare, cmd_deps, cmd_alternatives, cmd_health, cmd_versions
from . import __version__


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pipreview",
        description="🔍 Inspect, compare and evaluate PyPI packages before you install them.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # check
    p_check = subparsers.add_parser("check", help="Check a package's info")
    p_check.add_argument("package", help="Package name")

    # compare
    p_compare = subparsers.add_parser("compare", help="Compare multiple packages")
    p_compare.add_argument("packages", nargs="+", help="Package names to compare")

    # deps
    p_deps = subparsers.add_parser("deps", help="Show dependency tree")
    p_deps.add_argument("package", help="Package name")

    # alternatives
    p_alts = subparsers.add_parser("alternatives", help="Find alternative packages")
    p_alts.add_argument("package", help="Package name")

    # health
    p_health = subparsers.add_parser("health", help="Show health score")
    p_health.add_argument("package", help="Package name")

    # versions
    p_versions = subparsers.add_parser("versions", help="List all versions")
    p_versions.add_argument("package", help="Package name")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        "check": lambda: cmd_check(args.package),
        "compare": lambda: cmd_compare(args.packages),
        "deps": lambda: cmd_deps(args.package),
        "alternatives": lambda: cmd_alternatives(args.package),
        "health": lambda: cmd_health(args.package),
        "versions": lambda: cmd_versions(args.package),
    }

    try:
        commands[args.command]()
    except ValueError as e:
        from rich.console import Console
        Console().print(f"[bold red]Error:[/bold red] {e}")
        sys.exit(1)
    except ConnectionError as e:
        from rich.console import Console
        Console().print(f"[bold red]Network Error:[/bold red] {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
