# Roadmap

Outstanding work for calcipy, ordered by what blocks the most other things.
This file
replaces the scratch notes that used to sit at the repo root and under
`docs/superpowers/plans/`.
The planning detail worth keeping from them is in the
appendices.

Reaching a downstream project takes a calcipy release to PyPI, then a
[calcipy_template](https://github.com/KyleKing/calcipy_template) release, then a
`copier update` in each child.

## Now

### Finish ADR-0009 in the template

[ADR-0009](docs/docs/adr/0009-pin-ruff-versions-for-the-lint-fix-hook.md) rests on
`required-version` under `[tool.ruff]` in each child's `pyproject.toml`, and that line
does not exist yet.
calcipy carries its half (`ruff >=0.17.6,<0.18.0` on the `lint` extra), but
calcipy_template's `package_template/pyproject.toml.jinja` only sets `required-version`
under `[tool.uv]`, which constrains uv rather than ruff.

Until the template writes that line, a hook/lockfile ruff mismatch stays silent, so the
fix loop can stop converging again.
That is the exact failure the ADR exists to prevent.

The ceiling also needs a `Hold` entry in `.doneram.pkl` (the `# TODO` at
`pyproject.toml:75`).
`.doneram.pkl` already tracks the workflow and `mkdocs.yml` pins, and
calcipy_template's config is the worked example: the hold keeps taking updates below
`max` and carries the reason, so a stale pin fails the run instead of rotting unnoticed.
Both land before the nox work, because each ruff minor bump moves the ceiling.

### Make `lint.prose` work in a template child

vale exits with a runtime error when no `.vale.ini` is present, and calcipy packages
none, so `lint.prose` only runs in repos that hand-wrote the config.
calcipy's own
`.vale.ini` is the only reason the task works here.
Either pass `--config` pointing at a
packaged default (`StylesPath` wants a cache dir rather than a path inside
site-packages), or distribute the file from calcipy_template.
Recorded under
Consequences in
[ADR-0008](docs/docs/adr/0008-adopt-vale-ai-tells-for-prose-linting.md).

## Next

### Judge `lint.slop-export` before it leaves beta

calcipy's own docs export to 33 documents and 33,182 words, which is thin for the n-gram
fingerprinting slop-forensics does.
The open question is whether a corpus this size
yields a stable word list at all.
Run it against a release cycle's worth of prose, then
promote the task, widen the corpus, or drop it.

### Close out the Zensical migration

Loose ends from the move off MkDocs + Material:

- `docs/gen_ref_nav.py` is a standalone script because Zensical does not support
    `mkdocs-gen-files`
    ([zensical/backlog#8](https://github.com/zensical/backlog/issues/8)).
    Restore the two
    `mkdocs_gen_files` lines once the plugin is supported natively
- The `doc` extra still pulls five `mkdocs-*` plugins plus `mkdocstrings`.
    Audit which
    ones Zensical actually consumes through its module mapping and drop the rest, so
    children stop installing dead dependencies

## Scope reduction

The largest body of work, and the one with the least agreement between the plans that
fed it.
It serves [#136](https://github.com/KyleKing/calcipy/issues/136), which argues
calcipy should run as a tool (`uvx`, `pipx`) rather than as a project dependency.
The
end state is calcipy keeping only first-party tooling (code tag collection, the
duplicate-test check, the griffe-based bump, the pyproject sync) and handing the
wrappers to calcipy_template.

### Move nox to mise

Decided: mise replaces nox, and the noxfile moves to calcipy_template for projects that
still want it.
Appendix B has the parity check.
calcipy's own CI never runs nox (one Python 3.11 job), so the work is the template side
and calcipy's deprecation path:

- Fix `mise.toml` first, because its lint tasks point at `./src/calcipy`, which does not
    exist (the package lives at `calcipy/`)
- Add `mise.toml.jinja` test tasks to calcipy_template for each Python version in
    `[tools]`, and move `noxfile.py` there
- Deprecate `nox.noxfile` and the `calcipy[nox]` extra with a warning, then drop both
    in the next major version
- Refresh `docs/README.md:9` and `:218`, which still describe nox as the multi-version
    story

Open: how per-Python-version pytest configuration is handled.

### Move the wrapper tasks to mise

Appendix A inventories all 20 invoke tasks: 14 are pure shell (`lint.check`, `lint.fix`,
`types.mypy`, `types.pyright`, `test.pytest`, `doc.watch`, and the rest) against 6 that
need Python (`pack.bump_tag`, `pack.sync_pyproject_versions`, `tags.collect_code_tags`,
`doc.build`, `cl.write`, `test.check`).
Appendix C carries the mise usage syntax the
translation needs, so what remains is the rollout rather than the design.

The sequencing question left open is whether mise becomes the sole entry point (calling
calcipy for the six complex tasks) or whether both interfaces stay.
One entry point is
worth more than the migration costs, though it breaks every child's muscle memory and
every CI file at once, so it wants its own ADR.

### Write the `select = ['ALL']` ADR

[ADR-0009](docs/docs/adr/0009-pin-ruff-versions-for-the-lint-fix-hook.md) names this as
the deeper cause it deliberately did not address: `select = ['ALL']` with
`preview = true` enrolls the whole fleet in every preview rule on the day it is
released, and ruff's versioning policy allows preview rules to appear and change
behavior in a patch release.
Narrowing to explicit rule families removes the
auto-enrollment, at the cost of every rule nobody thought to list.

Revisit when `required-version` proves to be a bandage on a wound that keeps reopening,
or after two ruff minors pass cleanly and the question can be closed.

## Cleanup

### Fix the code tag summary's signal-to-noise

`docs/docs/CODE_TAG_SUMMARY.md` lists 11 tags and 8 of them are test fixtures from
`tests/tasks/test_tags.py` (`# TODO: root task`, `# TODO: include`, and friends).
Two
real tags are buried in the noise. Exclude `tests/` from the default collection, or
teach the collector to skip string literals.

### Refresh the stale docs

- `docs/docs/MIGRATION.md` documents the v6 Poetry-to-uv move in emoji checkmarks.
    It
    reads as a release announcement rather than a migration guide, and it will not age
    well past v7

## Appendix A: invoke task inventory

Which of the 20 tasks can become a mise task directly, and which need to keep calling
calcipy.

| Task                             | Shell command                                          | Miseable | Notes                                             |
| -------------------------------- | ------------------------------------------------------ | -------- | ------------------------------------------------- |
| **cl.bump**                      | `cz bump && git push && gh release`                    | Y        | Chain, optional suffix                            |
| **cl.write**                     | `cz changelog` plus a file move                        | N        | Post-command file operations                      |
| **doc.build**                    | Python preprocessing, then `zensical build`            | N        | Requires `write_template_formatted_md_sections()` |
| **doc.deploy**                   | `prek uninstall`, publish, `prek install`              | Y        | Multi-command                                     |
| **doc.watch**                    | `zensical serve`                                       | Y        | Simple                                            |
| **lint.check**                   | `python -m ruff check <target>`                        | Y        | Supports file args                                |
| **lint.fix**                     | `python -m ruff check --fix [--unsafe-fixes] <target>` | Y        | Optional flag                                     |
| **lint.pre_commit**              | `prek install && prek autoupdate && prek run ...`      | Y        | Multi-command chain                               |
| **lint.watch**                   | `python -m ruff check --watch <target>`                | Y        | Simple                                            |
| **nox.noxfile**                  | `python -m nox [--session <s>]`                        | Y        | Optional arg                                      |
| **pack.bump_tag**                | Python, griffe API analysis                            | N        | Semver logic                                      |
| **pack.lock**                    | `uv lock`                                              | Y        | Simple, no args                                   |
| **pack.sync_pyproject_versions** | Python, parses the lock and rewrites pyproject         | N        | File manipulation                                 |
| **tags.collect_code_tags**       | Python, regex parse and markdown generation            | N        | Code analysis                                     |
| **test.check**                   | Python, AST parse for duplicates                       | N        | Code analysis                                     |
| **test.coverage**                | `coverage run && report && html && json`               | Y        | Multi-command                                     |
| **test.pytest**                  | `python -m pytest ./tests --cov=<pkg> ...`             | Y        | Many optional args                                |
| **test.watch**                   | `ptw . --now ./tests ...`                              | Y        | Optional filters                                  |
| **types.mypy**                   | `python -m mypy`                                       | Y        | No args                                           |
| **types.pyright**                | `pyright`                                              | Y        | No args                                           |

Every task marked N stays in calcipy under either plan, called from mise as
`uv run calcipy <task>`.

## Appendix B: nox parity in mise

`mise.toml` defines `test`, `test:311`, `test:314`, `test:all`, and `test:all-verbose`,
each running `uv run --group ci pytest tests/` against a Python version from `[tools]`.
The noxfile does the same through `get_tool_versions()` plus a `uv sync` per session.

The difference is where versions live.
mise declares them in config where the noxfile discovers them programmatically, and it
creates no venv per session, so it runs faster with one tool fewer.
Template children need the same task list generated from their own `[tools]` table,
which is the part to write in `mise.toml.jinja`.

## Appendix C: mise usage syntax

Reference for translating invoke's flags and arguments when the tasks in Appendix A move
over.

| Type                | Syntax                                     | Description                 |
| ------------------- | ------------------------------------------ | --------------------------- |
| Required positional | `arg "<name>"`                             | Must be provided            |
| Optional positional | `arg "[name]"`                             | Can be omitted              |
| Variadic            | `arg "<name>" var=#true`                   | Captures all remaining args |
| Flag (boolean)      | `flag "-s --long"`                         | True if present             |
| Option (with value) | `flag "-o --option <value>"`               | Requires a value            |
| Default value       | `arg "<name>" default="value"`             | Fallback if not provided    |
| Choices             | `flag "-t --type <t>" { choices "a" "b" }` | Constrained values          |

In `run`, `${usage_name}` is the raw value (empty when unset), `${usage_name?}` errors
when unset, and `${usage_name:-default}` falls back.

Argument passing is the part that bites.
With multiple `run` commands, args reach the
last command only.
Args are not forwarded to `depends`, `pre`, or `post` tasks.
Use an
explicit `:::` to pass them to each task separately.

```toml
[tasks.lock]
description = "Update uv lock file"
run = "uv lock"

[tasks."lint:fix"]
description = "Run ruff with fixes"
usage = 'flag "-u --unsafe" help="Apply unsafe fixes"'
run = '''
#!/usr/bin/env bash
unsafe_flag=""
if [ "${usage_unsafe:-false}" = "true" ]; then
  unsafe_flag="--unsafe-fixes"
fi
uv run ruff check --fix $unsafe_flag ./calcipy ./tests
'''

[tasks."tags:collect"]
description = "Collect code tags (via calcipy)"
usage = 'arg "[args]" var=#true'
run = "uv run calcipy tags.collect-code-tags ${usage_args:-}"
```
