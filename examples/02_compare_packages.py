#!/usr/bin/env python3
"""Example: Compare multiple HTTP libraries."""

import sys
sys.path.insert(0, ".")

from pipreview.cli import cmd_compare

# Compare three popular HTTP libraries
cmd_compare(["requests", "httpx", "aiohttp"])
