---
name: aws
description: |
  AWS CLI v2 (`aws`) for managing Amazon Web Services from the shell: S3
  uploads/downloads/sync, EC2 instances, IAM roles and policies, STS identity
  and role assumption, Lambda invoke/deploy, CloudWatch Logs tail, CloudFormation
  stack deploy/delete, ECR docker login, EKS kubeconfig, SSM sessions, DynamoDB,
  tagging, profiles, SSO login and credentials. Use when the user wants to run
  or script `aws` commands, filter output with --query/JMESPath, pick
  --profile/--region, paginate large result sets, dry-run destructive
  operations, debug credential, region or permission errors (AccessDenied,
  ExpiredToken, exit codes 252-255), or tear down AWS resources. Triggers on:
  aws, aws cli, awscli, aws s3, s3 sync, s3 cp, aws ec2, aws iam, aws sts,
  get-caller-identity, aws sso login, aws configure, cloudformation deploy,
  aws lambda invoke, aws logs tail, ecr login, eks update-kubeconfig.
metadata:
  version: "1.0.0"
  tool-version: "2.35.24"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[global-options] <command> <subcommand> [parameters]"
  tags:
    - aws
    - cloud
    - devops
---

# AWS CLI (`aws`)

Unified command-line interface for Amazon Web Services. Every AWS service is a
`<command>` (e.g. `s3`, `ec2`, `iam`) and every API operation is a
`<subcommand>` (e.g. `describe-instances`), so one tool covers the whole
platform. Documented version: `aws-cli/2.35.24`.

## Overview

```
usage: aws [options] <command> <subcommand> [<subcommand> ...] [parameters]
```

- Running `aws` with no command fails with `ParamValidation: the following
  arguments are required: command`. Always pass a service and operation.
- Built-in help is the authoritative per-operation reference. Check it before
  guessing a parameter name:
  ```bash
  aws help                              # global options, list of services
  aws <command> help                    # e.g. aws ec2 help
  aws <command> <subcommand> help       # e.g. aws ec2 describe-instances help
  ```
- Two styles of commands exist:
  - **Low-level API commands** map 1:1 to API calls (`aws s3api put-object`,
    `aws ec2 run-instances`). Parameters are `--kebab-case` versions of API
    fields.
  - **High-level/customized commands** add convenience (`aws s3 cp/sync`,
    `aws cloudformation deploy`, `aws logs tail`, `aws eks update-kubeconfig`).
- Every command needs **credentials** and a **region**, resolved from flags,
  environment variables, then `~/.aws/config` / `~/.aws/credentials`.

## Agent Ground Rules

Follow these before running anything that changes state:

1. **Prefer the AWS MCP Server** if it is available (sandboxed, audited). Fall
   back to the `aws` CLI otherwise.
2. **Check identity and region first**: `aws sts get-caller-identity` and
   `aws configure get region`. Never operate with root credentials; use a
   scoped IAM identity (SSO profile or role).
3. **Create infrastructure with IaC** (CloudFormation or AWS CDK) in a single
   named stack, not ad-hoc `create-*` calls. The CLI is for inspection,
   deployment of templates, and one-off operations.
4. **Confirm before creating anything billable**, state the rough running cost,
   and give the teardown command (e.g. `aws cloudformation delete-stack ...`).
5. **Tag every resource** (e.g. `Project`, `Owner`, `Environment`) for cost
   allocation and cleanup.
6. **Dry-run destructive operations** (`--dry-run` on EC2, `--dryrun` on
   `aws s3`, change sets on CloudFormation).
7. **Secrets**: never call `secretsmanager get-secret-value` or
   `batch-get-secret-value`, and never fetch decrypted secrets into the
   conversation. Load the `aws-secrets-manager` skill and use
   `{{resolve:secretsmanager:secret-id:SecretString:json-key}}` with `asm-exec`
   so secrets resolve at runtime.
8. Use hyphens, not em dashes, in resource names and descriptions.
9. When unsure of an API parameter, limit or error code, read
   `aws <command> <subcommand> help` instead of guessing, and say so if it
   cannot be confirmed.

## Installation

```bash
# Linux x86_64 (official bundled installer)
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o awscliv2.zip
unzip awscliv2.zip
sudo ./aws/install            # add --update to upgrade an existing install

aws --version                 # aws-cli/2.35.24 Python/... Linux/...
```

## Authentication and Profiles

```bash
# IAM Identity Center (SSO) - recommended for humans
aws configure sso                         # interactive profile setup
aws sso login --profile dev               # refresh the SSO token
aws sso logout

# Static keys (avoid for humans; never root keys)
aws configure --profile dev               # prompts for key, secret, region, output

# Inspect configuration
aws configure list                        # where each value comes from
aws configure list-profiles
aws configure get region --profile dev
aws configure set region eu-west-1 --profile dev

# Who am I? (always run this first)
aws sts get-caller-identity --profile dev

# Use a profile for one command, or for the whole shell
aws s3 ls --profile dev
export AWS_PROFILE=dev
```

