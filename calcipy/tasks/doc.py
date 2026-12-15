"""Document CLI."""

import webbrowser
from pathlib import Path
from typing import Any

from corallium.file_helpers import open_in_browser
from corallium.tomllib import tomllib
from invoke.context import Context

from calcipy.cli import task
from calcipy.invoke_helpers import get_project_path, run
from calcipy.markup_writer import write_template_formatted_sections

from .executable_utils import python_m

ZENSICAL_CONFIG = Path('zensical.toml')
"""zensical.toml Path."""


def _read_zensical_project() -> dict[str, Any]:
    path_config = get_project_path() / ZENSICAL_CONFIG
    if not path_config.is_file():
        msg = f'Expected Zensical configuration at {path_config}. Run `copier update` to replace mkdocs.yml'
        raise FileNotFoundError(msg)
    return tomllib.loads(path_config.read_text(encoding='utf-8')).get('project', {})


def get_out_dir() -> Path:
    """Returns the Zensical-specified site directory."""
    return Path(_read_zensical_project().get('site_dir', 'site'))


def _is_local() -> bool:
    """Check if Zensical is configured for local output rather than hosted.

    See notes on local-link configuration here: https://github.com/timothycrosley/portray/issues/65

    """
    return _read_zensical_project().get('use_directory_urls') is False


@task()
def build(ctx: Context) -> None:
    """Build documentation with Zensical."""
    write_template_formatted_sections()
    run(ctx, f'{python_m()} zensical build')


@task()
def watch(ctx: Context) -> None:
    """Serve local documentation for local editing."""
    if _is_local():  # pragma: no cover
        open_in_browser(get_out_dir() / 'index.html')
    else:  # pragma: no cover
        webbrowser.open('http://localhost:8000')
        run(ctx, f'{python_m()} zensical serve')
