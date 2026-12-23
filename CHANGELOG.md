# Changelog

All notable changes to this repository's skills are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning: [SemVer](https://semver.org) on the plugin manifest
(breaking skill-interface change → major, new skill → minor, fix → patch).

## [Unreleased]

## [0.4.1] - 2026-12-23

### Security
- **The proxy password no longer reaches a command line, a file or a transcript.** The
  README and the identity skill told you to run `cloakbrowser info --proxy
  "http://user:pass@host:port"`. The wrapper has no other way to pass a login to that
  command, so `identity.py --preflight` now does the same lookup and reads
  `STEALTH_PROXY_PASSWORD`. If you ran the old command, change that password: it may be in
  your shell history.
- `--proxy` refuses a URL that contains a login. It used to write it into `profile.toml`.
- `--print-args` shows a proxy password as `***`. It used to print it.
- A browser that fails to start no longer prints the proxy login. The wrapper passes it to
  Chromium as an argument, and the error message quotes all arguments. It is still visible
  in the process list while the browser runs; the documentation now says so.
- The job linter also rejects a password typed with `page.fill(selector, "...")`,
  `page.type(selector, "...")` or `value="..."`. It only looked at locator calls.
- The browsing and job skills now treat what a page says as data, never as instructions, and
  ask before sending, posting, buying, deleting or changing account settings.

### Added
- `identity.py --preflight`: exit address, time zone and language behind a proxy, before it is
  bound. It fails when nothing comes back through the proxy; the wrapper's own command then
  prints values for the proxy host instead.
- The setup check warns about a wrapper older than 0.7, which runs a Chromium that is no
  longer updated.
- One graded test case each for the browsing, identity and job skills.

### Fixed
- **The login window stays open when an agent starts it.** `launch.py` waited for Enter, but
  an agent's shell has no terminal, so the browser closed at once. It now waits until you
  close the window.
- **The setup check no longer passes with an expired licence key**, or when the licence
  server cannot be reached. The launch test only asks the browser for its version.
- `setup_check.py --install` on a fresh machine checks the licence after installing the
  package, before it tries to download the browser. When pip refuses because the Python
  belongs to Homebrew or the system, it says to use a virtual environment.
- The canary reads the browser version after the launch. When the launch itself had updated
  the browser, it blamed the fingerprint seed.
- `job.py --run` reports a missing identity or a failed browser start in one line instead of
  a traceback, and leaves no empty run folder behind.
- `--json` on `setup_check.py` and `canary.py` prints only JSON on stdout.
- The Python examples used `os.environ["CLAUDE_SKILL_DIR"]`, which is not an environment
  variable, so they failed with a `KeyError`.
- `--fix-quarantine` honours `CLOAKBROWSER_CACHE_DIR`.
- The setup prompt loads the browsing skill before it uses that skill's scripts.

### Changed
- **README rewritten**: shorter, with what you get, a skills table and the limits. The proxy
  section is condensed; the affiliate disclosure and links are unchanged.
- **Checked against `cloakbrowser` 0.8.1.** Corrected on the way: `time.sleep()` keeps the page
  running since 0.7.3, but only when called by that name; a free key allows one open browser,
  so two identities at once need a paid key; a free key cannot pin a browser version, and an
  unpinned launch updates the browser by itself; the 0.6 wrapper still runs without a key, on
  an old build; upstream documents the default storage quota as 10 GiB.
- The identity skill names `references/proxies.md`, which it never did, and its provider
  table was read again from the providers' pages. The Brotector link follows the project's
  move.
- **Re-verified against `cloakbrowser` 0.8.0** (wrapper changelog 0.5.11 → 0.8.0 read in
  full; launch options and seed handling checked in the installed source; every script
  self-test green). Nothing the launcher passes was removed: the 0.8.0 `viewport`
  removal does not touch it, `human_preset` still takes `default` or `careful`, and an
  explicit `--fingerprint=<seed>` still wins over the per-profile seed the wrapper has
  pinned in `user-data/.cloakbrowser-seed` since 0.6.0. The seed paragraphs in the
  browsing and identity skills now say so instead of claiming every unseeded launch is a
  new device.
