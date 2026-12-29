import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from calcipy.tasks.doc import build, watch
from calcipy.tasks.executable_utils import python_m

_README = """# Title

<!-- {cts} SOURCE_FILE=/src.py; -->
stale
<!-- {cte} -->

<!-- {cts} COVERAGE table; -->
stale
<!-- {cte} -->

<!-- {cts} UNKNOWN=1; -->
kept
<!-- {cte} -->
"""

_README_BUILT = """# Title

<!-- {cts} SOURCE_FILE=/src.py; -->

```py
x = 1
```

<!-- {cte} -->

<!-- {cts} COVERAGE table; -->

| File       | Statements | Missing | Excluded | Coverage |
|------------|-----------:|--------:|---------:|---------:|
| `src.py`   | 2          | 1       | 0        | 50.0%    |
| **Totals** | 2          | 1       | 0        | 50.0%    |

Generated on: 2024-01-02

<!-- {cte} -->

<!-- {cts} UNKNOWN=1; -->
kept
<!-- {cte} -->
"""

_SUMMARY = {'num_statements': 2, 'missing_lines': 1, 'excluded_lines': 0, 'percent_covered': 50.0}


def test_build_formats_markdown_then_runs_zensical(ctx, tmp_project):
    (tmp_project / 'zensical.toml').write_text('[project]\ndocs_dir = "documentation"\n')
    (tmp_project / 'src.py').write_text('x = 1\n')
    coverage_data = {
        'meta': {'timestamp': '2024-01-02T03:04:05'},
        'files': {'src.py': {'summary': _SUMMARY}},
        'totals': _SUMMARY,
    }
    (tmp_project / 'coverage.json').write_text(json.dumps(coverage_data))
    readme = tmp_project / 'README.md'
    readme.write_text(_README)

    build(ctx)

    assert readme.read_text() == _README_BUILT
    assert [c.args for c in ctx.run.call_args_list] == [(f'{python_m()} zensical build',)]


@pytest.mark.parametrize(
    ('zensical_toml', 'local'),
    [
        ('[project]\nuse_directory_urls = false\nsite_dir = "out"\n', True),
        ('[project]\nuse_directory_urls = true\nsite_dir = "out"\n', False),
        ('', False),
    ],
    ids=['local-urls', 'hosted', 'empty-config'],
)
def test_watch(ctx, tmp_project, monkeypatch, assert_run_commands, zensical_toml, local):
    (tmp_project / 'zensical.toml').write_text(zensical_toml)
    open_in_browser = Mock()
    open_url = Mock()
    monkeypatch.setattr('calcipy.tasks.doc.open_in_browser', open_in_browser)
    monkeypatch.setattr('calcipy.tasks.doc.webbrowser.open', open_url)

    watch(ctx)

    if local:
        open_in_browser.assert_called_once_with(Path('out/index.html'))
        open_url.assert_not_called()
        assert_run_commands(ctx, [])
    else:
        open_in_browser.assert_not_called()
        open_url.assert_called_once_with('http://localhost:8000')
        assert_run_commands(ctx, [f'{python_m()} zensical serve'])


def test_watch_without_zensical_config(ctx, tmp_project):
    (tmp_project / 'mkdocs.yml').write_text('site_dir: out\n')

    with pytest.raises(FileNotFoundError, match='copier update'):
        watch(ctx)
