"""Check that all imports work as expected in the built package."""

from pprint import pprint

import calcipy

pprint(vars(calcipy))  # ruff:ignore[p-print]
