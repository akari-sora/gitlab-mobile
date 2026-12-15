# Contributing to Mergeline

Thank you for helping. This page is the short version; the binding rules are in [`AGENTS.md`](AGENTS.md) and the architecture and conventions in [`CLAUDE.md`](CLAUDE.md).

## Where things happen

- **Canonical repository:** https://gitlab.com/aa22396584/gitlab-mobile. Issues, merge requests, pipelines and releases live there.
- **GitHub** carries a read-only mirror of `main`. Please do not open pull requests there; open a merge request on GitLab instead.
- **Security problems** are reported privately. See [SECURITY.md](SECURITY.md).

## Reporting a bug or asking for a feature

Open an issue on GitLab and pick the **Bug** or **Feature request** template. A good bug report says:

- the app version and channel (shown under Me), the device and Android version;
- the GitLab version, and whether it is GitLab.com or self-managed;
- what you did, what you expected and what happened.

Never paste a token, private source code, private job logs or an account dump into an issue. Replace them with made-up values. If the problem cannot be shown without private data, say so and describe its shape instead.

## Before you write code

- For anything larger than a small fix, open an issue first so the approach can be agreed. [Plan and status](docs/PLAN_STATUS.md) shows what is already planned or in progress.
- One merge request per change, and keep it small.
- Read the [architecture overview](docs/ARCHITECTURE.md) for the map, then the section of [`CLAUDE.md`](CLAUDE.md) that covers the area you touch.

## Set up

Flutter is pinned to **3.47.2** through `.fvmrc`; use [fvm](https://fvm.app) so your system Flutter cannot drift. `pubspec.lock` is committed and enforced.

```sh
fvm flutter pub get --enforce-lockfile
fvm flutter analyze --no-pub
fvm flutter test --no-pub
python3 -m unittest discover -s tool/tests -p 'test_*.py'
python3 -m unittest discover -s ci/tests -p '*_test.py'
```

The [development guide](docs/DEVELOPMENT.md) covers running the app on Android, signing, CI and the smoke tools.

## Rules that reviewers will check

- **Analyzer clean, including info diagnostics.** CI fails on an unused import.
- **Do not mass-format.** Format only the lines you touch; much of the code predates `dart format` output.
- **Tests come with the change.** HTTP is faked at the Dio adapter level (`test/support/fake_adapter.dart`); widget tests that trigger requests use `settleNetworkWidgets`. Do not hard-code a test count anywhere.
- **No user-facing string literals in `lib/`.** Add the text to `lib/l10n/arb/app_zh_TW.arb` (the template), add the same key with the same placeholders to every other catalog, run `python3 tool/l10n.py` and commit the ARB and generated files together.
- **No new disk writes without updating the list.** The Persistence section of [`CLAUDE.md`](CLAUDE.md) is a closed list of what the app may store. A change that persists something new updates that list and its clean-up path in the same merge request.
- **Writes are never retried automatically**, and a 404 is treated as ambiguous. Keep the `GitLabApi` invariants when adding endpoints.
- **No secrets, ever:** no tokens, credentials, private repository content, private traces, keystores or passwords in code, tests, fixtures, logs, screenshots or merge-request text. Tests use synthetic credentials.
- **Documentation links stay valid.** `python3 tool/check_docs.py` checks relative links and anchors in every Markdown file; it runs in CI.

## Commit messages and merge requests

- Commits follow [Conventional Commits](https://www.conventionalcommits.org/): `feat(auth):`, `fix(ui):`, `docs:`, `test:`, `ci:`, `refactor:`, `build:`.
- The merge-request template asks what changed, why, and **what you actually ran**. Keep the kinds of evidence apart: synthetic tests, live reads against a real GitLab, emulator runs and physical-device runs are different things, and anything you did not run is `NOT_RUN`. "It compiles" is not a test result.
- Update [Plan and status](docs/PLAN_STATUS.md) in the same merge request when a status changes, and add user-visible changes to the [changelog](CHANGELOG.md) when a release is cut.
- A documentation-only merge request (Markdown and images under `docs/`, and root-level `*.md`) skips the Flutter and Android jobs; the Python checks still run.

## Translations

The app ships in 24 languages. Traditional Chinese (`app_zh_TW.arb`) is the source; the other catalogs are translations of it. To fix a translation, edit the value in that language's `lib/l10n/arb/app_<locale>.arb`, keep the placeholders exactly as they are, run `python3 tool/l10n.py` and include the regenerated files. `python3 -m unittest discover -s tool/tests -p 'test_l10n.py'` catches incomplete catalogs and placeholder drift.

## AI-assisted contributions

This project is itself developed with AI coding agents, and AI-assisted merge requests are welcome on the same terms as any other: you have read and understood every line you submit, you ran the checks you list, and you say so in the merge request. Unreviewed generated code, invented test results and generated issue reports that were never reproduced will be closed.

## Licence

Mergeline is licensed under the [GNU AGPL v3.0](LICENSE). By submitting a contribution you agree that it is provided under the same licence.
