---
name: playwright-stealth-setup
description: Installs and verifies the CloakBrowser stealth-Chromium toolchain — pip package, ~200 MB patched binary, licence key, macOS unquarantine. Use to install or get the stealth browsing environment ready, or when it is missing or broken — 'set up cloakbrowser', 'cloakbrowser install failed'. Not for installing plain Playwright or Chrome, creating an identity or profile, or launching a session.
license: MIT
---

# playwright-stealth-setup

Get the [CloakBrowser](https://github.com/CloakHQ/CloakBrowser) stealth-browsing
toolchain installed and verified on this machine, idempotently: probe what is present,
then install only what is missing. CloakBrowser is a Chromium fork with fingerprint
patches applied at the C++ source level, driven through Playwright — you install a pip
wrapper, then download its patched browser binary separately.

**Authorized use only.** This toolchain is for automating properties you own or are
authorized to test, and for lawful, privacy-respecting browsing. Respect Terms of
Service and `robots.txt`; no fraud, credential abuse, mass account creation, or evading
access controls you have no right to bypass. Full policy in
[references/toolchain.md](references/toolchain.md).

## When to use / when NOT to use

Use when the environment is missing or broken: `cloakbrowser` not importable, the binary
not downloaded, a failing launch test, macOS refusing to open the app, a licence key to
add, or "get the stealth env ready". **Not** for running a browsing task, creating an
identity, or resuming a session — that is the `playwright-stealth` skill, which installs
nothing.

## Workflow

Run everything through the bundled script. It is the deterministic gate.

1. **Probe first — no changes.** See what already exists before touching anything:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/setup_check.py"
   ```
   Read the `STATUS <component>: OK|MISSING|WARN|FAIL|SKIP` lines and the final
   `RESULT:`. `python`, `cloakbrowser_pkg`, `license`, `binary` and `launch` are
   **required**; `geoip_extra` is advisory and never fails the run. `--json` prints only
   JSON on stdout. `--quick` gives a fast component list (it still checks the licence) but
   **can never return `RESULT: ok`** — it skips the launch test, and an unexecuted binary
   is not a verified install. Use the plain form for the gate.

2. **Licence key — required, and the user's step.** Since wrapper 0.7.0 nothing
   downloads or launches without a key; `STATUS license: MISSING` means stop here, and
   `FAIL` means the key is expired or could not be checked. A free
   key takes one e-mail and gets the latest Stable build with one concurrent session.
   The command needs an interactive terminal (it e-mails a confirmation link), so hand
   it to the user rather than running it yourself:
   ```bash
   python3 -m cloakbrowser login          # free key by e-mail, or paste a paid key
   ```
   Or they export `CLOAKBROWSER_LICENSE_KEY` in the shell. **Never** write the key into
   a file in the repository, and never pass it as a visible command-line argument.
   Re-run step 1 afterwards — `STATUS license` should read `OK`.

3. **Install what is missing.** Only once the licence is `OK` and step 1 still says
   `RESULT: fail`:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/setup_check.py" --install
   ```
   This runs `pip install -U 'cloakbrowser[geoip]'`, then `python -m cloakbrowser
   install` (~200 MB on first run), then clears the macOS Gatekeeper quarantine, then
   re-probes. It skips anything already `OK`, and refuses to download without a valid
   licence. If pip is refused because the Python belongs to Homebrew or the system, make
   a virtual environment and run the scripts of all four skills with its `python`.

4. **Verify and report.** Re-run step 1 and require `RESULT: ok`. Report to the user:
   the wrapper version, the **Chromium version that will actually launch**, and the
   **licence tier** — all read from the live diagnostic, never from documentation.
   **Do not launch a browsing session or create an identity here.**

If a required step fails, read the `FAIL`/`MISSING` detail and fix the root cause using
the troubleshooting table in [references/toolchain.md](references/toolchain.md). Never
edit the script to get past the gate, and never report success from a `RESULT: fail`.

## What "done" looks like

- `setup_check.py` prints `STATUS license: OK tier <tier>`, `STATUS binary: OK chromium
  <version> (licence tier: <tier>)`, `STATUS launch: OK`, and `RESULT: ok` (exit 0).
- You reported the resolved Chromium version and licence tier, and named the trust
  boundary below in one or two sentences.
- No browser session was started and no `.stealth/` identity was created.

## Gotchas

- **`cloakbrowser info` exits 0 even when nothing is installed.** `binary.installed` can
  be `false` on a successful exit. The script reads the JSON, not the exit code — so
  should you if you ever probe by hand.
- **The binary is licence-gated, the wrapper is not.** MIT covers the Python wrapper
  only. From wrapper 0.7.0 on, without a key `license.tier` reads `none`, nothing
  downloads, and a launch from a non-interactive shell raises `CloakBrowserLicenseError`
  with a signup link. A free key (one e-mail) gets the latest Stable build with one
  concurrent session; a paid key adds sessions.
- **Do not go back to a keyless wrapper.** Wrappers before 0.7 still run without a key, on
  an old Chromium that gets no more updates, with the sandbox off. The gate prints
  `STATUS cloakbrowser_pkg: WARN` for one: tell the user and offer the upgrade.
- **The Chromium sandbox is disabled.** `--no-sandbox` is part of the wrapper's default
  stealth args and cannot be removed without `stealth_args=False`, which would turn off
  every fingerprint patch. A renderer exploit therefore lands on the host, so keep the
  binary current and never point it at a profile you cannot afford to lose. Say this to
  the user; do not bury it.
- **"App is damaged" on macOS is the quarantine flag.** The binary is ad-hoc signed. The
  wrapper clears the flag when it installs, after checking the download against a pinned
  Ed25519 signature. If a launch still fails this way, `--fix-quarantine` clears it with
  `xattr -cr`, scoped to the wrapper's cache folder — a file whose publisher was
  authenticated, not an arbitrary download.
- **You do not need `playwright install chromium`.** CloakBrowser downloads its own
  binary. On Linux you may still need `playwright install-deps chromium`.
- **Python ≥ 3.11 is required** because the identity format is read with stdlib
  `tomllib`. Fix the interpreter; do not add a TOML backport.
- **Vendor benchmark claims are marketing.** "Passes every bot detection test" and
  "0.9 reCAPTCHA v3" are unreproduced. Report what the diagnostic says, nothing more.
- **Binaries drift, also by themselves.** An unpinned launch downloads a newer build when
  there is one, and a free key cannot pin. After any upgrade the `playwright-stealth`
  canary reports fingerprint drift against its baseline — that is correct behaviour and
  needs a reviewed re-baseline, not a suppressed check.

## References

- [references/toolchain.md](references/toolchain.md) — install matrix, the
  `cloakbrowser info` JSON contract, licence tiers, macOS Gatekeeper, the full trust
  boundary, version pinning and rollback, troubleshooting, cleanup, authorized use.
