from unittest.mock import Mock, call

import pytest
from beartype.typing import cast
from invoke.context import MockContext
from invoke.runners import Result

from calcipy.tasks import lint
from calcipy.tasks.executable_utils import (
    _EXECUTABLE_CACHE,
    PRE_COMMIT_MESSAGE,
    VALE_MESSAGE,
    check_installed,
    resolve_executable,
)


@pytest.mark.parametrize(
    ('task', 'executable', 'message'),
    [
        (lint.pre_commit, 'prek', PRE_COMMIT_MESSAGE),
        (lint.prose, 'vale', VALE_MESSAGE),
    ],
)
def test_task_stops_when_executable_missing(task, executable, message):
    ctx = MockContext(run=Result(exited=1))

    with pytest.raises(RuntimeError) as exc_info:
        task(ctx)

    assert str(exc_info.value) == message
    assert cast(Mock, ctx.run).call_args_list == [call(f'which {executable}', warn=True, hide=True)]


_NOT_CACHED = object()


@pytest.mark.parametrize(
    ('cached', 'raises', 'lookups'),
    [(_NOT_CACHED, False, 1), (Result(exited=0), False, 0), (Result(exited=1), True, 0), (None, True, 0)],
)
def test_check_installed_caches_lookup(ctx, cached, raises, lookups):
    if cached is not _NOT_CACHED:
        _EXECUTABLE_CACHE['tool'] = cached

    for _ in range(2):
        if raises:
            with pytest.raises(RuntimeError, match=r'^missing$'):
                check_installed(ctx, executable='tool', message='missing')
        else:
            check_installed(ctx, executable='tool', message='missing')

    assert ctx.run.call_args_list == [call('which tool', warn=True, hide=True)] * lookups


def _lookup_results(*stdouts):
    return [Result(stdout=out, exited=0 if out else 1) for out in stdouts]


@pytest.mark.parametrize(
    ('venv_has_tool', 'lookups', 'expected', 'calls'),
    [
        (True, ['', ''], 'VENV', []),
        (False, ['/mise/tool\n', '/usr/bin/tool\n'], '/mise/tool', ['mise which tool']),
        (False, ['', '/usr/bin/tool\n'], '/usr/bin/tool', ['mise which tool', 'which tool']),
    ],
    ids=['uv-first', 'mise-second', 'global-last'],
)
def test_resolve_executable_order(ctx, tmp_path, monkeypatch, venv_has_tool, lookups, expected, calls):
    monkeypatch.setattr('calcipy.tasks.executable_utils.python_dir', lambda: tmp_path)
    if venv_has_tool:
        (tmp_path / 'tool').touch()
        expected = str(tmp_path / 'tool')
    ctx.run.side_effect = _lookup_results(*lookups)

    assert resolve_executable(ctx, 'tool', 'missing') == expected
    assert [c.args[0] for c in ctx.run.call_args_list] == calls


def test_resolve_executable_missing(ctx, tmp_path, monkeypatch):
    monkeypatch.setattr('calcipy.tasks.executable_utils.python_dir', lambda: tmp_path)
    ctx.run.side_effect = _lookup_results('', '')

    with pytest.raises(RuntimeError, match=r'^missing$'):
        resolve_executable(ctx, 'tool', 'missing')
