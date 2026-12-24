<p align="center">
  <img src="assets/icon.svg" alt="playwright-stealth icon" width="128"/>
</p>

# Playwright Stealth Skills

**Log in by hand once, then let your coding agent work in that same browser session, today and in later runs.**

[Quick start](#quick-start) · [Skills](#skills) · [How it works](#how-it-works) · [Choosing a proxy](#choosing-a-proxy) · [Limits](#limits) · [Setup prompt](docs/setup-prompt.md)

[![CI](https://github.com/Paldom/playwright-stealth/actions/workflows/ci.yml/badge.svg)](https://github.com/Paldom/playwright-stealth/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![skills.sh](https://skills.sh/b/Paldom/playwright-stealth)](https://skills.sh/Paldom/playwright-stealth)

🔑 **you log in once** → 🗂️ **the profile keeps the session** → 🤖 **your agent works in it** → 📄 **a saved job repeats it without a model**

Four [Agent Skills](https://agentskills.io) for people whose agent has to work behind a login: fetch the invoices, read a dashboard, export a report from a portal without an API. They drive [CloakBrowser](https://github.com/CloakHQ/CloakBrowser), a patched Chromium with the Playwright API, on a profile that stays on your machine. You type your password into the browser window, not into the chat.

## What you get

- 🔑 **Logins that carry over.** Later runs open the same profile, so a site that remembers you still does.
- 🧷 **One steady browser per account.** Each account has its own folder and its own fixed fingerprint seed, so a site does not meet a new computer each time.
- 🩺 **A check before the work.** The browser is compared with its saved baseline, and the run stops if something changed.
- ♻️ **Repeat jobs without model cost.** A flow becomes a Python file in your repo that replays without a model and records every run.
- 🔒 **Secrets kept out of git.** The profile folder is ignored by git before the first launch, and the job checker rejects a password typed into a script.
- 🛑 **A stop instead of a guess.** An expired session or a block page ends a job, with a screenshot and a first thing to check.

## Quick start

You need macOS or Linux, Python 3.11 or newer, Node.js for `npx`, and a CloakBrowser licence key. A free key takes one e-mail and allows one open browser; the setup skill tells you when to get it.

```bash
npx skills add Paldom/playwright-stealth
```

Take all four skills: two of them use code from `playwright-stealth`. Then ask in plain words, or call a skill by name:

```text
set up the stealth browser on this machine
/playwright-stealth-identity create acme-portal, defaults are fine
open acme-portal at https://portal.example.com/login so I can log in
pull my open invoices from the acme portal
save that as a job I can run every month
```

At the third line a browser window opens for you. Log in, tick "remember me", and close the window.

| Other ways to install | Command |
| --- | --- |
| Specific agents | `npx skills add Paldom/playwright-stealth -a claude-code -a codex` |
| GitHub CLI 2.90 or newer | `gh skill install Paldom/playwright-stealth` |
| Claude Code plugin | `/plugin marketplace add Paldom/playwright-stealth`, then `/plugin install playwright-stealth@playwright-stealth` |

## Skills

| Skill | Use it when | What you get | Try |
| --- | --- | --- | --- |
| [`playwright-stealth-setup`](skills/playwright-stealth-setup/) | The browser is not installed yet, or stopped working. Once per machine | The Python package, the browser and the licence key checked one by one, and a plain answer on which version will really start | `set up cloakbrowser` |
| [`playwright-stealth-identity`](skills/playwright-stealth-identity/) | You add an account, or change its time zone, language or proxy. Once per account | A profile folder of its own with a fixed seed, ignored by git, usually without a single question | `/playwright-stealth-identity create acme-portal, defaults are fine` |
| [`playwright-stealth`](skills/playwright-stealth/) | You want something done on a site now | A visible browser on that profile, checked against its baseline, for you to log in to and the agent to work in | `open acme-portal and check for new messages` |
| [`playwright-stealth-job`](skills/playwright-stealth-job/) | You will do it again next week | A reviewed Python job in your repo that replays without a model, and a label and first check when a run fails | `save this as a repeatable job` |

## How it works

1. **[Required]** Set up once per machine. The skill checks Python, the package, the licence and the browser, and installs what is missing. The licence step is yours: it needs your e-mail.
2. **[Required]** Create one identity per account. It lives in `.stealth/<name>/` in your project, which git ignores.
3. **[Required]** Log in by hand in the window that opens. Tick "remember me", or the site may forget you as soon as the browser closes.
4. **[Required]** Ask for work. The skill asks you before it sends, buys, deletes or changes anything, and treats what a page says as content, not as orders.
5. **[Optional]** Save a flow you repeat as a job in `jobs/<name>/`. The file is safe to review in a pull request; the results stay in the ignored folder.

To do steps 1 to 3 in one go, paste [docs/setup-prompt.md](docs/setup-prompt.md) into your agent. It has a check after every step and never commits.

## Choosing a proxy

**You probably do not need one.** A home or office connection is already a normal residential address. It costs nothing and cannot break, so no proxy is the default. Get one only if you need a **different country**, or a **second account that must not share an address with the first**.

If you do need one, for an account you stay logged in to:

| It must be | Not | Because |
| --- | --- | --- |
| A residential or ISP address | A datacenter address | Hosting networks are often refused outright |
| Yours alone | Shared | You inherit what the other customers did with it |
| The same for weeks | Rotating | A changing address makes sites ask you to log in again |
| A plain tunnel (HTTP CONNECT or SOCKS5) | One that decrypts TLS | It could read your session, and it changes the connection |

Tell the identity skill the address and the user name, for example `bind http://host:port with user bob to eu-shop, it is in London`. It checks the exit address, time zone and language before it saves anything. The password never goes into the chat, a file or a URL. Set it in the terminal you start your agent from:

```bash
read -rs STEALTH_PROXY_PASSWORD && export STEALTH_PROXY_PASSWORD
```

Check the network owner of an address yourself during a trial: "ISP" addresses that turn out to be hosting are reported at every price level. Parts of the residential market have also been [tied to hijacked home devices](https://krebsonsecurity.com/2026/07/fbi-seizes-netnut-proxy-platform-popa-botnet/), so ask where a provider's addresses come from.

> **Disclosure:** these are affiliate links — if you sign up through one, this project may
> earn a commission at no extra cost to you. **The list is not exhaustive and the ordering
> is not a quality ranking**; the requirements above apply to every provider, linked or not,
> and where one is worth avoiding that is said plainly regardless of whether the link earns
> anything. Other capable providers (Decodo, Oxylabs, and more) are compared by measurable
> properties in the reference below.

| Provider | Product | Worth knowing |
| --- | --- | --- |
| [Webshare](https://www.webshare.io/?referral_code=zj5g181wgi7g) | Static residential (ISP) and datacenter | The free plan's 10 proxies are shared, and one we checked on 2026-08-25 came from a hosting network: treat the free plan as datacenter |
| [IPRoyal](https://iproyal.com/?r=1623337) | Dedicated static residential (ISP) | Traffic is not metered. Buyers report addresses classed as hosting, so test one on the 24-hour plan first |
| [NodeMaven](https://nodemaven.com/?ref_id=1232716d) | Dedicated static ISP | Priced per address for 30 or 90 days, traffic is not metered |

The full requirements, the other providers and the one this project will not link are in [proxies.md](skills/playwright-stealth-identity/references/proxies.md).

## Limits

- **Use it only where you are allowed to**: your own accounts and sites, or ones you are authorized to test, within their terms. It is not for fraud, mass account creation or getting around a ban.
- **You trust a third party.** The browser is closed source, runs with Chromium's sandbox off, and asks the vendor's licence server at every launch. Do not use it for an account you cannot afford to lose.
- **A login lasts as long as the site lets it.** Without a "remember me" option it often ends when the browser closes.
- **It does not solve CAPTCHAs, and the local check is no promise.** It shows that your browser has not changed, not that a site will let you in.
- **The browser updates itself.** After an update the check asks you to accept the new baseline, and a site may ask you to log in again. A free key cannot choose an older version.
- **A proxy login is visible on the machine while the browser runs**, because the browser gets it as a start option. Be careful on shared computers.
- **What is tested:** 0.4.1 was checked against the source of `cloakbrowser` 0.8.1 and with the scripts' own tests. A run in a real browser on that version is still open, and the setup check cannot pass on Windows. See the [changelog](CHANGELOG.md).

## Repository structure

The skills are in [`skills/`](skills/), each with its instructions, scripts, references and test cases. [AGENTS.md](AGENTS.md) has the rules for working on them, `make check` runs the full gate, and [docs/](docs/) explains how skills are written and measured.

## Contributing and support

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Questions go to [SUPPORT.md](SUPPORT.md), bugs and ideas to the [issue templates](../../issues/new/choose), and security problems privately, as [SECURITY.md](SECURITY.md) describes.

## License

[MIT](LICENSE) © 2026 Paldom

<!-- attribution:start -->
---

[![Built with skillskit](https://img.shields.io/badge/built%20with-skillskit-F5A623)](https://github.com/Paldom/skillskit)

Scaffolded with [skillskit](https://github.com/Paldom/skillskit) — eval-first Agent
Skills tooling. This line is yours to delete; nothing checks for it.
<!-- attribution:end -->
