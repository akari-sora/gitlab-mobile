## What changed

<!-- One or two sentences a reviewer can check against the diff. -->

## Why

<!-- The problem, with the issue number if there is one: Closes #123 -->

## How it was tested

<!-- Only what you actually ran. Anything not run is NOT_RUN. -->

- [ ] `fvm flutter analyze --no-pub`
- [ ] `fvm flutter test --no-pub` (or the files you ran: )
- [ ] `python3 -m unittest discover -s tool/tests -p 'test_*.py'` and `-s ci/tests -p '*_test.py'` (when `tool/`, `ci/` or docs changed)
- [ ] Emulator or device run: 
- [ ] Live read or write against a real GitLab: 

## Checklist

- [ ] No tokens, credentials, private source or private logs in code, tests, fixtures, screenshots or this description
- [ ] New UI text is in the ARB catalogs and `python3 tool/l10n.py` was run
- [ ] No new disk writes, or the Persistence list in `CLAUDE.md` is updated
- [ ] `docs/PLAN_STATUS.md` updated if a status changed
- [ ] Screenshots attached for a UI change (sample data only)
