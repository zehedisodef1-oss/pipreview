#!/usr/bin/env python3
"""Example: Basic package inspection with pipreview."""

import sys
sys.path.insert(0, ".")

from pipreview.cli import cmd_check

# Check a popular package
cmd_check("requests")