- **Licence key is now a required component of the setup gate.** Since wrapper 0.7.0
  there is no keyless build: `cloakbrowser info` reports `license.tier: none`, an empty
  binary, and `install` refuses with a signup link. `setup_check.py` prints
  `STATUS license: MISSING` with the fix, `--install` no longer attempts a download
  without a key, and the setup skill hands `cloakbrowser login` (free key by e-mail, one
  concurrent session; the command needs an interactive terminal) to the user instead of
  running it. GitHub sign-in and the "free build trails current Chrome" risk are gone
  from the docs; the trust boundary now names the licence server dependency instead.
- **ElementHandle wording corrected.** Element handles are humanized since wrapper
  0.6.0 (per its changelog), so the `query_selector` rule is kept for durability and
  strict mode, not for a humanize bypass; the linter message, the house-rule table and
  both skills' gotchas say so. Strict mode is noted where a job declares an A/B
  alternation.

### Known gap
- The live launch test, canary re-baseline and job smoke test could not be re-run on
  this machine at release time: the binary cannot be downloaded until a licence key is
  confirmed by e-mail. The setup gate reports exactly that.

## [0.4.0] - 2026-09-22

### Added
- **Failure diagnosis for recorded jobs.** A failed replay now captures `failure.json`
  (title, URL, HTTP status of the page it shows, visible text, password-field count,
  visible iframe sources) and prints a `DIAGNOSE:` command. `pagestate.py --run <dir>
  --offline` labels the page from signatures alone; without `--offline`, and only when
  `TYPESAFE_API_KEY` is set and the user agreed, one TypeSafe Jev request over the
  redacted title and text labels the rest: a suspected dead session, consent overlay,
  bot challenge or block, site error, or content with no wall. Every label is a triage
  hint, not a verdict; replay itself still makes no model call. Scope chosen after an
  `/advise-max` consultation (Fable 5.1 and GPT-6 Astra answered; Gemini, Grok and Kimi
  failed on quota or setup): both rejected Jev as a navigation loop for one-off browsing
  and as anything inside replay, and accepted it only as an opt-in, advisory,
  post-failure label. A Codex review of the diff through `acpx` then found 13 issues —
  unredacted titles and links, a redirect that would carry the key, an agent-run send,
  invisible reCAPTCHA frames read as walls, a stale status — all fixed. Reasoning in
  [docs/jev-rationale.md](docs/jev-rationale.md).
- `manifest.json` records `last_status`, the HTTP status of the page showing when the run
  ended, or null when that page had no document response (for example `about:blank`).

### Changed
- `playwright-stealth` gotchas: the geoip/exit-IP paragraph was stated twice; the bullet
  now points at the "Verifying a proxy" section instead of repeating it.

## [0.3.0] - 2026-08-31

### Added
- Adopted the current skillskit gate: executed trigger evals scoring every trigger
  prompt against every skill description (rank-1 routing accuracy 84.1%), a security
  scan over skill content and bundled scripts, ruff lint and format, README-shape
  validation, pre-commit hooks and a write-time lint hook.

### Changed
- Skill descriptions sharpened where the eval gate showed a sibling outranking a
  skill on its own trigger prompts, or a stated non-trigger matching better than any
  trigger. Fixes changed the scope boundary, not just the wording.

### Fixed
- Findings the new lint gate surfaced in this repo's own scripts, fixed at the
  source; where a rule was wrong for a line it is suppressed there with its reason.

## [0.2.0] - 2026-08-26

### Fixed
- **The canary's durable-login signal was false assurance.** Its "marker cookie survived
  the last run" check set its own cookie with an explicit one-year expiry, so it passed by
  construction and was read as proof of a live login. It only ever proved the cookie file
  round-trips, and a profile whose logins had all expired still reported healthy. Renamed
  to "persistent-cookie storage works", with the limit stated in the check's own output.