Assume a role (short-lived credentials) via a profile in `~/.aws/config`:

```ini
[profile deploy]
role_arn = arn:aws:iam::123456789012:role/DeployRole
source_profile = dev
region = us-east-1
```

See [Configuration](references/configuration.md) for SSO profiles, credential
precedence, config file keys and environment variables.

## Global Options (most used)

| Option | Purpose |
|--------|---------|
| `--profile NAME` | Named profile from `~/.aws/config` |
| `--region REGION` | Override region (e.g. `us-east-1`) |
| `--output json\|text\|table\|yaml\|yaml-stream` | Output format |
| `--query EXPR` | JMESPath filter applied client-side to the output |
| `--no-cli-pager` | Do not pipe output through `less` (use in scripts/agents) |
| `--debug` | Full request/response and credential-resolution log to stderr |
| `--endpoint-url URL` | Custom endpoint (LocalStack, VPC endpoint, S3-compatible) |
| `--no-paginate` | Return only the first page |
| `--cli-binary-format raw-in-base64-out` | Pass blob params (e.g. Lambda payload) as raw text |
| `--no-sign-request` | Anonymous request (public S3 buckets) |

Full list: [Global Options](references/global-options.md).

**Agents should always add `--no-cli-pager`** (or `export AWS_PAGER=""`),
otherwise v2 opens `less` and the command appears to hang.

## Common Operations

### Identity and Account

```bash
aws sts get-caller-identity --no-cli-pager
aws sts get-caller-identity --query Account --output text
aws ec2 describe-regions --query 'Regions[].RegionName' --output text
```

### S3 (high-level `aws s3`)

```bash
aws s3 ls                                          # list buckets
aws s3 ls s3://my-bucket/prefix/ --recursive --human-readable --summarize
aws s3 cp ./file.txt s3://my-bucket/path/file.txt  # upload
aws s3 cp s3://my-bucket/path/file.txt ./          # download
aws s3 cp ./dir s3://my-bucket/dir/ --recursive
aws s3 sync ./site s3://my-bucket/site/ --exclude "*.tmp"
aws s3 sync s3://my-bucket/data/ ./data/
aws s3 presign s3://my-bucket/report.pdf --expires-in 3600

# Destructive: preview first with --dryrun (no hyphen for aws s3)
aws s3 sync ./site s3://my-bucket/site/ --delete --dryrun
aws s3 rm s3://my-bucket/old/ --recursive --dryrun
```

Bucket creation/config/tagging uses `aws s3api` (`create-bucket`,
`put-bucket-tagging`, `put-public-access-block`, ...). Prefer IaC for buckets.

### EC2

```bash
aws ec2 describe-instances \
  --filters "Name=instance-state-name,Values=running" "Name=tag:Project,Values=demo" \
  --query 'Reservations[].Instances[].[InstanceId,InstanceType,PrivateIpAddress,Tags[?Key==`Name`]|[0].Value]' \
  --output table

# Dry-run checks permissions without acting (DryRunOperation = would succeed)
aws ec2 stop-instances --instance-ids i-0123456789abcdef0 --dry-run
aws ec2 stop-instances --instance-ids i-0123456789abcdef0
aws ec2 wait instance-stopped --instance-ids i-0123456789abcdef0
aws ec2 start-instances --instance-ids i-0123456789abcdef0
```

### CloudFormation (preferred way to create infrastructure)

```bash
# Preview changes without applying
aws cloudformation deploy \
  --stack-name demo-app \
  --template-file template.yaml \
  --parameter-overrides Env=dev InstanceType=t3.micro \
  --tags Project=demo Owner=platform Environment=dev \
  --capabilities CAPABILITY_NAMED_IAM \
  --no-execute-changeset

# Apply
aws cloudformation deploy --stack-name demo-app --template-file template.yaml \
  --tags Project=demo Owner=platform Environment=dev \
  --capabilities CAPABILITY_NAMED_IAM

aws cloudformation describe-stacks --stack-name demo-app \
  --query 'Stacks[0].[StackStatus,Outputs]'
aws cloudformation describe-stack-events --stack-name demo-app --max-items 20

# Teardown (single command removes everything in the stack)
aws cloudformation delete-stack --stack-name demo-app
aws cloudformation wait stack-delete-complete --stack-name demo-app
```

### Lambda

```bash
aws lambda list-functions --query 'Functions[].FunctionName' --output text
aws lambda invoke --function-name my-fn \
  --cli-binary-format raw-in-base64-out \
  --payload '{"key":"value"}' response.json && cat response.json
aws lambda update-function-code --function-name my-fn --zip-file fileb://function.zip
```

### CloudWatch Logs

```bash
aws logs describe-log-groups --log-group-name-prefix /aws/lambda/
aws logs tail /aws/lambda/my-fn --since 1h --follow
aws logs tail /aws/lambda/my-fn --since 30m --filter-pattern ERROR --format short
```

