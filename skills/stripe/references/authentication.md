# Stripe CLI Authentication

## Options at a glance

| Method | Command | Best for |
|--------|---------|----------|
| Browser session (recommended) | `stripe login` | Developer machines |
| Headless browser session | `stripe login --non-interactive` then `stripe login --complete <url>` | Agents and remote shells where a human can open a URL |
| Keyless sandbox | `stripe sandbox create --email ...` | Trying Stripe with no account yet |
| Interactive API key | `stripe login --interactive` | No browser available |
| Persistent API key | `stripe config --set test_mode_api_key sk_test_...` | Fixed dev setups |
| One-off key | `--api-key sk_test_...` | Single commands |
| Env var | `STRIPE_API_KEY=...` | CI, Docker. Highest precedence |

## Browser session

```bash
stripe login
```

1. The CLI shows a pairing code and opens the Dashboard.
2. You confirm the code there and choose which accounts and sandboxes the CLI can use, and whether live mode is allowed.
3. Credentials go into the OS secure credential store when available and refresh automatically.

The session belongs to one user. Revoking it doesn't affect anyone else.

**Admin prerequisite (CLI newer than v1.50.0).** An Administrator or IAM Admin must enable CLI access for the account and environment. The setting is in Dashboard → Settings → Team and security → MCP and CLI access.

Managing the session:

```bash
stripe login list                # authorized accounts/sandboxes; active one marked
stripe switch                    # interactive select
stripe switch acct_1234          # select sandbox of account
stripe switch acct_1234 --live   # select live mode
stripe reauth                    # add accounts/sandboxes or change permissions
stripe login --new-session       # revoke + new login
stripe logout                    # revoke + clear local creds
```

`stripe switch` only offers accounts authorized in `login` or `reauth`.

## Headless / agent login

```bash
stripe login --non-interactive
```

Output:

```json
{
  "browser_url": "https://dashboard.stripe.com/stripecli/confirm?...",
  "verification_code": "ABCD-EFGH",
  "next_step": "stripe login --complete 'https://...'"
}
```

1. Give the user `browser_url` and `verification_code`.
2. Once they approve, run `next_step` right away. It polls until approval, then saves the credentials.

Non-interactive mode turns on automatically when stdin isn't a terminal.

## Sandbox without an account

```bash
stripe sandbox create --email you@example.com      # or --from-git
stripe sandbox claim                               # convert to a real account (within 7 days)
```

The keys are saved to the current CLI profile, so other commands work right away. After claiming, run `stripe login` to get permanent credentials.

## API keys

```bash
stripe login --interactive                         # prompts: Enter your API key
stripe config --set test_mode_api_key sk_test_123
stripe customers list --api-key rk_test_...        # global flag, overrides config
export STRIPE_API_KEY=rk_test_...                  # overrides everything
export STRIPE_DEVICE_NAME=ci-runner-1              # name shown in Dashboard
```

Config profiles (`--project-name`) let you keep separate keys per project:

```bash
stripe -p shop-a config --set test_mode_api_key sk_test_A
stripe -p shop-b config --set test_mode_api_key sk_test_B
stripe -p shop-a customers list
stripe logout --all          # clear credentials for all profiles
```

Example `stripe config --list` output:

```toml
color = "on"

[default]
  device_name = "st-stripe1"
  live_mode_api_key = "rk_live_abc123"
  live_mode_publishable_key = "pk_live_abc123"
  test_mode_api_key = "rk_test_abc123"
  test_mode_publishable_key = "pk_test_abc123"
```

## Docker

`stripe login` isn't supported in containers because they're ephemeral. Pass a key instead:

```bash
docker run --rm -it -e STRIPE_API_KEY stripe/stripe-cli customers list
docker run --rm -it stripe/stripe-cli listen --api-key "$STRIPE_API_KEY" \
  --all-snapshot --forward-to http://host.docker.internal:4242/webhook
```

## Security guidance

- Use test or sandbox keys for development. Prefer restricted keys (`rk_...`) with the smallest permissions that work.
- Don't paste secret keys into commands that end up in shell history or logs. Use `stripe login` (OS credential store) or env vars injected from a secret manager.
- Treat `--live` as a guarded action. Confirm with the user before any live write, delete, or `stripe pay` transfer.
- To check the active account before a risky operation, run `stripe login list`. When using the pay plugin, run `stripe whoami` as its docs require.
