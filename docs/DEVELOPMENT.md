# Development guide

How to build, test and ship Mergeline. The binding rules are in [`AGENTS.md`](../AGENTS.md) (development contract) and [`CLAUDE.md`](../CLAUDE.md) (architecture, persistence, conventions); [CONTRIBUTING.md](../CONTRIBUTING.md) is the short version for a first merge request, and [Architecture overview](ARCHITECTURE.md) is the map of the code.

## Toolchain

- Flutter **3.47.2** (Dart 3.13.2), pinned in `.fvmrc`. Use the `fvm` prefix so a system Flutter cannot drift.
- `pubspec.lock` is committed and enforced (`--enforce-lockfile`).
- Python 3 for the tooling under `tool/` and `ci/` (standard library only for the checks below).
- Native runners (`android/`, `ios/`, `.metadata`) are **not committed**. `tool/bootstrap.py` generates them with `flutter create` and hardens them (no cleartext HTTP, no backup, keychain entitlements, the link trampoline, the app-lock activity). It refuses to overwrite existing native directories and rejects any Flutter other than the pinned one.

## Everyday commands

```sh
fvm flutter pub get --enforce-lockfile
fvm flutter analyze --no-pub
fvm flutter test --no-pub
fvm flutter test --no-pub test/session_test.dart                        # one file
fvm flutter test --no-pub test/session_test.dart --plain-name 'select'  # one test by name
fvm exec bash ci/check.sh    # what CI runs: analysis, tests with coverage, JUnit report
```

The analyzer is strict (`strict-casts`, `strict-inference`, `strict-raw-types`, `unawaited_futures`, `avoid_print`) and CI fails on **info** diagnostics too. Format only the lines you touch; do not run `dart format` over the repository.

Python-side checks, which also run in CI (`python_checks`):

```sh
python3 -m unittest discover -s ci/tests -p '*_test.py' -v
python3 -m unittest discover -s tool/tests -p 'test_*.py' -v   # bootstrap, signing, icon, l10n and docs checks
python3 tool/check_docs.py        # relative links and anchors in every Markdown file
python3 tool/l10n.py              # regenerate lib/l10n/strings*.g.dart after editing lib/l10n/arb
python3 -m compileall -q ci tool
```

## Run or build the Android app

```sh
python3 tool/bootstrap.py --flutter .fvm/flutter_sdk/bin/flutter
python3 tool/android_signing.py configure android/app/build.gradle.kts
fvm flutter build apk --debug --flavor gitlab
fvm exec bash ci/build_android.sh     # gitlab-flavor APK + build-metadata.json + SHA256SUMS
```

Local debug, profile and release APKs share one stable development signer, so one build can update another without clearing app data. Read [Android local signing](ANDROID_SIGNING.md) before the first build: a missing signing identity is a build error, and the identity is created once with an explicit command, never during an ordinary build.

There are two Android flavors:

| Flavor | Application ID | Where it ships |
|---|---|---|
| `gitlab` | `io.gitlabmobile.gitlab_mobile` | GitLab releases and the package registry, with the in-app updater |
| `play` | `app.mergeline` | Google Play |

## CI in one paragraph

Pipelines run on GitLab CI (`.gitlab-ci.yml`) on project-locked private runners. Normal pipelines enforce the lock, run analysis and unit/widget tests in both the default and AI-on lanes (`flutter_checks` and `flutter_ai_checks`), capture Flutter-rendered synthetic-data screenshots, generate and check the Android/iOS templates, then build the `gitlab`-flavor Android APK (release on protected refs `main` and `v*` tags, debug elsewhere). Docs-only merge requests skip the Flutter, native and Android jobs. Only successful `main` pipelines publish commit-addressed preview packages, using `CI_JOB_TOKEN`. Everything else, including release flags, runner tags and the public API smoke schedule, is in [CI](CI.md).

## Signing lanes

