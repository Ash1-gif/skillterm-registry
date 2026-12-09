# Stripe CLI Troubleshooting

## Quick diagnostics

```bash
stripe version                   # version; notes if an update exists
stripe login list                # active account / sandbox / mode
stripe config --list             # effective configuration
stripe <command> --log-level debug   # or trace for maximum detail
stripe <command> -s ...          # (get/post/delete) show response headers, incl. Request-Id
```

## Issues

### `stripe listen --forward-to ...` exits with an error right away

**Cause:** Forwarding needs an event selector.
**Fix:** Add `--all-snapshot`, `--all-thin` or `--events=type1,type2`. Don't use `*`. Snapshot and thin events need different URLs.

### Webhook signature verification fails in my app

**Cause:** The app is using the Dashboard endpoint's secret or an old secret.
**Fix:** Use the `whsec_...` that `stripe listen` prints, or get it with `stripe listen --print-secret`. Also make sure the app verifies the raw request body, not re-serialized JSON.

### Forwarding to HTTPS localhost fails with a certificate error

**Fix:** Add `--skip-verify` to `stripe listen`.

### `stripe login` hangs or can't open a browser (SSH, agent, CI)

**Fix:** Use `stripe login --non-interactive`, approve at `browser_url`, then run the printed `next_step` (`stripe login --complete '<url>'`). Or use `stripe login --interactive` with an API key, or set `STRIPE_API_KEY`.

### Login is rejected / CLI access not enabled

**Cause:** On CLI versions newer than v1.50.0, an admin has to enable CLI access.
**Fix:** An Administrator or IAM Admin turns it on in Dashboard → Settings → Team and security → MCP and CLI access, for the right account and environment.

### Commands hit the wrong account or sandbox

**Fix:** Run `stripe login list`, then `stripe switch <acct>`. Look for overrides as well: `STRIPE_API_KEY` beats every other source, and `--api-key` / `--project-name` also change the target.

### Need another account that isn't in `stripe switch`

**Fix:** `stripe reauth` to authorize it. If the session has expired or been revoked, run `stripe login`.

### `stripe logs tail` shows nothing for live traffic

**Cause:** `logs tail` only shows sandbox request logs.

### `stripe events resend` fails for a connected account's event

**Cause:** You passed `--stripe-account`.
**Fix:** Use `--account=acct_...`, and optionally `--webhook-endpoint=we_...` pointing at a Connect endpoint. Events older than 30 days can't be resent.

### zsh: `no matches found: payment_method_types[]=card`

**Cause:** The shell is globbing the brackets.
**Fix:** Quote the argument, e.g. `-d "payment_method_types[]=card"`.

### Script hangs on `stripe delete` or another confirmation prompt

**Fix:** Add `--confirm` (`-c`). Do this only after making sure the target and mode (sandbox vs `--live`) are correct.

### `-v` printed the version instead of setting the API version (or the reverse)

**Cause:** `-v` is `--version` globally but `--stripe-version` on get/post/delete/events resend.
**Fix:** Use long flags.

### `stripe trigger` fails partway

- If you used `--skip`, a later step may reference the skipped one.
- `--edit` can't be combined with `--add`, `--remove`, `--override` or `--skip`.
- Run with `--log-level debug` to see which fixture step failed.

### Docker: `stripe login` doesn't persist

**Cause:** It isn't supported in containers.
**Fix:** Pass `--api-key` or `-e STRIPE_API_KEY`.

### Sandbox keys stopped working

**Cause:** Keyless sandboxes from `stripe sandbox create` expire after 7 days.
**Fix:** Create a new one, or claim it before expiry with `stripe sandbox claim`.

### Unwanted auto-update / pinning a version

**Fix:** Set `STRIPE_NO_AUTO_UPDATE=1`, or put `auto_update = false` in `~/.config/stripe/config.toml`. Package-manager installs never auto-update.

### Shell completion on Windows

Not supported. On macOS/Linux, run `stripe completion --shell bash|zsh|fish` and follow the printed steps.

## Getting help

- Built-in help: `stripe --help`, `stripe <command> --help`, `stripe <resource> --help`
- Docs in terminal: `stripe docs /cli`
- CLI reference: https://docs.stripe.com/cli
- Issues: https://github.com/stripe/stripe-cli/issues
