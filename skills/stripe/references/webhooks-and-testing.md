# Webhooks, Triggers and Fixtures

## Local webhook development workflow

```bash
# Terminal 1: start your app (example port 4242), then forward events to it
stripe listen --all-snapshot --forward-to http://localhost:4242/webhook
# > Ready! Your webhook signing secret is whsec_abcdefg1234567
```

Put the printed `whsec_...` value into your app's config (for example `STRIPE_WEBHOOK_SECRET`). Your handler must verify signatures with this secret. The secret doesn't change between `listen` restarts, so a script can grab it with:

```bash
export STRIPE_WEBHOOK_SECRET="$(stripe listen --print-secret)"
```

```bash
# Terminal 2: fire events
stripe trigger payment_intent.succeeded
stripe trigger checkout.session.completed
stripe trigger invoice.payment_failed
```

Terminal 1 logs each delivery, for example `--> charge.succeeded [evt_...]`, and your app gets a signed POST.

### Filtering and variants

```bash
# Only some events (comma-separated; no wildcard)
stripe listen --events=payment_intent.succeeded,payment_intent.payment_failed \
  --forward-to localhost:4242/webhook

# Only your own account's events, or only connected accounts'
stripe listen --all-snapshot --events-from @self --forward-to localhost:4242/webhook
stripe listen --all-snapshot --events-from @accounts --forward-to localhost:4242/connect

# Same events your Dashboard endpoints subscribe to
stripe listen --load-from-webhooks-api --forward-to localhost:4242/webhook

# Event payloads in the latest API version shape
stripe listen --all-snapshot --latest --forward-to localhost:4242/webhook

# Custom headers (e.g., auth for a local gateway)
stripe listen --all-snapshot --forward-to localhost:4242/webhook \
  -H "X-Env:dev, Authorization:Bearer devtoken"

# HTTPS dev server with a self-signed cert
stripe listen --all-snapshot --forward-to https://localhost:8443/webhook --skip-verify

# Thin events (v2) need their own URL
stripe listen --all-thin --forward-to localhost:4242/thin
```

You can watch events without forwarding them (`stripe listen` alone just prints them). As soon as you use `--forward-to` or `--forward-connect-to`, an event selector is required.

### Connect platforms

```bash
stripe listen --all-snapshot \
  --forward-to localhost:4242/webhook \
  --forward-connect-to localhost:4242/connect-webhook \
  --connect-headers "X-Source:connect"

stripe trigger payment_intent.succeeded --stripe-account acct_123
```

## Triggering events

`stripe trigger <event>` runs a built-in fixture. Each step prints as `Setting up fixture for: <step>` / `Running fixture for: <step>`. The objects are real objects in the selected account or sandbox, and related events are sent too.

```bash
stripe trigger invoice.payment_succeeded
# Setting up fixture for: customer ... payment_method ... invoiceitem ... invoice ... invoice_pay
# Trigger succeeded! Check dashboard for event details.
```

Customization (`resource` is the fixture step name):

```bash
stripe trigger customer.created --override customer:name=TestUser
stripe trigger payment_intent.succeeded --add payment_intent:customer=cus_123
stripe trigger customer.created --remove customer:description
stripe trigger checkout.session.completed --override "checkout_session:line_items[0].quantity=10"
stripe trigger invoice.payment_succeeded --skip invoice_pay
stripe trigger payment_intent.succeeded --edit          # open fixture in IDE; not combinable with the above
```

If a later step references a skipped step, the trigger fails at that later step.

### Supported trigger events

The documented list is below. `stripe trigger --help` is authoritative for your version.

- **Account:** `account.application.deauthorized`, `account.updated`
- **Balance:** `balance.available`
- **Charge:** `charge.captured`, `charge.dispute.created`, `charge.failed`, `charge.refunded`, `charge.refund.updated`, `charge.succeeded`
- **Checkout:** `checkout.session.async_payment_failed`, `checkout.session.async_payment_succeeded`, `checkout.session.completed`
- **Customer:**
  - `customer.created`, `customer.deleted`, `customer.updated`
  - `customer.source.created`, `customer.source.updated`
  - `customer.subscription.created`, `customer.subscription.deleted`, `customer.subscription.updated`
