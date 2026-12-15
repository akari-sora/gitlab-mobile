# Security

Mergeline has not had an independent security audit. This page says how to report a problem and what the app does to protect credentials and repository content.

## Reporting a vulnerability

Please do not open a public issue or merge request for a security problem.

1. Open a **confidential issue** in the canonical project: [new issue](https://gitlab.com/aa22396584/gitlab-mobile/-/issues/new), and tick **"This issue is confidential"** before saving. A confidential issue is visible only to you and the project's members.
2. Say which build you use (version and channel, shown under Me), the device and Android version, the GitLab version if it matters, and the steps to reproduce.
3. Never include a real token, private source, private logs, signing keys or account dumps, in a confidential issue either. Use synthetic values.

This is a one-person project: there is no monitored security inbox and no guaranteed response time. Reports are read and answered on a best-effort basis, and a fix ships in the next release on both channels.

## Supported versions

Only the latest release on each channel (Google Play and GitLab releases) receives fixes. Update before reporting, if you can.

## Scope

- **In scope:** the app in this repository, the on-device AI plugin under `packages/`, and the build, release and CI tooling under `tool/` and `ci/`.
- **Out of scope:** GitLab itself (report to GitLab), the AI provider you configured, Google Play, and problems that need a rooted or already compromised device.

## How the app protects data

Credentials are stored through the platform secure-storage plugin. Repository-derived persistence is limited to encrypted editor drafts, recent-project IDs and names, transient artifact/attachment/media caches, the AES-256-GCM read cache (`read_cache/`, including verified terminal-job log tails), explicitly saved encrypted offline repository snapshots (`offline_repo/`), and opt-in encrypted AI chat history and write journal (`ai_history/`, `ai_write_journal/`); see [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md). An API client belongs to one immutable account session, rejects unexpected API targets, and does not follow credential-bearing redirects.

A self-hosted GitLab behind a company CA or a self-signed certificate can be trusted per instance (#60). After a sign-in fails with an untrusted certificate, the user picks the CA certificate (PEM or DER, at most 64 KiB, no private key) and confirms its SHA-256 fingerprint; it is kept in secure storage under `instance_ca.v1.<base64url(instance)>`. Only the GitLab clients of that instance trust it, as the platform's default roots plus that certificate (`SecurityContext(withTrustedRoots: true)`), and an artifact download's redirect only when it stays on the instance's host; other instances, external images, AI providers and the update check keep the default roots, nothing is added to the system or process trust store, and no certificate check is ever bypassed. GitLab.com and its subdomains never take a CA: a refused certificate there is reported as possible interception. No import is offered for a server certificate that has expired or is not yet valid, a CA that does not fix the sign-in is rolled back, and replacing a stored CA shows a warning with the current fingerprint. Android user-installed CAs and `network_security_config` do not apply to `dart:io`, which is why the app keeps its own per-instance list. The CA is removed with the last account of its instance, from 我的 › 帳號, or by the start-up sweep when no account of its instance remains. Check the fingerprint with the instance's administrator: a CA trusted here can vouch for any certificate presented by that instance's host.

Android runner generation disables cleartext HTTP and backup, and installs backup/data-extraction exclusions. iOS runner generation adds keychain entitlements. These configurations still require verification on actual supported devices and backup/restore flows.

## Build and delivery

CI builds use synthetic API fixtures. Preview delivery uses GitLab's short-lived CI_JOB_TOKEN; personal tokens are not embedded in the repository, build, or delivery scripts. Protected-ref CI pipelines build a `gitlab`-flavor release APK signed with the stable CI preview identity (merge-request pipelines use a discarded ephemeral debug key), while the Google Play build is signed locally with the Play upload key; see [docs/ANDROID_SIGNING.md](docs/ANDROID_SIGNING.md) and [docs/CI.md](docs/CI.md).

A GitLab-channel download can be checked against the published `SHA256SUMS` and the CI signing certificate; the README's Install section gives the fingerprint and the commands.