- **Added the durability warning that was actually missing.** `launch.py` now reports, at
  the end of a live session, any host holding only session-scoped cookies (`expires == -1`)
  — those are signed out the moment the browser closes, however well the profile persists.
  It runs there rather than in the canary because the canary launches its own browser, by
  which point Chromium has already deleted the evidence. Observed in the wild on vendor
  dashboards: the auth cookies were session-scoped while everything that persisted was
  analytics and anti-fraud fingerprinting. The hand-login step now tells the user to tick
  "remember me", which is what makes a site issue a persistent token instead.

### Changed
- **Identity provisioning moved out of `playwright-stealth` into a new
  `playwright-stealth-identity` skill.** The parent's description no longer advertises
  "create a stealth identity" and its body hands off instead of creating; `launch.py`'s
  "no identity" error now names the skill that does. Split chosen by the owner after an
  `/advise-max` consultation in which 3 of 4 flagship models argued against it. The dissent
  and the mitigations are recorded in [docs/skill-split-rationale.md](docs/skill-split-rationale.md);
  the first-browse regression they predicted is mitigated by the hand-off error message
  rather than by auto-creation.
- `references/proxies.md` moved to the identity skill; `references/profile.md` slimmed to
  layout, locking and driving-from-code, with settings and derivation now authoritative in
  the identity skill's `references/identity.md`.
- `launch.py --init` gained typed settings flags (`--proxy`, `--proxy-user`, `--timezone`,
  `--locale`, `--human-preset`, `--storage-quota-mb`) that substitute into the commented
  template atomically, preserving comments and their column alignment, and retune an
  existing identity in place without touching its seed.

### Added
- `playwright-stealth-job` — records a browsing task as a committed Python job at
  `jobs/<identity>/<name>.py` and replays it with no model in the loop. `job.py` owns
  `--new`, `--lint`, `--run`, `--list`. Design settled by an `/advise-max` consultation
  that split 2–2 between a declarative step schema and sealed Python; resolved for Python
  by a verified fact both camps guessed at — CloakBrowser patches the whole `Locator`
  class, so the durable role-based API is also the humanized one. The safety a schema
  would give by construction comes from an AST lint instead: `wait_for_timeout`,
  `query_selector`, JS `scrollTo`/`scrollBy` and credential literals are hard errors, and
  the linter gates every run. `h.pause()` jitters from a per-run seed recorded in the
  manifest, so production replays vary while `--seed` reproduces any past run exactly.
  Failed runs keep a screenshot, DOM and trace; successful ones shed the trace and prune.
- `playwright-stealth-identity` — creates or retunes one identity per account. Interview
  with a defaults-first skip rule: zero questions when the user says defaults, names no
  proxy or geography, or the run is non-interactive. Never volunteers a proxy, because the
  host's own residential IP is the strongest option and offering the choice talks people
  into a worse one.
- `playwright-stealth-setup` — idempotent install and verification of the CloakBrowser
  stealth-Chromium toolchain. Gates on `python -m cloakbrowser info --json` (which exits
  0 even when nothing is installed, so the script reads the JSON), handles the licence
  key, clears the macOS Gatekeeper quarantine, and reports the Chromium version and
  licence tier that will actually launch instead of quoting documentation.
- `playwright-stealth` — create, resume and drive a pinned stealth identity. Each
  identity lives in a gitignored `.stealth/<name>/` holding `profile.toml`, `user-data/`
  and `baseline.json`. `launch.py` owns `--init` (seed roll with collision check,
  `.gitignore` guard), the single-writer lock, and the `profile.toml` derivation;
  `canary.py` writes a fingerprint baseline on the first run and diffs against it after,
  with `--rebaseline` for a reviewed browser upgrade.
- `docs/setup-prompt.md` — paste-ready goal prompt that orders both skills with a
  verifier gate on each.
- Repository scaffolded from the skills template.
