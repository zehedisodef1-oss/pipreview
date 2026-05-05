#!/usr/bin/env python3
"""Example: Health check and dependency analysis."""

import sys
sys.path.insert(0, ".")

from pipreview.cli import cmd_health, cmd_deps

# Get health report
cmd_health("flask")

print("\n" + "="*60 + "\n")

# Show dependency tree
cmd_deps("flask")