### IAM

```bash
aws iam list-roles --query 'Roles[].RoleName' --output text
aws iam get-role --role-name MyRole
aws iam list-attached-role-policies --role-name MyRole
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::123456789012:role/MyRole \
  --action-names s3:GetObject --resource-arns arn:aws:s3:::my-bucket/*
```

### Containers (ECR / EKS)

```bash
aws ecr get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
aws eks update-kubeconfig --name my-cluster --region us-east-1
```

### Finding Resources by Tag

```bash
aws resourcegroupstaggingapi get-resources \
  --tag-filters Key=Project,Values=demo \
  --query 'ResourceTagMappingList[].ResourceARN' --output text
```

More services (SSM, DynamoDB, SQS, SNS, Route 53, KMS, ...):
[Service Command Reference](references/services.md).

## Output, Filtering and Pagination

```bash
# JMESPath --query runs client-side AFTER all pages are fetched
aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text

# Server-side filters (--filters / --prefix) reduce data transferred; prefer them
aws ec2 describe-instances --filters Name=instance-type,Values=t3.micro

# Pagination is automatic. Limit total items and resume:
aws s3api list-objects-v2 --bucket my-bucket --max-items 100
aws s3api list-objects-v2 --bucket my-bucket --max-items 100 --starting-token <NextToken>
```

- `--output text` is tab-separated and ideal for shell loops; `json` is best for
  `jq`.
- Backticks inside `--query` are JMESPath literals; wrap the whole expression
  in single quotes in bash.

Details: [Query and Output](references/query-and-output.md).

## Passing Parameters

```bash
# Shorthand syntax
--tags Key=Project,Value=demo Key=Owner,Value=platform

# JSON inline (single-quote it in bash)
--tags '[{"Key":"Project","Value":"demo"}]'

# From file: file:// for text, fileb:// for binary
aws iam create-role --role-name MyRole --assume-role-policy-document file://trust.json
aws lambda update-function-code --function-name my-fn --zip-file fileb://fn.zip

# Whole request from a file
aws ec2 run-instances --generate-cli-skeleton input > req.json
aws ec2 run-instances --cli-input-json file://req.json --dry-run
```

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | `aws s3` command: one or more transfers failed |
| `2` | Command could not be parsed, or `aws s3`: some files skipped |
| `130` | Interrupted (Ctrl-C) |
| `252` | Invalid command syntax / unknown or missing parameter |
| `253` | Invalid environment or config (e.g. no credentials) |
| `254` | Command parsed fine but the AWS service returned an error |
| `255` | General catch-all error |

Script pattern:

```bash
if ! out=$(aws sts get-caller-identity --output json 2>&1); then
  echo "AWS auth failed: $out" >&2; exit 1
fi
```

## Pitfalls

- **Pager hangs**: v2 pipes output to `less`. Use `--no-cli-pager` or
  `AWS_PAGER=""`.
- **Wrong region**: resources "disappear" when the region differs. Pass
  `--region` explicitly in scripts. IAM, Route 53 and CloudFront are global.
- **`--dry-run` vs `--dryrun`**: EC2 uses `--dry-run`; `aws s3` uses `--dryrun`.
  Many services have neither; read `help` before destructive calls.
- **Lambda/Kinesis blobs**: v2 treats blob input as base64. Use
  `--cli-binary-format raw-in-base64-out` for plain JSON payloads.
- **`aws s3 sync --delete`** and **`aws s3 rm --recursive`** delete permanently
  unless versioning is enabled. Dry-run first.
- **`aws s3 rb --force`** deletes all objects then the bucket.
- **`file://` path** is relative to the current directory; JSON quoting breaks
  easily, so prefer files for policies.
- **`--query` is client-side**: it does not reduce API calls; combine with
  server-side filters on large accounts.
- **Expired SSO tokens** produce `Token has expired`/`ExpiredToken`; run
  `aws sso login --profile <name>`.
- **Secrets**: do not print secret values (Secrets Manager, SSM SecureString
  with `--with-decryption`) into the conversation; defer to the
  `aws-secrets-manager` skill.

Full guide: [Troubleshooting](references/troubleshooting.md).

## Reference Files

- [Global Options](references/global-options.md) - every global flag and pagination/skeleton options
- [Configuration](references/configuration.md) - profiles, SSO, roles, config keys, environment variables
- [Service Command Reference](references/services.md) - common commands per service
- [Query and Output](references/query-and-output.md) - JMESPath, formats, pagination, scripting
- [Troubleshooting](references/troubleshooting.md) - errors, exit codes, debugging

## See Also

- [AWS CLI v2 User Guide](https://docs.aws.amazon.com/cli/latest/userguide/)
- [AWS CLI Command Reference](https://awscli.amazonaws.com/v2/documentation/api/latest/index.html)
- [JMESPath](https://jmespath.org/)
