from unittest.mock import call, patch

import pytest

from calcipy.tasks.executable_utils import python_m
from calcipy.tasks.lint import check
from calcipy.tasks.types import mypy, pyright, ty


@pytest.mark.parametrize(
    ('task', 'kwargs', 'commands'),
    [
        (
            pyright,
            {},
            [
                call('which pyright', warn=True, hide=True),
                'pyright',
            ],
        ),
        (mypy, {}, [f'{python_m()} mypy']),
        (ty, {}, ['ty check "calcipy" tests']),
    ],
)
def test_types(ctx, task, kwargs, commands, assert_run_commands):
    task(ctx, **kwargs)

    assert_run_commands(ctx, commands)


@pytest.mark.parametrize(
    ('task', 'command'),
    [
        (check, f'{python_m()} ruff check "src/my_pkg" ./tests'),
        (ty, 'ty check "src/my_pkg" tests'),
    ],
)
def test_src_layout(ctx, task, command, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'src' / 'my_pkg').mkdir(parents=True)

    with patch('calcipy.invoke_helpers.read_package_name', return_value='my-pkg'):
        task(ctx)

    ctx.run.assert_called_once_with(command)
