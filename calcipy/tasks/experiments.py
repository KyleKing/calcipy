"""Experimental features CLI."""

from pathlib import Path

from invoke.context import Context

from calcipy.cli import task
from calcipy.experiments import check_duplicate_test_names

from .pack import bump_tag, sync_pyproject_versions

__all__ = ('bump_tag', 'check_duplicate_tests', 'sync_pyproject_versions')


@task(
    help={
        'test_path': 'Path to test directory (default: ./tests)',
    },
)
def check_duplicate_tests(ctx: Context, *, test_path: str = 'tests') -> None:  # noqa: ARG001
    """Check for duplicate test names in test suite.

    Raises:
        RuntimeError: if duplicate tests found

    """
    if duplicates := check_duplicate_test_names.run(Path(test_path)):
        raise RuntimeError(f'Duplicate test names found ({duplicates}). See log output above for details.')  # noqa: EM102
