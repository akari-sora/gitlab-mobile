# Mergeline

<p align="center">
  <img src="docs/media/feature.jpg" alt="Mergeline — a third-party mobile client for GitLab®" width="640">
</p>

**GitLab®, in your pocket.** Mergeline is a mobile-first client for GitLab.com and self-managed GitLab: issues, merge-request review and merge, CI/CD pipelines and logs, files and an inbox — plus a **bring-your-own-key AI assistant** that explains code and proposes changes, each one confirmed by you.

**English** · [繁體中文](README.zh-TW.md)

[Install](#install) · [Features](#features) · [Requirements](#requirements) · [Privacy and security](#privacy-and-security) · [Build from source](#build-from-source) · [Contributing](#contributing)

> **Home of this project:** https://gitlab.com/aa22396584/gitlab-mobile — issues, merge requests and releases live there. The GitHub repository is a read-only mirror of `main`.

<p align="center">
  <img src="docs/media/demo-ai.gif" alt="The AI assistant explains a file, proposes a comment, and writes it after approval (Demo mode)" width="640">
</p>

## Install

| Channel | Price | Android package | Updates |
|---|---|---|---|
| [Google Play](https://play.google.com/store/apps/details?id=app.mergeline) | US$3.99 | `app.mergeline` | Through Google Play |
| [GitLab releases](https://gitlab.com/aa22396584/gitlab-mobile/-/releases) (APK) | Free | `io.gitlabmobile.gitlab_mobile` | In the app: **Me › App updates** (the download is checked against its SHA-256 before the installer opens) |

- Both channels are built from this repository. They use different package names and signing keys, so one cannot update the other.
- **Try it without an account:** tap **Try the demo** on the sign-in screen. Demo mode runs on built-in sample data.
- **Watch it first:** demo video in [English](https://www.youtube.com/watch?v=ikrNOT5f__I) or [繁體中文](https://www.youtube.com/watch?v=oXaaAxL1h_E).
- iOS is not released yet.

<details>
<summary>Verify a GitLab-channel download</summary>

Every GitLab release links the APK, `SHA256SUMS` and `build-metadata.json` (source commit, version, pipeline, signing certificate).

```sh
sha256sum --ignore-missing -c SHA256SUMS
apksigner verify --print-certs gitlab-mobile-<commit>-release.apk
```

GitLab-channel release APKs are signed by one stable CI identity. Its certificate SHA-256 is:

```text
5bec28281b4c1405f9ee47590c40665a24b0f984fc0d6b8854a3458e8db0a71d
```

A different fingerprint means the file did not come from this project's release pipeline. Details: [CI › Android signing lanes](docs/CI.md#android-signing-lanes). Google Play installs are signed and verified through Google Play.

</details>

## Screenshots

| Your GitLab, at hand | Review code | Approve and merge | CI/CD at a glance |
|---|---|---|---|
| <img src="docs/media/screenshot-1-home.jpg" width="160" alt="Home"> | <img src="docs/media/screenshot-2-review.jpg" width="160" alt="Merge request diff with a discussion"> | <img src="docs/media/screenshot-3-merge.jpg" width="160" alt="Merge request summary with approve and merge"> | <img src="docs/media/screenshot-4-ci.jpg" width="160" alt="Pipeline jobs"> |

| Whole project | AI proposes, you approve | Written, then read back |
|---|---|---|
| <img src="docs/media/screenshot-5-project.jpg" width="160" alt="Project overview"> | <img src="docs/media/screenshot-6-ai-confirm.jpg" width="160" alt="AI confirmation card"> | <img src="docs/media/screenshot-7-ai-done.jpg" width="160" alt="The AI write, confirmed by a read-back"> |

All screenshots and the video show **Demo mode** with sample data.

## Features

- **Work from your phone:** projects, files and Markdown (images, tap-to-load audio and video), issues and work items, merge requests with diffs, inline discussions, approvals and merge, pipelines with jobs and live logs, releases, labels, milestones, snippets, wiki and more.
- **Inbox:** todos, review requests, mentions and assignments, with swipe-to-done.
- **AI assistant (bring your own key):** OpenAI-compatible Chat Completions, OpenAI Responses and Anthropic Messages. The assistant reads the page you are on and, when needed, more of the same project; it can propose any write the app itself can do.
  - Every write shows a **confirmation card** first; high-risk writes need you to type the name; each write is read back.
  - Secrets are masked before anything leaves the device; sensitive files are withheld.
  - Report an AI answer from inside the app (**Report** under the answer).
- **Accounts and privacy:** GitLab.com and HTTPS self-managed instances, several accounts, PAT sign-in, an app lock, encrypted drafts and optional encrypted AI history. No developer server, no analytics, no ads — see the [privacy policy](docs/PRIVACY.md).
- **Offline reading:** an encrypted read cache and offline repository copies.
- **24 languages**, light/dark appearance, dynamic colour and large text.

## Requirements

- **Android 7.0 (API 24) or later.**
- **GitLab 18.11 or later**, on GitLab.com or a self-managed instance reached over HTTPS. Older instances stay readable where possible, but some screens report `unsupported` instead of loading. Work-item comment writes, including AI-assisted writes, need GitLab 18.9+, which the minimum covers. One exception: the work-item development row's closing-merge-requests count needs GitLab 19.4 and shows as unavailable below that.
- **Sign-in:** a personal access token. The `api` scope is needed to create and edit; `read_api` is enough for read-only use. Project roles and instance policies still apply.
- **Self-managed behind a company CA or a self-signed certificate:** when sign-in is refused for an untrusted certificate, the app offers **Import a CA certificate for this site**. The certificate is trusted for that one instance only, after you confirm its fingerprint.
- **AI assistant (optional):** your own API key for an OpenAI-compatible, OpenAI Responses or Anthropic Messages endpoint. On supported Android phones the built-in on-device model can be used instead; it explains and summarises but does not write.

## Privacy and security

- **No developer server, no analytics, no ads.** The app talks to the GitLab instances you add and, if you set one up, to the AI provider you chose.
- **Credentials** stay in the platform's secure storage. Each API client is bound to one account, refuses unexpected API targets and never follows a redirect with credentials.
- **AI is bring-your-own-key.** Nothing is sent to a provider until you accept that provider's consent screen. Secrets are masked before anything leaves the device, sensitive files are withheld, every write needs your confirmation, and each write is read back.
- **Stored on the device, encrypted:** editor drafts, the read cache, offline repository copies you save, and AI history if you turn it on. Signing out clears the account's cache.

Read the full [privacy policy](docs/PRIVACY.md) and the [security notes](SECURITY.md), which also say how to report a vulnerability.

## What Mergeline is not

- Not an official GitLab app. See [Notices](#notices).
- Not a WebView wrapper: the screens are Flutter, talking to the GitLab REST and GraphQL APIs.
- Not a hosted service: there is no Mergeline account and no backend between you and your GitLab.
- Not a bundled AI subscription: the cloud assistant uses the key and provider you bring.

## Build from source

Flutter is pinned to **3.47.2** (Dart 3.13.2) through `.fvmrc`, and `pubspec.lock` is committed and enforced.

```sh
fvm flutter pub get --enforce-lockfile
fvm flutter analyze --no-pub
fvm flutter test --no-pub
python3 tool/bootstrap.py --flutter .fvm/flutter_sdk/bin/flutter   # generates android/ and ios/, which are not committed
fvm flutter build apk --debug --flavor gitlab
```

An Android build also needs the local signing identity described in [Android local signing](docs/ANDROID_SIGNING.md). The [development guide](docs/DEVELOPMENT.md) covers the full setup, the Python-side checks, CI, screenshots, the launcher icon and the live smoke tools.

## Documentation

- [Changelog](CHANGELOG.md): what changed in each release.
- [Plan and status](docs/PLAN_STATUS.md): what is being built, in what order, and where each piece stands.
- [Architecture overview](docs/ARCHITECTURE.md): a one-page map of the code.
- [Development guide](docs/DEVELOPMENT.md): build, test, CI and release mechanics.
- [Documentation index](docs/README.md): everything else, including privacy, store listing, signing, verification ledgers and audits.

## Contributing

Bug reports, feature requests and merge requests are welcome on [GitLab](https://gitlab.com/aa22396584/gitlab-mobile). Start with [CONTRIBUTING.md](CONTRIBUTING.md). Please report security problems privately, as [SECURITY.md](SECURITY.md) describes, not in a public issue.

## Support

If this project saved you some time, you can [buy me a coffee](https://buymeacoffee.com/iml1s).

## License

GNU Affero General Public License v3.0 (AGPL-3.0). Copyright (C) 2026 ImL1s. See [LICENSE](LICENSE).

## Notices

Mergeline is independent third-party software. It is not affiliated, endorsed, sponsored, or approved with or by GitLab Inc.

GITLAB is a trademark of GitLab Inc. in the United States and other countries and regions.