- **Invoice:** `invoice.created`, `invoice.finalized`, `invoice.paid`, `invoice.payment_action_required`, `invoice.payment_failed`, `invoice.payment_succeeded`, `invoice.updated`
- **Issuing:** `issuing_authorization.request`, `issuing_card.created`, `issuing_cardholder.created`
- **PaymentIntent:** `payment_intent.amount_capturable_updated`, `payment_intent.canceled`, `payment_intent.created`, `payment_intent.partially_funded`, `payment_intent.payment_failed`, `payment_intent.requires_action`, `payment_intent.succeeded`
- **Payment link / method:** `payment_link.created`, `payment_link.updated`, `payment_method.attached`, `payment_method.detached`
- **Payout:** `payout.created`, `payout.updated`
- **Plan / Price / Product:** `plan.created`, `plan.deleted`, `plan.updated`, `price.created`, `price.updated`, `product.created`, `product.deleted`, `product.updated`
- **Quote:** `quote.accepted`, `quote.canceled`, `quote.created`, `quote.finalized`
- **Reporting:** `reporting.report_run.succeeded`
- **SetupIntent:** `setup_intent.canceled`, `setup_intent.created`, `setup_intent.setup_failed`, `setup_intent.succeeded`
- **Subscription schedule:** `subscription_schedule.canceled`, `subscription_schedule.created`, `subscription_schedule.released`, `subscription_schedule.updated`

## Resending events

```bash
stripe events resend evt_123                              # to running `stripe listen`
stripe events resend evt_123 --webhook-endpoint=we_123    # to a specific endpoint
stripe events resend evt_123 --account=acct_123           # connected account's event -> Connect endpoint
```

- Only events from the last 30 days can be resent.
- For connected accounts, use `--account`, never `--stripe-account`. With `--stripe-account` the request runs as the connected account and fails with an error about configuring webhook endpoints.

You can find event IDs in `stripe listen` output, or with:

```bash
stripe get /v1/events --limit 5 | jq -r '.data[] | "\(.id) \(.type)"'
```

## Fixtures

`stripe fixtures <file.json>` runs a sequence of API requests. A named request saves its response so later requests can reference it.

```json
{
  "_meta": { "template_version": 0 },
  "fixtures": [
    {
      "name": "cus_jenny_rosen",
      "path": "/v1/customers",
      "method": "post",
      "params": { "name": "Jenny Rosen", "email": "${.env:EMAIL|jane@example.com}" }
    },
    {
      "name": "pi_jenny_rosen",
      "path": "/v1/payment_intents",
      "method": "post",
      "params": {
        "customer": "${cus_jenny_rosen:id}",
        "amount": 2000,
        "currency": "usd",
        "payment_method": "pm_card_visa",
        "capture_method": "manual",
        "return_url": "https://www.example.com",
        "confirm": true
      }
    },
    {
      "name": "pi_jenny_rosen_capture",
      "path": "/v1/payment_intents/${pi_jenny_rosen:id}/capture",
      "method": "post"
    }
  ]
}
```

Fields:

- `_meta.template_version`: template version.
- `fixtures[].name`: reference name for the request.
- `fixtures[].path`: Stripe URL path. It can contain queries.
- `fixtures[].method`: GET, POST or DELETE.
- `fixtures[].params`: strings, integers, booleans, nested JSON, or queries.
- `fixtures[].expected_error_type`: for example `card_error` or `invalid_request_error`. A matching error lets the run continue; a different error type fails it.

Query syntax (always `${...}`):

| Query | Meaning |
|-------|---------|
| `${name:id}` | Top-level attribute of a named response |
| `${name:address.country}` | Nested attribute |
| `${name:payment_method_types.0}` | List item by index |
| `${.env:VAR}` | Environment variable (`.env` files supported) |
| `${.env:VAR\|default}` | Env var with a default |

Run and customize:

```bash
stripe fixtures ./fixtures.json
stripe fixtures ./fixtures.json --add customer:name=TestUser
stripe fixtures ./fixtures.json --override cus_jenny_rosen:name=Other
stripe fixtures ./fixtures.json --remove customer:description
stripe fixtures ./fixtures.json --skip pi_jenny_rosen_capture
```

## Observing API traffic

```bash
stripe logs tail                                         # sandbox only
stripe logs tail --filter-request-status FAILED --filter-source API
stripe logs tail --filter-http-method GET,POST
stripe logs tail --filter-account connect_in,connect_out
stripe logs tail --format JSON | jq .
```

## CI example (API key, no browser)

```bash
#!/usr/bin/env bash
set -euo pipefail
# STRIPE_API_KEY is a *test/restricted* key injected by the CI secret store
stripe listen --all-snapshot --forward-to http://localhost:4242/webhook &
LISTEN_PID=$!
trap 'kill $LISTEN_PID' EXIT
sleep 5
stripe trigger payment_intent.succeeded
```

For the app's webhook secret in CI, use `stripe listen --print-secret`.
