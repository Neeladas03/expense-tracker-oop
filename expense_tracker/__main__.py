"""Lets you run the package directly:  python -m expense_tracker --help"""

import sys

from .cli import main

sys.exit(main())
