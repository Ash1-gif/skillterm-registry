# AWS CLI Configuration and Credentials

## Files

| File | Default path | Contents |
|------|--------------|----------|
| Config | `~/.aws/config` | Profiles (`[default]`, `[profile name]`), region, output, SSO, roles |
| Credentials | `~/.aws/credentials` | Static keys (`[default]`, `[name]` - no `profile` prefix) |
| SSO token cache | `~/.aws/sso/cache/` | Cached SSO tokens |

Override paths with `AWS_CONFIG_FILE` and `AWS_SHARED_CREDENTIALS_FILE`.

## Credential Resolution Order

1. Command-line options (`--profile`, `--region`, ...)
2. Environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`)
3. Web identity (`AWS_WEB_IDENTITY_TOKEN_FILE` + `AWS_ROLE_ARN`)
4. SSO / role-assumption / process settings in the selected profile
5. Credentials file, then config file
6. Container credentials (ECS task role)
7. Instance profile (EC2 instance metadata)

Environment variable keys override profiles. If `aws sts get-caller-identity`
returns an unexpected identity, check `env | grep ^AWS_` first.

## `aws configure` Subcommands

```bash
aws configure                              # interactive: key, secret, region, output
aws configure --profile dev
aws configure list                         # values and their source for current profile
aws configure list-profiles
aws configure get region --profile dev
aws configure set region eu-west-1 --profile dev
aws configure set output json
aws configure sso                          # create an IAM Identity Center profile
aws configure sso-session                  # create a reusable sso-session block
aws configure export-credentials --profile dev --format env   # print as env exports
```

`export-credentials` prints credentials to stdout; do not run it where the
output is captured in a transcript.

## IAM Identity Center (SSO) Profile

```ini
[profile dev]
sso_session = my-sso
sso_account_id = 123456789012
sso_role_name = PowerUserAccess
region = us-east-1
output = json

[sso-session my-sso]
sso_start_url = https://my-org.awsapps.com/start
sso_region = us-east-1
sso_registration_scopes = sso:account:access
```

```bash
aws sso login --profile dev           # opens browser / device code flow
aws sso login --profile dev --no-browser
aws sso logout
```

## Assume-Role Profile

```ini
[profile deploy]
role_arn = arn:aws:iam::123456789012:role/DeployRole
source_profile = dev
role_session_name = deploy-session
duration_seconds = 3600
region = us-east-1
# mfa_serial = arn:aws:iam::123456789012:mfa/alice
# external_id = abc123
```

Manual role assumption (returns temporary credentials; avoid echoing them):

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::123456789012:role/DeployRole \
  --role-session-name cli-session \
  --query 'Credentials.Expiration' --output text
```

## Useful Config Keys

| Key | Purpose |
|-----|---------|
| `region` | Default region |
| `output` | Default output format |
| `cli_pager` | Pager command; empty string disables |
| `cli_auto_prompt` | `on`, `on-partial`, `off` |
| `cli_binary_format` | `base64` or `raw-in-base64-out` |
| `max_attempts` | Retry attempts |
| `retry_mode` | `legacy`, `standard`, `adaptive` |
| `role_arn`, `source_profile`, `credential_source` | Role assumption |
| `sso_session`, `sso_account_id`, `sso_role_name` | SSO |
| `credential_process` | External command that returns credentials |
| `endpoint_url` | Custom endpoint for all services in the profile |
| `ca_bundle` | Custom CA bundle |

Example to disable the pager permanently:
```bash
aws configure set cli_pager ""
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `AWS_PROFILE` | Profile to use |
| `AWS_REGION` | Region (takes precedence over `AWS_DEFAULT_REGION`) |
| `AWS_DEFAULT_REGION` | Region |
| `AWS_DEFAULT_OUTPUT` | Output format |
| `AWS_ACCESS_KEY_ID` | Access key |
| `AWS_SECRET_ACCESS_KEY` | Secret key |
| `AWS_SESSION_TOKEN` | Session token for temporary credentials |
| `AWS_CONFIG_FILE` | Config file path |
| `AWS_SHARED_CREDENTIALS_FILE` | Credentials file path |
| `AWS_PAGER` | Pager; set to `""` to disable |
| `AWS_CA_BUNDLE` | CA bundle path |
| `AWS_ENDPOINT_URL` | Global endpoint override |
| `AWS_IGNORE_CONFIGURED_ENDPOINT_URLS` | Ignore endpoint URLs from config/env |
| `AWS_MAX_ATTEMPTS` | Retry attempts |
| `AWS_RETRY_MODE` | Retry mode |
| `AWS_ROLE_ARN` | Role for web identity |
| `AWS_WEB_IDENTITY_TOKEN_FILE` | OIDC token file (EKS IRSA, CI OIDC) |
| `AWS_ROLE_SESSION_NAME` | Session name for web identity |
| `AWS_CLI_AUTO_PROMPT` | Enable auto-prompt |
| `AWS_CLI_FILE_ENCODING` | Encoding for `file://` reads |
| `AWS_USE_FIPS_ENDPOINT` | Use FIPS endpoints |

## Security Guidance

- Do not use root user access keys. Use SSO or a scoped IAM role.
- Prefer short-lived credentials (SSO, role assumption, OIDC in CI) over
  static keys in `~/.aws/credentials`.
- Never commit `~/.aws/credentials` or paste keys into chat or logs.
