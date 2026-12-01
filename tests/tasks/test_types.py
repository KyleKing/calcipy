from unittest.mock import Mock, call, patch

import pytest
from beartype.typing import cast
from invoke.context import MockContext
from invoke.runners import Result

from calcipy.tasks.executable_utils import python_m
from calcipy.tasks.lint import check
from calcipy.tasks.types import mypy, pyright, ty


@pytest.mark.parametrize(
    ('task', 'dirs', 'commands'),
    [
        (mypy, [], [f'{python_m()} mypy']),
        (ty, ['mypkg'], ['ty check "mypkg" tests']),
        (ty, ['src/mypkg', 'mypkg'], ['ty check "src/mypkg" tests']),
        (ty, [], ['ty check . tests']),
    ],
    ids=['mypy', 'ty-flat-layout', 'ty-src-layout', 'ty-no-package-dir'],
)
def test_types(ctx, tmp_project, task, dirs, commands, assert_run_commands):
    for dir_name in dirs:
        (tmp_project / dir_name).mkdir(parents=True)

    task(ctx)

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


def test_pyright_runs_the_resolved_executable(tmp_path, monkeypatch):
    monkeypatch.setattr('calcipy.tasks.executable_utils.python_dir', lambda: tmp_path)
    ctx = MockContext(run=Result(stdout='/mise/bin/pyright\n'))

    pyright(ctx)

    assert cast(Mock, ctx.run).call_args_list == [
        call('mise which pyright', warn=True, hide=True),
        call('/mise/bin/pyright'),
    ]
