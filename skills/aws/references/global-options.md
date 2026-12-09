# AWS CLI Global Options

Global options can appear anywhere after `aws` on the command line. Verify the
list on your installed version with `aws help`.

## Core Options

| Option | Description |
|--------|-------------|
| `--profile NAME` | Use a named profile from `~/.aws/config` / `~/.aws/credentials` |
| `--region REGION` | Region to send requests to; overrides config/env |
| `--output FORMAT` | `json`, `text`, `table`, `yaml`, `yaml-stream` |
| `--query EXPR` | JMESPath expression to filter response data (client-side) |
| `--debug` | Debug logging to stderr (includes credential resolution, HTTP traffic) |
| `--endpoint-url URL` | Override the service endpoint URL |
| `--no-verify-ssl` | Disable TLS certificate verification (avoid; use `--ca-bundle`) |
| `--ca-bundle PATH` | CA certificate bundle for TLS verification |
| `--no-paginate` | Disable automatic pagination; return first page only |
| `--no-sign-request` | Do not sign requests; credentials are not loaded |
| `--color on\|off\|auto` | Color output |
| `--cli-read-timeout SECONDS` | Socket read timeout; `0` blocks indefinitely |
| `--cli-connect-timeout SECONDS` | Socket connect timeout; `0` blocks indefinitely |
| `--cli-binary-format FORMAT` | `base64` (default) or `raw-in-base64-out` for blob inputs |
| `--no-cli-pager` | Disable the output pager |
| `--cli-auto-prompt` | Interactive auto-prompt for the command |
| `--no-cli-auto-prompt` | Disable auto-prompt even if enabled in config |
| `--version` | Print version and exit |

## Pagination Options (operations that paginate)

| Option | Description |
|--------|-------------|
| `--max-items N` | Total number of items to return; prints `NextToken` if more exist |
| `--starting-token TOKEN` | Resume from a `NextToken` returned by a previous call |
| `--page-size N` | Items per underlying API call (smaller pages avoid timeouts); does not change total |

## Request Input Options (most API operations)

| Option | Description |
|--------|-------------|
| `--cli-input-json JSON\|file://path` | Supply all parameters as JSON |
| `--cli-input-yaml YAML\|file://path` | Supply all parameters as YAML |
| `--generate-cli-skeleton [input\|output\|yaml-input]` | Print a template of input params (default `input`) or a sample output, without calling the API |

Explicit command-line parameters override values from `--cli-input-json`.

## Option Combinations

### Scripts and agents
```bash
aws <command> <subcommand> --no-cli-pager --output json --region us-east-1 --profile dev
```

### Debugging credentials or endpoints
```bash
aws sts get-caller-identity --debug 2>&1 | grep -i -E "credential|endpoint|region"
```

### Local emulators / S3-compatible storage
```bash
aws s3 ls --endpoint-url http://localhost:4566
```

### Public datasets
```bash
aws s3 ls s3://some-public-bucket/ --no-sign-request
```