- **Local builds:** the stable development signer in [Android local signing](ANDROID_SIGNING.md).
- **`main` and `v*` tag pipelines:** release builds of the `gitlab` flavor, signed by a separate stable CI identity held in a protected CI variable ([CI › Android signing lanes](CI.md#android-signing-lanes)). The README publishes its certificate SHA-256 so a download can be verified.
- **Merge-request pipelines:** debug builds signed with an ephemeral key that is discarded with the job.
- **Google Play:** built locally from the release tree and signed with the Play upload key.

Never commit, print or paste a keystore, its properties file or a password. Evidence records the public certificate SHA-256 only.

## Screenshots and the launcher icon

- `flutter_checks` job artifacts hold `ci-output/screenshots/`. They are real Flutter host-rendered screens with synthetic data, not an Android/iOS device run and not a design mock-up. Local runs on macOS lack the CJK font CI uses, so local screenshots are not evidence.
- The README and store media in [`media/`](media/) are taken in Demo mode with sample data.
- `assets/icon/*.png` are rendered from the vector design in `tool/render_icon.py` (`python3 tool/render_icon.py --chromium <chromium or headless_shell>`). `tool/bootstrap.py` and `ci/build_android.sh` turn them into platform icon sets with `flutter_launcher_icons`. Edit the script, not the PNGs.

## Smoke tools against real GitLab

Both use the production `GitLabApi` client.

```sh
fvm dart run tool/public_smoke.dart   # anonymous public reads against gitlab.com; no token, zero writes
python3 tool/run_live_smoke.py        # prompts for a PAT without echo; one isolated private sandbox project, cleaned up afterwards
```

- `tool/live_smoke.dart` validates the expected account, performs read-after-write checks and cleans up only its own synthetic project. Credentials are read from a runtime file. Never commit a PAT, pass one on a command line or use a Dart compile-time define for one.
- The `live_crud_smoke` CI job runs only in an explicit API-triggered pipeline with `LIVE_SMOKE=1`, with the credential supplied through a mechanism approved for that environment. The normal APK never includes a test PAT.
- `public_api_smoke` runs only in a `PUBLIC_SMOKE=1` pipeline (the daily schedule, the API or **Run pipeline**). gitlab.com rate-limits anonymous reads per IP, so run it once on a release commit, never in a retry loop.
- The last recorded live CRUD run (2026-09-21/22, **33 PASS / 1 FAIL**; the failure was shared-runner quota, not a client defect) is in the [v0.3 ledger](V0_3_VERIFICATION.md). For AI writes, the sandbox runner (`tool/run_mr7_sandbox.py`, [MR7 sandbox](MR7_SANDBOX.md)) and the emulator walkthroughs are recorded in [Plan and status](PLAN_STATUS.md).

## Evidence vocabulary

Synthetic tests, public live reads, authenticated checks, emulator runs and physical-device runs are different kinds of evidence and are reported separately. Anything that was not executed is **NOT_RUN**, never inferred as passing. Do not hard-code a test count anywhere; CI reads it from the JUnit report. The ledgers are listed in the [documentation index](README.md#verification-evidence).

## Cutting a release

1. Every green `main` pipeline builds the AI-on `gitlab` release APK, and `publish_preview` uploads it to the package registry.
2. A release is a `v*` tag on that commit plus a GitLab release that links the package's APK, `build-metadata.json` and `SHA256SUMS`. Release notes are written in Traditional Chinese.
3. Add the release to [CHANGELOG.md](../CHANGELOG.md), update [Plan and status](PLAN_STATUS.md) and record the APK in the [release inventory](ANDROID_RELEASE_INVENTORY.json).
4. After merging, fast-forward the GitHub mirror.

## Historical notes

- The original 105-operation design and acceptance plan was a separate handoff artifact (not in this repository). It is a **target specification**, not proof that every operation was implemented or verified. Current working designs live in [`plans/`](plans/) and are tracked in [Plan and status](PLAN_STATUS.md).
- Earlier G0/R1 documents and package manifests are historical handoffs. [Plan and status](PLAN_STATUS.md), the Git history, CI results and the verification ledgers supersede their status statements. The v0.4.0 milestone plan is kept in [history/](history/V0_4_MILESTONE_PLAN.md).
- The project-list failure that started the pagination work: a real GitLab `Link` header expands omitted `false` defaults. The parser validates the immutable scope, preserves the caller's query and extracts only a safe pagination cursor, so valid first-page data is no longer rejected (`lib/core/pagination.dart`).
