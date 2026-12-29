# Developer Notes

## Local Development

```sh
git clone https://github.com/kyleking/calcipy.git
cd calcipy
uv sync --all-extras

# See the available tasks
uv run calcipy
# Or use the local `run` file, which can extend calcipy
./run

# Run the default task list (lint, auto-format, test coverage, etc.)
./run main

# Make code changes and run specific tasks as needed:
./run lint.fix test

# Install globally
uv tool install ".[ddict,doc,experimental,lint,tags,test,types]" --force --editable
```

Write `docs/docs/CODE_TAG_SUMMARY.md` (gitignored, built by the docs workflow) with `./run tags`.

### Shell Completion

Calcipy supports shell completion via Invoke's built-in completion scripts.

**Zsh:**

```sh
calcipy --print-completion-script zsh > ~/.calcipy-completion.zsh
echo 'source ~/.calcipy-completion.zsh' >> ~/.zshrc
```

**Bash:**

```sh
calcipy --print-completion-script bash > ~/.calcipy-completion.bash
echo 'source ~/.calcipy-completion.bash' >> ~/.bashrc
```

**Fish:**

```sh
calcipy --print-completion-script fish > ~/.config/fish/completions/calcipy.fish
```

For projects using `./run` as the entry point, replace `calcipy` with the appropriate script name.

### Maintenance

Upgrade dependencies with:

```sh
uv lock --upgrade
uv sync --all-extras
```

### Known follow-ups

`doc.build` rewrites the `{cts}` blocks in `docs/README.md`, and mdformat then reformats what it wrote, so the file shows as modified after every `./run main` or `./run release` even when no content changed. Committing or discarding it is equally safe. The fix is to have the cts writer emit the spacing mdformat expects, rather than leaving the two to disagree on every build.

ADR-0008 (pin ruff versions for the lint-fix hook) is proposed, not implemented. It calls for bounding ruff to `>=0.16.0,<0.17.0` on the `lint` extra and having calcipy_template write a matching `required-version` under `[tool.ruff]` in each child, so that a hook binary outside a child's window exits with a version error instead of rewriting files the child's pinned ruff cannot parse. Landing it costs a calcipy release, a calcipy_template release, and a copier rollout across the children, so it needs planning rather than a spare afternoon.

## Publishing

A pushed tag triggers a GitHub Actions publish to PyPI through Trusted Publishing.

The maintainer works trunk-based on `main` and releases from a local checkout, so a push alone publishes nothing. Contributors other than the maintainer fork the repository and open a pull request.

```sh
./run release              # bump the version, tag, and write the changelog
./run release --suffix=rc  # For pre-releases

git commit -am "docs: update changelog"
git push --follow-tags     # publishes, because the tag triggers the workflow
```

`./run release` never pushes. The changelog has to follow the tag to cover it, so it is left uncommitted for you to review.

### Initial Setup

One-time setup to enable PyPI Trusted Publishing:

**Configure GitHub Environments**

Repository Settings → Environments:
- Create `testpypi` environment (no protection rules)
- Create `pypi` environment with "Required reviewers" enabled

**Register Trusted Publishers**

PyPI: https://pypi.org/manage/project/calcipy/settings/publishing/
- Owner: `kyleking`
- Repository: `calcipy`
- Workflow: `publish.yml`
- Environment: `pypi`
    - Or environment `testpypi` (for [TestPyPI](https://test.pypi.org/manage/account/publishing))

### Manual Publishing

To publish by hand:

```sh
export UV_PUBLISH_TOKEN=pypi-...
uv build
uv publish
```

## Current Status

<!-- {cts} COVERAGE -->

| File                                                | Statements | Missing | Excluded | Coverage |
|-----------------------------------------------------|-----------:|--------:|---------:|---------:|
| `calcipy/__init__.py`                               | 4          | 0       | 0        | 100.0%   |
| `calcipy/_compat.py`                                | 3          | 0       | 0        | 100.0%   |
| `calcipy/_runtime_type_check_setup.py`              | 13         | 0       | 37       | 100.0%   |
| `calcipy/can_skip.py`                               | 4          | 0       | 0        | 100.0%   |
| `calcipy/cli.py`                                    | 34         | 0       | 78       | 97.4%    |
| `calcipy/code_tag_collector/__init__.py`            | 5          | 0       | 3        | 100.0%   |
| `calcipy/code_tag_collector/_collector.py`          | 4          | 0       | 0        | 100.0%   |
| `calcipy/collection.py`                             | 45         | 0       | 65       | 98.0%    |
| `calcipy/dot_dict/__init__.py`                      | 3          | 0       | 2        | 100.0%   |
| `calcipy/dot_dict/_dot_dict.py`                     | 6          | 0       | 0        | 100.0%   |
| `calcipy/experiments/__init__.py`                   | 0          | 0       | 0        | 100.0%   |
| `calcipy/experiments/bump_programmatically.py`      | 4          | 0       | 25       | 100.0%   |
| `calcipy/experiments/check_duplicate_test_names.py` | 33         | 0       | 2        | 98.2%    |
| `calcipy/experiments/slop_corpus_export.py`         | 31         | 0       | 0        | 100.0%   |
| `calcipy/experiments/sync_package_dependencies.py`  | 4          | 0       | 0        | 100.0%   |
| `calcipy/file_search.py`                            | 4          | 0       | 0        | 100.0%   |
| `calcipy/invoke_helpers.py`                         | 37         | 0       | 2        | 100.0%   |
| `calcipy/markup_table.py`                           | 4          | 0       | 0        | 100.0%   |
| `calcipy/markup_writer/__init__.py`                 | 3          | 0       | 2        | 100.0%   |
| `calcipy/markup_writer/_writer.py`                  | 109        | 0       | 9        | 97.0%    |
| `calcipy/noxfile/__init__.py`                       | 3          | 0       | 2        | 100.0%   |
| `calcipy/noxfile/_noxfile.py`                       | 12         | 0       | 34       | 100.0%   |
| `calcipy/scripts.py`                                | 6          | 0       | 51       | 100.0%   |
| `calcipy/tasks/__init__.py`                         | 0          | 0       | 0        | 100.0%   |
| `calcipy/tasks/all_tasks.py`                        | 37         | 0       | 0        | 100.0%   |
| `calcipy/tasks/cl.py`                               | 21         | 0       | 0        | 100.0%   |
| `calcipy/tasks/defaults.py`                         | 17         | 0       | 0        | 94.7%    |
| `calcipy/tasks/doc.py`                              | 35         | 0       | 9        | 100.0%   |
| `calcipy/tasks/executable_utils.py`                 | 32         | 0       | 0        | 97.2%    |
| `calcipy/tasks/lint.py`                             | 63         | 0       | 0        | 94.9%    |
| `calcipy/tasks/most_tasks.py`                       | 29         | 0       | 0        | 100.0%   |
| `calcipy/tasks/nox.py`                              | 8          | 0       | 0        | 100.0%   |
| `calcipy/tasks/pack.py`                             | 24         | 0       | 0        | 96.7%    |
| `calcipy/tasks/tags.py`                             | 29         | 0       | 0        | 100.0%   |
| `calcipy/tasks/test.py`                             | 41         | 0       | 2        | 98.0%    |
| `calcipy/tasks/types.py`                            | 16         | 0       | 0        | 100.0%   |
| **Totals**                                          | 723        | 0       | 323      | 98.2%    |

Generated on: 2026-09-02

<!-- {cte} -->
