#!/usr/bin/env python3
"""Create or retune one CloakBrowser stealth identity. Opens no browser.

An identity is a directory in the consuming project, all of it gitignored:

    <project>/.stealth/<identity>/
        profile.toml    settings (set them with the flags below, never by hand)
        user-data/      CloakBrowser user_data_dir — cookies, saved logins, localStorage
        baseline.json   canary fingerprint baseline (written by the browsing skill)
        .lock           single-writer guard

Modes:
  --init          create the identity, or retune an existing one in place
  --preflight     ask the wrapper what a launch through --proxy would get: exit IP,
                  timezone and locale. Writes no profile, opens no browser
  --print-args    show the launch kwargs this profile resolves to, then exit
  --self-test     pure logic checks, no browser, no network

Settings are flags, never hand-edits: they substitute values into the commented template
atomically and keep every comment. Omit them all for pure defaults, which are already the
strongest anti-recognition settings.

    identity.py --identity acme-portal --init
    identity.py --preflight --proxy socks5://h:1080 --proxy-user bob
    identity.py --identity eu-shop --init --proxy socks5://h:1080 --timezone Europe/London

The proxy password comes from STEALTH_PROXY_PASSWORD in the environment — never this file,
never a command line where `ps` can read it.

Exit codes: 0 ok, 1 failure, 2 usage.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys

# One implementation, not two. The provisioning logic lives in the browsing skill's
# launch.py because that is what reads profile.toml at launch time; duplicating it here
# would let the two drift and silently disagree about what a profile means.
_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SIBLING = os.path.join(os.path.dirname(_HERE), "playwright-stealth", "scripts")


def _load_core():
    if not os.path.isfile(os.path.join(_SIBLING, "launch.py")):
        raise SystemExit(
            "SETUP-ERROR: this skill needs the 'playwright-stealth' skill installed "
            f"alongside it (looked for {_SIBLING}/launch.py). They ship together — "
            "install both, or reinstall the plugin."
        )
    sys.path.insert(0, _SIBLING)
    import launch

    return launch


def preflight_proxy(core, settings: dict, resolve=None) -> int:
    """Report the exit IP, timezone and locale behind a proxy, before it is bound.

    Same lookup as `cloakbrowser info --proxy <url>`, which takes the login only inside the
    URL, on the command line. Here the password stays in the environment.
    """
    if not settings.get("proxy_server"):
        raise core.PreflightError("--preflight needs --proxy scheme://host:port")
    kwargs, notes = core.derive({"identity": {"seed": 1}, "network": settings})
    for note in notes:
        if "STEALTH_PROXY_PASSWORD" in note:
            print(f"NOTE: {note}", file=sys.stderr)
    if resolve is None:
        try:
            from cloakbrowser import maybe_resolve_geoip as resolve
        except ImportError as exc:
            raise core.PreflightError(
                f"cloakbrowser is not importable ({exc}) — run the playwright-stealth-setup "
                "skill first; this skill installs nothing"
            ) from None
    # With timezone and locale given, the wrapper returns the exit IP or None. Without them it
    # falls back to the address of the proxy host itself, so a dead proxy or a wrong password
    # would still print a plausible answer.
    if resolve(True, kwargs["proxy"], "UTC", "en-US")[2] is None:
        raise core.PreflightError(
            "nothing came back through the proxy — check host, port, user and "
            "STEALTH_PROXY_PASSWORD. Do not bind it"
        )
    timezone, locale, exit_ip = resolve(True, kwargs["proxy"], None, None)
    print(f"STATUS exit_ip: {exit_ip}")
    print(f"STATUS timezone: {timezone}")
    print(f"STATUS locale: {locale}")
    print("RESULT: ok")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--identity", help="identity name = directory under .stealth/")
    ap.add_argument("--root", default=".", help="project root holding .stealth/ (default: cwd)")
    ap.add_argument("--init", action="store_true", help="create the identity, or retune it")
    ap.add_argument(
        "--preflight",
        action="store_true",
        help="resolve the exit IP, timezone and locale behind --proxy; writes no profile",
    )
    ap.add_argument(
        "--print-args", action="store_true", help="print the resolved launch kwargs and exit"
    )
    ap.add_argument("--self-test", action="store_true", help="pure logic checks, no browser")
    # Settings. On an existing identity these retune it in place, keeping the seed.
    ap.add_argument(
        "--proxy",
        metavar="URL",
        help="network.proxy_server (http/https/socks5, CONNECT-only, no login); '' clears it",
    )
    ap.add_argument(
        "--proxy-user",
        metavar="USER",
        help="network.proxy_username; password from STEALTH_PROXY_PASSWORD",
    )
    ap.add_argument("--timezone", metavar="TZ", help="network.timezone, e.g. Europe/London")
    ap.add_argument("--locale", metavar="TAG", help="network.locale, e.g. en-GB")
    ap.add_argument(
        "--human-preset",
        choices=["default", "careful"],
        help="browser.human_preset (template default: careful)",
    )
    ap.add_argument(
        "--storage-quota-mb",
        type=int,
        metavar="MB",
        help="identity.storage_quota_mb; 0 leaves the binary's normalized value",
    )
    args = ap.parse_args()

    core = _load_core()

    if args.self_test:
        # The core owns the logic and its own tests; this asserts the seam between us.
        for name in (
            "init_identity",
            "settings_from_args",
            "preflight_config",
            "derive",
            "apply_settings",
            "printable",
            "PreflightError",
        ):
            assert hasattr(core, name), f"launch.py is missing {name} — the skills have drifted"
        assert core.settings_from_args(args) == {}, "no settings flags must mean pure defaults"
        probe = argparse.Namespace(**{**vars(args), "timezone": "Europe/London"})
        assert core.settings_from_args(probe)["timezone"] == "Europe/London"

        # The preflight hands the wrapper the password from the environment, and a proxy that
        # does not answer is a failure even though the wrapper would guess from its hostname.
        seen: list[dict] = []

        def fake(geoip, proxy, timezone, locale, alive=True):
            seen.append(proxy)
            exit_ip = "203.0.113.7" if alive else None
            return (timezone or "Europe/London", locale or "en-GB", exit_ip)

        bound = {"proxy_server": "http://h:1", "proxy_username": "bob"}
        saved = os.environ.get("STEALTH_PROXY_PASSWORD")
        os.environ["STEALTH_PROXY_PASSWORD"] = "s3cret"  # noqa: S105 - test value
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                assert preflight_proxy(core, bound, fake) == 0
            for settings, answer in (({}, fake), (bound, lambda *a: fake(*a, alive=False))):
                try:
                    preflight_proxy(core, settings, answer)
                except core.PreflightError:
                    continue
                raise AssertionError("a missing or silent proxy must fail the preflight")
        finally:
            os.environ.pop("STEALTH_PROXY_PASSWORD")
            if saved is not None:
                os.environ["STEALTH_PROXY_PASSWORD"] = saved
        assert seen[0]["password"] == "s3cret" and "203.0.113.7" in out.getvalue()  # noqa: S105
        assert "s3cret" not in out.getvalue()
        print("self-test: ok")
        return 0

    if not args.identity and not args.preflight:
        ap.error("--identity is required (or use --preflight / --self-test)")

    try:
        if args.preflight:
            return preflight_proxy(core, core.settings_from_args(args))
        if args.init:
            return core.init_identity(args.identity, args.root, core.settings_from_args(args))

        idir, cfg = core.preflight_config(args.identity, args.root)
        kwargs, notes = core.derive(cfg)
        if args.print_args:
            print(
                json.dumps(
                    {
                        "identity": args.identity,
                        "dir": idir,
                        "launch_persistent_context": core.printable(kwargs),
                        "notes": notes,
                    },
                    indent=2,
                    default=str,
                )
            )
            return 0
        ap.error("nothing to do — pass --init, --preflight or --print-args")
    except core.PreflightError as exc:
        print(f"PREFLIGHT: {exc}", file=sys.stderr)
        print("RESULT: fail")
        return 1
    except Exception as exc:
        print(f"IDENTITY-ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        print("RESULT: fail")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
