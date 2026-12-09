---
name: stripe
description: |
  Stripe CLI (`stripe`) for building, testing and managing a Stripe integration from the terminal.
  Use it to log in to Stripe or create a keyless sandbox, forward webhooks to localhost
  (`stripe listen --forward-to`), fire test events (`stripe trigger payment_intent.succeeded`),
  resend events, watch API request logs live (`stripe logs tail`), and create, retrieve, update,
  list or delete API objects (`stripe customers create`, `stripe get /v1/charges`, `stripe post`,
  `stripe delete`). It also covers fixtures for seeding test data, config/API keys, switching
  accounts, opening Dashboard pages, and setting up AI agent tooling. Use this skill when the
  user mentions: stripe cli, stripe listen, stripe trigger, webhook signing secret whsec_,
  test webhooks locally, stripe login, stripe sandbox, stripe fixtures, stripe logs tail,
  stripe events resend, STRIPE_API_KEY, Stripe test mode / sandbox data, or stripe agent setup.
metadata:
  version: "1.0.0"
  tool-version: "1.56.0"
  api-version: null
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "<command|resource> [operation] [args] [flags]"
  tags:
    - payments
    - stripe
    - webhooks
    - saas-cli
---

# Stripe CLI

The `stripe` command line tool lets you build, test and manage a Stripe integration from the terminal. You can call any API resource, forward webhooks to a local app without a tunnel, trigger test events, and tail API request logs in real time.

## Key Concepts

- **Sandbox by default.** Every API command runs against a sandbox (test data) unless you add `--live`. Only add `--live` when the user explicitly asks for it.
- **Two ways to make API calls:**
  - Resource commands: `stripe customers create --email=...`
  - Raw HTTP: `stripe get|post|delete /v1/...`
- **Side effects.** `stripe trigger` and `stripe fixtures` send real API requests and create real objects in the selected account or sandbox.
- **Parameters** use form encoding:
  - `-d key=value` or `--key=value`
  - Nested keys: `-d "metadata[key]=value"`
  - Arrays: `-d "payment_method_types[]=card"`
  - Quote anything that contains brackets.
- **Auth model.** The default is a browser session from `stripe login` (newer CLI versions). The session can cover several authorized accounts and sandboxes, and you pick one with `stripe switch`. API keys (`--api-key`, `STRIPE_API_KEY`, `stripe config`) are the alternative.

## Installation

```bash
# macOS/Linux install script (recommended; enables auto-updates)
curl -fsSL https://cli.stripe.com/install.sh | sh

# Windows PowerShell install script
irm https://cli.stripe.com/install.ps1 | iex

# npm (Node.js 18+), any OS
npm install -g @stripe/cli
npx @stripe/cli login          # run without installing on PATH

# Package managers (no auto-update)
brew install stripe                         # macOS
winget install Stripe.StripeCLI             # Windows
scoop bucket add stripe https://github.com/stripe/scoop-stripe-cli.git && scoop install stripe

# Docker (login is NOT supported in containers; use --api-key)
docker run --rm -it stripe/stripe-cli version
```

