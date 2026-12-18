# Contributing

## Set up

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; on macOS and Linux: source .venv/bin/activate
pip install -e ".[dev]"
roblox-asset fetch-docs
npx skills install            # the third-party agent skills listed in skills-lock.json
npx antislop-ai               # antislop for Claude Code and Codex, This project
```

Use Python 3.13 or 3.11 if you want to build GLBs: sand3d's `bpy` has no 3.12 wheel. The unit
tests run on 3.12 too and skip the build test.

## Before you open a pull request

- `pytest -q` and `ruff check src tests blender_scripts` pass.
- New code comes with a test. GLB checks get a case in `tests/test_glb_verify.py` built with
  `tests/glb_factory.py`, not a binary fixture.
- A new example program passes `roblox-asset check`, builds, and passes `roblox-asset verify`.
- Luau files start with `--!strict` and run on the client unless they change game state.

## Style

- Python: PEP 8 as ruff enforces it, line length 100. Type hints on public functions.
- Comments only for a reason the code cannot show: a limit, a workaround, a Roblox quirk.
- Commit messages: `<type>: <what>`, about 50 characters, imperative mood
  (`fix: count triangle strips in verify`). Types: feat, fix, refactor, docs, test, chore.

## Licensing

Code is Apache-2.0. By opening a pull request you certify that you wrote the change or have the
right to submit it under that license ([Developer Certificate of Origin](https://developercertificate.org/));
sign your commits with `git commit -s`.

Do not commit the files in `prompts/vendor/`: they are sand3d's documentation, fetched on demand.
