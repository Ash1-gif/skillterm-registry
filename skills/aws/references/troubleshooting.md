# AWS CLI Troubleshooting

## Quick Diagnostics

```bash
aws --version
aws configure list                       # profile, keys (masked), region, and their sources
aws configure list-profiles
aws sts get-caller-identity              # which identity is actually used
env | grep ^AWS_                         # env vars override profiles
aws sts get-caller-identity --debug 2>&1 | tail -n 50
```

## Exit Codes

| Code | Meaning | Typical action |
|------|---------|----------------|
| `0` | Success | |
| `1` | `aws s3`: one or more transfers failed | Re-run; check permissions/paths |
| `2` | Parse failure, or `aws s3`: files skipped | Check syntax; skipped files (e.g. unreadable/special files) |
| `130` | SIGINT | |
| `252` | Invalid syntax / unknown parameter | Read `aws <cmd> <sub> help` |
| `253` | Invalid environment/config | Fix credentials/profile/region |
| `254` | Service returned an error | Read the error code in stderr |
| `255` | General error | Use `--debug` |

## Common Issues

### `the following arguments are required: command`
Ran `aws` with no service. Use `aws <command> <subcommand>`; see `aws help`.

### Command hangs or shows `(END)`
Output went to the pager. Add `--no-cli-pager` or `export AWS_PAGER=""`.

### `Unable to locate credentials`
No credential source found. Run `aws configure list`, set `AWS_PROFILE` or
`--profile`, or `aws sso login --profile <name>`.

### `The SSO session associated with this profile has expired` / `Token has expired`
```bash
aws sso login --profile <name>
```

### `ExpiredToken` / `RequestExpired`
Temporary credentials expired, or the system clock is skewed. Refresh
credentials; check `date -u` / NTP.

### `You must specify a region`
```bash
aws configure set region us-east-1 --profile <name>
# or per command
aws ec2 describe-instances --region us-east-1
```

### Resources "missing"
Usually the wrong region or account. Check `aws sts get-caller-identity` and
`--region`. Global services: IAM, Route 53, CloudFront (ACM for CloudFront
certificates lives in `us-east-1`).

### `AccessDenied` / `UnauthorizedOperation`
- Confirm the identity with `get-caller-identity`.
- EC2 errors may include an encoded message:
  `aws sts decode-authorization-message --encoded-message <msg>` (requires
  `sts:DecodeAuthorizationMessage`).
- Test policies: `aws iam simulate-principal-policy --policy-source-arn <arn> --action-names <action>`.
- Consider SCPs, permission boundaries, resource policies (S3 bucket, KMS key).

### `DryRunOperation: Request would have succeeded, but DryRun flag is set`
Not a failure: the permission check passed. Remove `--dry-run` to execute.
(The command still exits non-zero.)

### `Invalid base64` on `lambda invoke`
Add `--cli-binary-format raw-in-base64-out`, or set
`cli_binary_format = raw-in-base64-out` in the profile.

### `Error parsing parameter ... Expected: '=', received ...`
Shorthand/JSON quoting problem. Single-quote JSON in bash, or move it to a file
and use `file://params.json`.

### `ThrottlingException` / `Rate exceeded`
Reduce concurrency, use `--page-size`, and set
`AWS_RETRY_MODE=adaptive` / `AWS_MAX_ATTEMPTS=10`.

### TLS / certificate errors behind a proxy
Use `--ca-bundle /path/ca.pem` or `AWS_CA_BUNDLE`. Avoid `--no-verify-ssl`.
Proxy settings come from `HTTPS_PROXY` / `HTTP_PROXY` / `NO_PROXY`.

### CloudFormation `No changes to deploy`
`deploy` found no diff. Use `--no-fail-on-empty-changeset` in CI.

### CloudFormation stack stuck in `ROLLBACK_COMPLETE`
Cannot be updated; inspect failures, then delete and redeploy:
```bash
aws cloudformation describe-stack-events --stack-name demo-app \
  --query 'StackEvents[?contains(ResourceStatus,`FAILED`)].[LogicalResourceId,ResourceStatusReason]' --output table
aws cloudformation delete-stack --stack-name demo-app
```

### `BucketNotEmpty` on delete
Empty the bucket first (versioned buckets also need old versions removed), or
let the owning CloudFormation stack handle cleanup. `aws s3 rb s3://b --force`
deletes current objects only.

### `ssm start-session` fails with plugin error
Install the Session Manager plugin; the instance also needs the SSM agent and
an instance profile with SSM permissions.

## Getting Help

- `aws help`, `aws <command> help`, `aws <command> <subcommand> help`
- [AWS CLI User Guide](https://docs.aws.amazon.com/cli/latest/userguide/)
- [AWS CLI GitHub issues](https://github.com/aws/aws-cli/issues)
