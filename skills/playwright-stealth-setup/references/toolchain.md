# CloakBrowser toolchain reference

Facts verified 2026-12-23 against the source, README and changelog of `cloakbrowser` 0.8.1
from PyPI; the keyless `python -m cloakbrowser info --json` output was observed on macOS
arm64 with 0.8.0 on 2026-12-08. Anything version-specific rots — the setup script reads it
live rather than trusting this file.

**Contents:** [What gets installed](#what-gets-installed) ·
[The gate: cloakbrowser info](#the-gate-cloakbrowser-info) ·
[Licence tiers](#licence-tiers-and-what-actually-launches) ·
[macOS specifics](#macos-specifics) ·
[Trust boundary](#trust-boundary-say-this-out-loud) ·
[Pinning and rollback](#pinning-and-rollback) ·
[Troubleshooting](#troubleshooting) · [Cleanup](#cleanup) ·
[Authorized use](#authorized-use)

## What gets installed

| Piece | How | Notes |
| --- | --- | --- |
| `cloakbrowser` wrapper | `pip install -U 'cloakbrowser[geoip]'` | MIT. Pulls `playwright` (0.8.1 allows 1.53 to below 1.66, so do not upgrade Playwright on its own), `httpx`, `cryptography`; `[geoip]` adds `geoip2` + `socksio`. |
| Patched Chromium binary | `python -m cloakbrowser install` (or the first launch) | ~200 MB, cached under `~/.cloakbrowser/`. Not on PyPI — downloaded from the vendor. |
| Licence key (**required** since wrapper 0.7.0) | `python -m cloakbrowser login` in an interactive terminal, or `CLOAKBROWSER_LICENSE_KEY` | A free key takes one e-mail. Saved `0600` under `~/.cloakbrowser/`. Never write it into a file in the repo. |

You do **not** need `playwright install chromium` — CloakBrowser ships its own binary.
On Linux you may still need Playwright's system libraries: `playwright install-deps chromium`.

Python must be **≥ 3.11**: the identity format (`profile.toml`) is read with the
standard-library `tomllib`. Do not install a third-party TOML backport to dodge this —
fix the interpreter.

## The gate: `cloakbrowser info`

`python -m cloakbrowser info --json` is the only honest probe. It reports the binary
that will *actually* launch for this platform and licence, which is not necessarily the
newest one that exists.

```
environment { wrapper, python, os, arch, platform_tag }
binary      { version, tier, path, installed, cache_dir, pinned, ... }   # null/false until a build is cached
launch      { tested, ok, version, error | reason }
license     { tier, valid?, expires?, sessions?, error? }                # tier: your plan, or none | invalid | unknown
geoip       { db_present, path, resolved? }
modules     { playwright, geoip2, aiohttp, websockets }
```

What to know before you build anything on it:

- **It exits 0 even when nothing is installed.** `binary.installed` can be `false` and
  the process still returns 0. Read the JSON, never the exit code.
- **`--quick` skips the launch test** but still validates the licence. Useful for a
  fast probe; it is not evidence that the binary works.
- **The launch test only asks the binary for its version.** It does not contact the licence
  server, so an expired key passes it. `setup_check.py` fails on tier `invalid` or
  `unknown` for that reason.
- **On Windows the launch test is not run** (it would take a licence seat), so
  `setup_check.py` cannot reach `RESULT: ok` there.
- **`--proxy <url>` resolves the exit IP, timezone and locale a launch would apply**, but
  the login has to be inside the URL, on the command line; there is no variable or prompt
  for it (0.8.1). Use the identity skill's `identity.py --preflight`, which reads
  `STEALTH_PROXY_PASSWORD`.
- **There is no patch count in the output.** Report the Chromium version and licence
  tier; the per-tier patch count only exists in the vendor's README table and drifts.

## Licence tiers and what actually launches

The wrapper is MIT. **The binary is not** — it is separately licensed and gated, and
since wrapper 0.7.0 (2026-11-01) **every launch needs a key**. The 0.6 wrapper still
downloads the old keyless build (Chromium 145 on macOS, 146 elsewhere), but nobody updates
it any more. With the sandbox off, do not use it for a profile that holds logins.

- **No key** → nothing. `license.tier` reads `none`, `binary.version` is null, `install`
  and `update` refuse, and a launch raises `CloakBrowserLicenseError` with a signup link
  (in an interactive terminal it shows a menu instead). Observed live on 2026-12-08.
- **Free key** (one e-mail via `cloakbrowser login`, or the signup link a refused launch
  prints) → the latest Stable build, **one concurrent session**. The confirmation link
  is e-mailed; a process still running picks the key up within ten minutes, and the next
  run on the same machine finds it on its own.
- **Paid key** → the same build plus more concurrent sessions.

A session that crashed or was killed gives its seat back by itself: within 4 minutes on a
free key, 15 to 30 on the larger plans. Until then the next launch is refused with "session
limit reached" (exit 76). Two identities open at once are two sessions, so they need a paid
key.

`cloakbrowser login` requires both stdin and stderr to be a terminal; from an agent's
non-interactive shell it prints the usage and exits 2. That is why the setup skill hands
the command to the user. `logout` removes the saved key and drops a pending signup.
Only `cb_…` keys are accepted.

## macOS specifics

- **Gatekeeper.** The binary is ad-hoc signed. The wrapper clears the quarantine flag when
  it installs; if a launch still fails with "app is damaged" or a Gatekeeper prompt, clear
  it with `xattr -cr ~/.cloakbrowser/chromium-*/Chromium.app` —
  `setup_check.py --fix-quarantine` does exactly that, scoped to the wrapper's cache
  directory (`CLOAKBROWSER_CACHE_DIR` if you set it) and nothing else.
- **Native platform.** On macOS the wrapper passes `--fingerprint-platform=macos` and
  runs as a native Mac browser. It claims Windows on Linux and Windows. Leave this alone:
  a Windows claim over Mac font metrics is a seam, not a disguise.
- **Widevine / DRM.** Historically Linux-only; the 156 release notes mention protected
  video on the Windows persona. Do not build a check around DRM playback.

## Trust boundary — say this out loud

This is a third party's closed-source Chromium binary, and the profile it drives will
hold real logins. State all of these to the user; none of them is a reason not to proceed,
and all of them are things they should know.

1. **The binary is unaudited.** Downloads are verified against a pinned Ed25519
   signature on the published checksums before extraction, and releases carry GPG tags
   plus Sigstore attestations — so a compromised mirror cannot swap the file. That
   authenticates the publisher; it does not audit the code.
2. **The Chromium sandbox is off.** `--no-sandbox` is part of the wrapper's default
   stealth args and cannot be removed without `stealth_args=False`, which would disable
   every fingerprint flag and defeat the point. A renderer exploit therefore lands
   directly on the host.
3. **Blast radius.** `user-data/` holds decryptable session cookies and saved
   passwords. Treat the whole identity directory as credential material.
4. **The vendor holds the keys.** Every launch validates a licence against the vendor's
   servers (with retries over several routes); a revoked key or an outage stops your
   browsing, and the vendor sees that you launched.

Practical mitigations, in order of value: use a dedicated identity per account and never
the everyday browser profile; keep the wrapper and binary current (an outdated Chromium
carries known unpatched vulnerabilities, and the sandbox is off); prefer a separate OS
user or machine for high-value accounts; never point this at a profile holding accounts
you cannot afford to lose.

Every vendor pass-rate claim ("passes every bot detection test", "0.9 reCAPTCHA v3") is
unreproduced marketing. Do not repeat it as fact.

## Pinning and rollback

| Goal | How |
| --- | --- |
| Pin a build | `CLOAKBROWSER_VERSION=<build>` (env), or `browser_version=` per launch. **Paid key only**: a free key ignores the pin and gets the latest build |
| Stop automatic updates | `CLOAKBROWSER_AUTO_UPDATE=false` keeps the build you have. It also keeps its known vulnerabilities, with the sandbox off, so not for long |
| Opt into Preview builds | `CLOAKBROWSER_RELEASE_CHANNEL=preview` (macOS falls back to Stable) |
| Skip download, use a local build | `CLOAKBROWSER_BINARY_PATH=/path/to/chrome` |
| Cap GeoIP resolution time | `CLOAKBROWSER_GEOIP_TIMEOUT_SECONDS` (default 20; a failed lookup aborts the launch rather than falling back to the host clock) |
| Roll back the wrapper | `pip install cloakbrowser==<older>` — the binary is chosen by your key, not by the wrapper version (from 0.7 on) |

A version pin overrides the release channel. Pins are never sticky: an unpinned launch
goes back to the latest available build, downloading it when the server has a newer one:
between 2026-11-03 and 2026-12-15 Stable moved three times on macOS and four times on
Linux. A browser upgrade legitimately changes the fingerprint — expect the identity canary
to demand a reviewed re-baseline afterwards.
Since 0.6.0 the wrapper also pins one seed per persistent profile in
`user-data/.cloakbrowser-seed` when no `--fingerprint` is passed; the identity skill
passes its own seed, which the wrapper honours and leaves that file untouched.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `STATUS cloakbrowser_pkg: MISSING` | package absent | `setup_check.py --install` |
| `STATUS cloakbrowser_pkg: FAIL`, "belongs to Homebrew or the operating system" | the interpreter is externally managed (PEP 668) | `python3 -m venv .venv`, then run every script of these skills with `.venv/bin/python` |
| `No module named 'playwright._impl…'` when importing `cloakbrowser` | Playwright is newer than this wrapper supports | `pip install -U 'cloakbrowser[geoip]'`, which brings a matching Playwright |
| `STATUS license: FAIL` | the key expired or was revoked (`invalid`), or the licence server could not be reached (`unknown`) | a new key through `python3 -m cloakbrowser login` in the user's terminal, or fix the connection and re-run |
| `STATUS license: MISSING` | no key saved and none in the environment | the user runs `python3 -m cloakbrowser login` in their terminal, or exports `CLOAKBROWSER_LICENSE_KEY` |
| `STATUS binary: MISSING` while `info` exits 0 | binary never downloaded | `setup_check.py --install` (≈200 MB), once the licence is `OK` |
| `STATUS launch: FAIL` on macOS, "app is damaged" | Gatekeeper quarantine | `setup_check.py --fix-quarantine` |
| `STATUS launch: FAIL` on Linux, missing libs | Playwright system deps absent | `playwright install-deps chromium` |
| `STATUS geoip_extra: WARN` | installed without the extra | `pip install -U 'cloakbrowser[geoip]'` |
| `STATUS python: FAIL` | interpreter older than 3.11 | run under a 3.11+ interpreter; no TOML backport |
| Download stalls or 403s | network or proxy | retry |
| Launch refused, exit 76, "session limit reached" | another session is open, or one crashed minutes ago | close the other browser, or wait 4 minutes (free key) |
| Launch refused, exit 78, "couldn't verify your license" | the browser itself could not reach the licence server; it ignores `HTTP_PROXY` and `HTTPS_PROXY` | on a network that needs a proxy, bind it to the identity, because only the launcher's own proxy is used |
| `license.tier` still `none` after adding a key | key not visible to this process | `cloakbrowser login`, or export `CLOAKBROWSER_LICENSE_KEY` in the same shell |

Never edit the skill's scripts to get past the gate, and never report success from a
`RESULT: fail`. Fix the root cause.

## Cleanup

```bash
python -m cloakbrowser clear-cache   # remove cached binaries only (frees ~200 MB per version)
python -m cloakbrowser logout        # remove the saved licence key and any pending signup
pip uninstall cloakbrowser
```

Identity profiles live in the consuming project under `.stealth/` and are *not* removed
by any of these — delete those directories yourself, and remember they contain live
session credentials.

## Authorized use

This toolchain is for automating properties you own or are authorized to test, and for
lawful, privacy-respecting browsing. Honor Terms of Service and `robots.txt`. Do not use
it for fraud, credential abuse, mass account creation, denial-of-service, or to defeat
access controls you have no right to bypass. Circumventing challenges, authentication,
or paywalls needs its own legal review — it is not a skill-design decision. You are
responsible for how you use it.