After installing, open a new terminal. Check the install with `stripe version`, which also reports whether an update is available. For apt/yum setup see [references/commands.md](references/commands.md#installation-and-upgrade).

## Authentication

```bash
# Browser login (recommended). Shows a pairing code and opens the Dashboard.
stripe login

# Headless / agent / CI-friendly login: prints JSON with browser_url, verification_code, next_step
stripe login --non-interactive
# ...user approves in the browser, then run the returned next_step immediately:
stripe login --complete '<poll-url-from-next_step>'

# Paste an API key instead of using a browser
stripe login --interactive

# See which accounts/sandboxes the session can use, then pick one
stripe login list
stripe switch                    # interactive picker
stripe switch acct_1234          # sandbox of that account
stripe switch acct_1234 --live   # live mode of that account

stripe reauth                    # change permissions / add accounts or sandboxes
stripe login --new-session       # revoke current session and start fresh
stripe logout                    # revoke session and clear local credentials
stripe logout --all              # clear all legacy API-key project profiles
```

**No account yet?** `stripe sandbox create` provisions a temporary sandbox with test keys and saves them to the CLI profile. The sandbox expires after 7 days unless you claim it:

```bash
stripe sandbox create --email you@example.com --non-interactive
stripe sandbox create --from-git        # email/name from git config
stripe sandbox claim                    # open claim URL to convert to a real account
```

**API keys.** Pick whichever fits:

```bash
stripe customers list --api-key sk_test_...                 # one-off global flag
export STRIPE_API_KEY=sk_test_...                           # env var, highest precedence
stripe config --set test_mode_api_key sk_test_123           # persistent
```

On CLI versions newer than v1.50.0, an Administrator or IAM Admin must enable CLI access first, under Dashboard → Settings → Team and security → MCP and CLI access.

Full details: [references/authentication.md](references/authentication.md)

## Common Operations

### Test webhooks locally

```bash
# Forward all snapshot events to your local app. The output includes the signing secret (whsec_...).
stripe listen --all-snapshot --forward-to http://localhost:4242/webhook

# Forward only specific events (comma-separated, no spaces, no * wildcard)
stripe listen --events=payment_intent.succeeded,checkout.session.completed \
  --forward-to localhost:4242/webhook

# Print the signing secret and exit (for .env files / scripts)
stripe listen --print-secret

# Connect platforms: forward connected-account events to a separate URL
stripe listen --all-snapshot --forward-to localhost:4242/webhook \
  --forward-connect-to localhost:4242/connect-webhook

# Thin (v2) events
stripe listen --all-thin --forward-to localhost:4242/thin-webhook
```

In a second terminal, fire test events:

```bash
stripe trigger payment_intent.succeeded
stripe trigger checkout.session.completed
stripe trigger customer.subscription.created
stripe trigger --help                      # full list of supported events

# Customize the objects the trigger creates
stripe trigger payment_intent.succeeded --add payment_intent:customer=cus_123
stripe trigger customer.created --override customer:name=TestUser
stripe trigger checkout.session.completed --override "checkout_session:line_items[0].quantity=10"

# Resend a past event (last 30 days) to the running `stripe listen` session
stripe events resend evt_123
stripe events resend evt_123 --webhook-endpoint=we_123     # to a specific endpoint
stripe events resend evt_123 --account=acct_123            # connected account's event
```

More: [references/webhooks-and-testing.md](references/webhooks-and-testing.md)

### Work with API resources

```bash
stripe resources                          # list all resource commands
stripe customers --help                   # operations for a resource

stripe customers create --email=billing@example.com --name="Jenny Rosen"
stripe customers retrieve cus_123
stripe customers update cus_123 -d "metadata[key]=value"
stripe customers list --limit=5
stripe customers delete cus_123

stripe products create --name="Pro plan"
stripe prices create --product=prod_123 --unit-amount=2000 --currency=usd \
  -d "recurring[interval]=month"
```

Resource commands pass any `--param=value` through to the API. Check API parameter names with `stripe <resource> <op> --help` or the API reference, which has a "Stripe CLI" language tab.

### Raw HTTP requests (get / post / delete)

```bash
stripe get cus_123                                   # retrieve by ID
stripe get /v1/charges --limit 50                    # list (1-100, default 10)
stripe get /v1/charges --limit 100 --starting-after ch_123     # next page
stripe get /v1/payment_intents/pi_123 --expand customer        # expand nested object

stripe post /v1/payment_intents \
  -d amount=2000 -d currency=usd -d "payment_method_types[]=card"

stripe post /v1/customers -d email=a@b.com --idempotency my-key-001
stripe post /v1/customers --stripe-account acct_123 -d name=Connected   # Connect
stripe post /v1/customers --stripe-version 2024-06-20 -d name=Pinned     # API version

stripe delete /v1/customers/cus_123                  # prompts "Enter 'yes' to confirm"
stripe delete /v1/customers/cus_123 --confirm        # skip the prompt (scripts)
```

Output is JSON, so you can pipe it to `jq`:

```bash
stripe get /v1/customers --limit 100 | jq -r '.data[].email'
```

### Tail API request logs (sandbox only)

```bash
stripe logs tail
stripe logs tail --filter-http-method POST --filter-status-code-type 4XX
stripe logs tail --filter-request-path /v1/payment_intents --filter-request-status FAILED
stripe logs tail --format JSON
```

### Seed data with fixtures

```bash
stripe fixtures ./fixtures.json
stripe fixtures ./fixtures.json --override cus_jenny_rosen:name=Other --skip pi_jenny_rosen_capture
```

Fixture file format: [references/webhooks-and-testing.md](references/webhooks-and-testing.md#fixtures)

### Config, browser shortcuts, docs, agents

```bash
stripe config --list
stripe config --set color off
stripe config --unset color
stripe config -e                          # open config.toml in editor

stripe open dashboard/webhooks
stripe open dashboard/apikeys --live
stripe open --list

stripe docs /api/customers --no-pager     # read docs.stripe.com in terminal
stripe agent setup --client claude-code   # install Stripe plugin/skills/MCP for agents
stripe agent setup --status
stripe completion --shell zsh
```

## Quick Options Reference

**Global flags (all commands):**

| Flag | Description |
|------|-------------|
| `--api-key <key>` | Use this secret/restricted key; overrides local config |
| `-p, --project-name <name>` | Use a named config profile (default `default`) |
| `--config <path>` | Config file path (default `$HOME/.config/stripe/config.toml`) |
| `--device-name <name>` | Run on behalf of another device |
| `--color on\|off\|auto` | Color output |
| `--log-level trace\|debug\|info\|warn\|error` | Log verbosity (default `info`) |
| `-h, --help` | Help |
| `-v, --version` | Print CLI version (use alone) |

**Request flags (`get`, `post`, `delete`, `events resend`):** `-d/--data`, `-e/--expand`, `-i/--idempotency`, `--live`, `-s/--show-headers`, `--stripe-account`, `-v/--stripe-version`, `-c/--confirm`, `--dark-style`. `get` also takes `-l/--limit`, `-a/--starting-after` and `-b/--ending-before`.

All commands and flags: [references/commands.md](references/commands.md)

## Pitfalls

- **`listen --forward-to` without an event selector fails.** Add `--events`, `--all-snapshot` or `--all-thin`. The `*` wildcard is not supported, and one URL can't receive both snapshot and thin events.
- **Use the CLI's signing secret.** It prints `whsec_...` at startup, and the secret stays the same across restarts. Your local app must verify signatures with this secret, not the Dashboard endpoint's secret.
- **`-v` and `-c` change meaning by command.**
  - `-v`: `--version` globally, `--stripe-version` on get/post/delete.
  - `-c`: `--confirm` on get/post/delete, `--forward-connect-to` on `listen`.
  - Prefer long flags in scripts.
- **Quote bracketed params.** Shells like zsh glob `[]`, so write `-d "items[0][price]=price_123"`.
- **`--live` is opt-in and dangerous.** Never add it unless the user asked. Live writes move real money.
- **`trigger` / `fixtures` create real objects.** They run in whichever account or sandbox is selected, so check with `stripe login list` first. `trigger --edit` can't be combined with `--add`, `--remove`, `--override` or `--skip`.
- **`events resend` for a connected account** takes `--account=acct_...`. `--stripe-account` makes it fail. Only events from the last 30 days can be resent.
- **`logs tail`** shows sandbox request logs only.
- **Docker / ephemeral CI.** `stripe login` isn't supported there. Use `--api-key` or `STRIPE_API_KEY`, preferably with a restricted key (`rk_test_...`).
- **Headless agents.** Plain `stripe login` waits for a browser. Use `stripe login --non-interactive`, which turns on automatically when stdin isn't a TTY. Have the user approve in the browser, then run the returned `next_step` command.
- **Keep secrets out of logs.** Don't echo `sk_live_` keys. Prefer env vars or the OS credential store that `stripe login` uses.
- **Sandboxes from `stripe sandbox create` expire after 7 days.** Run `stripe sandbox claim` to keep one.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `STRIPE_API_KEY` | API key for the CLI. Takes precedence over all other key sources |
| `STRIPE_DEVICE_NAME` | Device name shown in the Dashboard |
| `STRIPE_NO_AUTO_UPDATE=1` | Turn off automatic updates (script installs) |
| `XDG_CONFIG_HOME` | If set, config lives in `$XDG_CONFIG_HOME/stripe` |

The config file is `~/.config/stripe/config.toml` (Windows: `%USERPROFILE%\.config\stripe`). Set `auto_update = false` in it to stop auto-updates.

## Troubleshooting

See [references/troubleshooting.md](references/troubleshooting.md). Quick checks:

```bash
stripe version                 # version + update availability
stripe login list              # which account/sandbox is active
stripe config --list           # effective config
stripe <cmd> --log-level debug # verbose diagnostics
```

## See Also

- [CLI reference](https://docs.stripe.com/cli)
- [Install](https://docs.stripe.com/cli/install)
- [GitHub: stripe/stripe-cli](https://github.com/stripe/stripe-cli)
- [Webhook event types](https://docs.stripe.com/api/events/types)
- [API reference (choose "Stripe CLI" tab)](https://docs.stripe.com/api)
