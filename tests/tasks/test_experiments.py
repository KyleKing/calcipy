import pytest

from calcipy.collection import Collection
from calcipy.tasks import experiments
from calcipy.tasks.experiments import check_duplicate_tests


def test_namespace_exposes_only_the_experiments():
    assert set(Collection.from_module(experiments).task_names) == {
        'bump-tag',
        'check-duplicate-tests',
        'sync-pyproject-versions',
    }


@pytest.mark.parametrize(('second_name', 'is_duplicate'), [('test_a', True), ('test_b', False)])
def test_check_duplicate_tests(ctx, tmp_path, second_name, is_duplicate):
    (tmp_path / 'test_one.py').write_text('def test_a():\n    pass\n')
    (tmp_path / 'test_two.py').write_text(f'def {second_name}():\n    pass\n')

    if is_duplicate:
        with pytest.raises(RuntimeError, match='test_a'):
            check_duplicate_tests(ctx, test_path=str(tmp_path))
    else:
        check_duplicate_tests(ctx, test_path=str(tmp_path))
