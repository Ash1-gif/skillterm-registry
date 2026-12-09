# Stripe CLI Command Reference

All commands and flags here come from the official reference at https://docs.stripe.com/cli. For anything not listed, run `stripe <command> --help`.

## Contents

- [Installation and upgrade](#installation-and-upgrade)
- [Global flags](#global-flags)
- [Auth: login, login list, switch, reauth, logout](#authentication-commands)
- [sandbox](#sandbox)
- [config](#config)
- [Resource commands](#resource-commands)
- [get / post / delete](#get--post--delete)
- [listen](#listen)
- [trigger](#trigger)
- [events resend](#events-resend)
- [fixtures](#fixtures)
- [logs tail](#logs-tail)
- [open](#open)
- [docs](#docs)
- [agent setup](#agent-setup)
- [completion](#completion)
- [version](#version)
- [plugins (pay)](#plugins)

---

## Installation and upgrade

| Method | Install | Upgrade |
|--------|---------|---------|
| Script (macOS/Linux) | `curl -fsSL https://cli.stripe.com/install.sh \| sh` | automatic, same major version |
| Script (Windows PowerShell) | `irm https://cli.stripe.com/install.ps1 \| iex` | automatic |
| npm (Node 18+) | `npm install -g @stripe/cli` | `npm i -g @stripe/cli@latest` |
| Homebrew | `brew install stripe` | `brew upgrade stripe` |
| WinGet | `winget install Stripe.StripeCLI` | `winget upgrade Stripe.StripeCLI` |
| Scoop | `scoop bucket add stripe https://github.com/stripe/scoop-stripe-cli.git` then `scoop install stripe` | `scoop update stripe` |
| Docker | `docker run --rm -it stripe/stripe-cli version` | `docker pull stripe/stripe-cli:latest` |

Debian/Ubuntu (apt):

```bash
curl -s https://packages.stripe.dev/api/security/keypair/stripe-cli-gpg/public | gpg --dearmor | sudo tee /usr/share/keyrings/stripe.gpg > /dev/null
echo "deb [signed-by=/usr/share/keyrings/stripe.gpg] https://packages.stripe.dev/stripe-cli-debian-local stable main" | sudo tee -a /etc/apt/sources.list.d/stripe.list
sudo apt update
sudo apt install stripe
# upgrade:
sudo apt update && sudo apt upgrade stripe
```

RHEL/Fedora/CentOS (yum/dnf):

```bash
echo -e "[Stripe]\nname=stripe\nbaseurl=https://packages.stripe.dev/stripe-cli-rpm-local/\nenabled=1\ngpgcheck=0" | sudo tee -a /etc/yum.repos.d/stripe.repo
sudo yum install stripe
# upgrade:
yum update stripe
```

Manual Windows install: unzip `stripe_X.X.X_windows_x86_64.zip` and add the folder containing `stripe.exe` to `Path`.

Auto-update applies only to script installs. Turn it off with `STRIPE_NO_AUTO_UPDATE=1` or `auto_update = false` in `~/.config/stripe/config.toml`.

**Uninstall:**
1. Run `stripe logout --all`.
2. Delete `~/.config/stripe`. On Windows, delete `%USERPROFILE%\.config\stripe`. If `XDG_CONFIG_HOME` is set, delete `$XDG_CONFIG_HOME/stripe`.
3. Remove the binary with the same method you used to install it.

---

## Global flags

Syntax: `stripe {command} <arguments> [flags]`

| Flag | Description |
|------|-------------|
| `--api-key <stripe_api_key>` | Use the account tied to this secret key |
| `--color <on\|off\|auto>` | Color output |
| `--config <config_filepath>` | Config file (default `$HOME/.config/stripe/config.toml`) |
| `--device-name <name>` | Run on behalf of another device |
| `-h, --help` | Help for a command |
| `--log-level <trace\|debug\|info\|warn\|error>` | Default `info` |
| `-p, --project-name <name>` | Named config profile (default `"default"`) |
| `-v, --version` | Print the version. Use it with no other flags or arguments |

---

## Authentication commands

### `stripe login`

Starts a browser login. The CLI shows a pairing code and opens the Dashboard, where you confirm it and choose accounts, sandboxes and live-mode access. Credentials go into the OS secure credential store when one is available, and the session refreshes automatically. If you're already authenticated, the current session is kept.

| Flag | Description |
|------|-------------|
| `-i, --interactive` | Enter an API key by hand, for when no browser is available |
| `--non-interactive` | Print `browser_url`, `verification_code` and `next_step` as JSON, then exit. Turns on automatically when stdin isn't a terminal |
| `--complete=<poll-url>` | Poll the URL from `next_step` until access is approved, then save the credentials |
| `--new-session` | Revoke the current auth and start a new session |

```bash
stripe login
stripe login --non-interactive
stripe login --complete 'https://...'
stripe login --interactive
```

### `stripe login list`

Lists the accounts and sandboxes authorized for this session, shows which modes are available, and marks the active one.

### `stripe switch [account_id]`

Selects the account or sandbox that later commands use. With no ID you get an interactive picker. With an ID, a sandbox is selected unless you add `--live`.

| Flag | Description |
|------|-------------|
| `--live` | Select live mode for the given account |

### `stripe reauth`

Opens the Dashboard so you can change permissions or authorize more accounts or sandboxes. If the session has expired or been revoked, use `stripe login` instead.

### `stripe logout`

Revokes the session and clears local credentials and context.

| Flag | Description |
|------|-------------|
| `-a, --all` | Clear credentials for every project profile (legacy API-key profiles) |

---

## sandbox

`stripe sandbox <command> [flags]`

- `create`: provisions a new sandbox with test API keys and saves them to the current CLI profile. It runs a proof-of-work check first. If you aren't logged in, it creates a temporary claimable sandbox (expires in 7 days). If you're logged in with a live account selected, `sandbox create <name>` creates a sandbox under that account. By default that sandbox copies the live account's settings and data; the docs say to pass `--create-blank` and `--country` for a blank one. If the CLI is using an API key, it opens the Dashboard's sandbox management page instead.
- `claim`: opens the claim URL for the active temporary sandbox. After claiming, run `stripe login` to get permanent keys.

`sandbox create` flags:

| Flag | Description |
|------|-------------|
| `--email <address>` | Pre-fills registration at claim time. Required unless you pass `--from-git`. Can't be combined with `--from-git` |
| `--from-git` | Take email and name from `git config user.email` / `user.name` |
| `--full-name <name>` | Optional full name |
| `--non-interactive` | Print output without waiting for input |

`sandbox claim` flags: `--non-interactive` prints the claim URL.

Example output of `create`: JSON containing `secret_key` (`rkcs_test_...`), `publishable_key`, `claim_url`, `account_id` and `expires_at`.

---

## config

`stripe config [flags]`. Accepts `--project-name` for per-project settings.

| Flag | Description |
|------|-------------|
| `-e, --edit` | Open the config file in your editor |
| `--list` | List all options, including defaults |
| `--set <option> <value>` | Set an option |
| `--unset <option>` | Remove an option |

Known keys: `color`, `auto_update`. Per profile: `device_name`, `test_mode_api_key`, `live_mode_api_key`, `test_mode_publishable_key`, `live_mode_publishable_key`.

```bash
stripe config --set test_mode_api_key sk_test_123
stripe -p myproject config --list
```

---

## Resource commands

`stripe <resource> <operation> [id] [--param=value ...] [-d key=value ...]`

- `stripe resources` lists every resource.
- `stripe <resource> --help` lists its operations (for example `create`, `retrieve`, `update`, `list`, `delete`, plus resource-specific actions).
- `--param=value` attaches an API parameter.
- `-d, --data <value>` adds extra data and supports nested values (`nested[param]=value`).
- Every resource command accepts `--live`.

```bash
stripe customers create --email=billing@example.com --name="Jenny Rosen" --description="My First Test Customer"
stripe customers update cus_9s6XKzkNRiz8i3 -d "metadata[key]=value"
stripe customers retrieve cus_9s6XKzkNRiz8i3
```

---

## get / post / delete

```
stripe get <id | path> [flags]
stripe post <path> [flags]
stripe delete <path> [flags]
```

Shared flags:

| Flag | Description |
|------|-------------|
| `-c, --confirm` | Skip the confirmation prompt |
| `--dark-style` | Darker color scheme for light terminals |
| `-d, --data <value>` | Request data. Repeatable; supports `nested[param]=value` |
| `-e, --expand <value>` | Expand response attributes inline |
| `-i, --idempotency <key>` | Idempotency key (blocks replays for 24h) |
| `--live` | Live request (default is sandbox) |
| `-s, --show-headers` | Show response HTTP headers |
| `--stripe-account <account_id>` | Act as a connected account |
| `-v, --stripe-version <version>` | API version for this request |

Flags only on `get`:

| Flag | Description |
|------|-------------|
| `-l, --limit <number>` | 1-100, default 10 |
| `-a, --starting-after <object_id>` | Next page cursor |
| `-b, --ending-before <object_id>` | Previous page cursor |

```bash
stripe get ch_1OKcnt2eZvKYlo2C99k9lfXl
stripe get /v1/charges --limit 50
stripe post /v1/payment_intents -d amount=2000 -d currency=usd -d "payment_method_types[]=card"
stripe delete /v1/customers/cus_9s6XKzkNRiz8i3          # prompts: Enter 'yes' to confirm
```

---

## listen

`stripe listen [flags]`. Receives webhook events over a direct connection to Stripe, so no Dashboard endpoint is needed. The signing secret stays the same across restarts.

| Flag | Description |
|------|-------------|
| `-e, --events <types>` | Comma-separated snapshot (`charge.captured`) and/or thin (`v1.billing.meter.no_meter_found`) types. No `*` wildcard |
| `--all-snapshot` | All snapshot events |
| `--all-thin` | All thin events |
| `--events-from <@self\|@accounts\|all>` | Which accounts to take events from (default `all`) |
| `-f, --forward-to <url>` | Forward events here. Needs `--events`, `--all-snapshot` or `--all-thin`. One URL can't take both snapshot and thin events |
| `-H, --headers <values>` | Custom headers to forward, e.g. `"Key1:Value1, Key2:Value2"` |
| `-c, --forward-connect-to <url>` | URL for connected-account events (defaults to the `--forward-to` URL). Needs an event selector |
| `--connect-headers <values>` | Custom headers for Connect forwarding |
| `-l, --latest` | Use event shapes from the latest API version instead of the account default |
| `--live` | Live mode (default is sandbox) |
| `-a, --load-from-webhooks-api` | Listen for the events your Dashboard/API webhook endpoints are configured for |
| `-j, --print-json` | Print JSON to stdout. Deprecated; the docs say to use `--format json` |
| `--print-secret` | Print the webhook signing secret and exit |
| `--skip-verify` | Skip TLS certificate checks when forwarding to HTTPS |
| `--thin-events <types>` | Deprecated; use `--events` / `--all-thin` |
| `--forward-thin-to <url>` | Deprecated; use `--forward-to` with `--all-thin` / `--events` |
| `--forward-thin-connect-to <url>` | Deprecated; use `--forward-to --events-from @accounts` with a thin selector |

---

## trigger

`stripe trigger <event> [flags]`. Creates real API objects to produce the event, and may emit related events too (for example `payment_intent.created` alongside `payment_intent.succeeded`). Run `stripe trigger --help` for the full event list; see also [webhooks-and-testing.md](webhooks-and-testing.md#supported-trigger-events).

| Flag | Description |
|------|-------------|
| `--stripe-account <account_id>` | Connected account header |
| `--override resource:path=value` | Override a fixture param, e.g. `plan:product.name=overrideName`, `"checkout_session:line_items[0].quantity=10"` |
| `--add resource:path=value` | Add a param, e.g. `payment_intent:customer=cus_123` |
| `--remove resource:path` | Remove a param, e.g. `customer:description` |
| `--skip <step>` | Skip a fixture step, named as in the `Setting up fixture for: <name>` lines |
| `--edit` | Edit the fixture in your IDE before running. Can't be combined with add/remove/override/skip |

---

## events resend

`stripe events resend <event_id> [flags]`. By default the event goes to the CLI's local endpoint, which forwards it to any running `stripe listen` session. Only events from the last 30 days can be resent.

| Flag | Description |
|------|-------------|
| `--account=<account_id>` | The connected account that owns the event. Use this, NOT `--stripe-account` |
| `--webhook-endpoint=<we_id>` | Send to a specific webhook endpoint |
| `-c, --confirm`, `--dark-style`, `-e, --expand`, `-i, --idempotency`, `--live`, `-s, --show-headers`, `--stripe-account`, `-v, --stripe-version` | Same as get/post |

---

## fixtures

`stripe fixtures <filepath> [flags]`. Runs a sequence of API requests from a JSON file. Format details are in [webhooks-and-testing.md](webhooks-and-testing.md#fixtures).

| Flag | Description |
|------|-------------|
| `--override name:path=value` | Override a param |
| `--add name:path=value` | Add a param |
| `--remove name:path` | Remove a param |
| `--skip <name>` | Skip a step |

---

## logs tail

`stripe logs tail [flags]`. Streams sandbox API request logs in real time. When you pass several filters, an entry must match all of them. Within one filter, comma-separated values match any.

| Flag | Values |
|------|--------|
| `--filter-account` | `connect_in`, `connect_out`, `self` |
| `--filter-http-method` | `GET`, `POST`, `DELETE` |
| `--filter-ip-address` | IP addresses |
| `--filter-request-path` | Exact Stripe path, e.g. `/v1/charges` |
| `--filter-request-status` | `SUCCEEDED`, `FAILED` |
| `--filter-source` | `API`, `DASHBOARD` |
| `--filter-status-code` | e.g. `402` |
| `--filter-status-code-type` | `2XX`, `4XX`, `5XX` |
| `--format` | `JSON` |

---

## open

`stripe open <shortcut> [--live] [--list]` opens docs or Dashboard pages. By default it opens the sandbox (`/test/`) version of a Dashboard page.

Shortcuts: `api`, `apiref`, `cliref`, `docs`, `dashboard`, and these `dashboard/*` pages:

- `apikeys`, `atlas`, `balance`, `billing`
- `connect`, `connect/accounts`, `connect/collected-fees`, `connect/transfers`
- `coupons`, `customers`, `developers`, `disputes`, `events`, `invoices`, `logs`
- `orders`, `orders/products`, `payments`, `payouts`
- `radar`, `radar/list`, `radar/reviews`, `radar/rules`
- `settings`, `subscriptions`, `subscriptions/products`, `tax-rates`
- `terminal`, `terminal/hardware_orders`, `terminal/locations`
- `topups`, `transactions`, `webhooks`

---

## docs

`stripe docs <path> [flags]` reads docs.stripe.com pages in the terminal. It also has `api` and `search` subcommands.

| Flag | Description |
|------|-------------|
| `--no-pager` | Write straight to stdout |
| `--non-interactive` | Write to stdout without the interactive browser |

```bash
stripe docs /payments
stripe docs /api/customers --no-pager
```

---

## agent setup

`stripe agent setup [flags]` finds AI coding harnesses (Claude Code, Codex, Cursor, Grok, Kiro, OpenClaw) and installs the Stripe plugin, skills and MCP server for them.

| Flag | Description |
|------|-------------|
| `--client <client>` | One of `claude-code`, `codex`, `cursor`, `grok`, `kiro`, `openclaw` |
| `--force` | Reinstall even if already installed |
| `--json` | Print status and planned actions without changing anything |
| `--status` | Show installed agent tooling |
| `-y, --yes` | No prompts; set up every detected client |

---

## completion

`stripe completion [--shell bash|zsh|fish]` prints shell-specific setup instructions. Not supported on Windows.

## version

`stripe version` prints the version and says whether an update is available. `stripe -v` does the same.

## Plugins

`stripe plugin install pay` installs the `stripe pay` plugin. It sends money to a business identified by its Stripe profile (`@handle` or `profile_...`).

**This moves real money.** Before running it:

1. Run `stripe whoami` to check the active account.
2. Never guess the recipient.
3. Review first with `--format json --dry-run`.
4. Rerun with `-y` only after the user has confirmed.
