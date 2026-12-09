# Query, Output and Pagination

## Output Formats (`--output`)

| Format | Best for |
|--------|----------|
| `json` | Default; piping to `jq`; exact structure |
| `text` | Shell loops, `cut`, `awk`; tab-separated |
| `table` | Human reading |
| `yaml` | Human reading, config-like output |
| `yaml-stream` | Streams YAML as pages arrive (large result sets) |

## JMESPath `--query` Cheat Sheet

```bash
# Select a field
--query 'Stacks[0].StackStatus'

# Flatten nested lists
--query 'Reservations[].Instances[].InstanceId'

# Multi-select list (one row per item in text/table)
--query 'Reservations[].Instances[].[InstanceId,State.Name]'

# Multi-select hash (named columns)
--query 'Reservations[].Instances[].{Id:InstanceId,State:State.Name}'

# Filter (backticks are JSON literals)
--query 'Reservations[].Instances[?State.Name==`running`].InstanceId'

# Functions
--query 'length(Buckets)'
--query 'sort_by(Images,&CreationDate)[-1].ImageId'
--query 'Roles[?starts_with(RoleName,`demo`)].RoleName'
--query 'Functions[?contains(FunctionName,`api`)].FunctionName'

# Pull a tag value
--query 'Reservations[].Instances[].Tags[?Key==`Name`].Value | []'

# Pipe to stop projection, then index
--query 'Reservations[].Instances[] | [0].InstanceId'
```

Quoting: in bash wrap the whole expression in single quotes so backticks and
`$` are not interpreted by the shell.

## Client-Side vs Server-Side Filtering

- `--query` runs on the client after all pages are downloaded.
- Service parameters such as `--filters` (EC2), `--prefix` (s3api),
  `--log-group-name-prefix` (logs), `--stack-status-filter` (CloudFormation)
  filter on the server and are faster on large accounts.
- Combine both: server-side to shrink data, `--query` to shape output.

## Pagination

The CLI follows `NextToken`/markers automatically and returns all results.

```bash
# Limit total results, get a token to resume
aws iam list-roles --max-items 50
aws iam list-roles --max-items 50 --starting-token eyJNYXJrZXIiOi...

# Smaller underlying pages (helps with throttling/timeouts); same total
aws s3api list-objects-v2 --bucket my-bucket --page-size 100

# First page only
aws ec2 describe-instances --no-paginate
```

## Scripting Patterns

```bash
# Loop over IDs (text output is tab-separated; tr to newlines)
for id in $(aws ec2 describe-instances \
    --filters Name=tag:Project,Values=demo \
    --query 'Reservations[].Instances[].InstanceId' --output text); do
  echo "$id"
done

# Capture a single value
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION=$(aws configure get region)

# JSON + jq
aws ec2 describe-instances --output json | jq -r '.Reservations[].Instances[].InstanceId'

# Fail fast in scripts
set -euo pipefail
export AWS_PAGER=""
```

`--output text` prints `None` for missing values; check for it explicitly.

## Waiters

Waiters poll until a resource reaches a state, then exit 0 (or non-zero on
timeout/failure):

```bash
aws ec2 wait instance-running --instance-ids i-0abc
aws cloudformation wait stack-create-complete --stack-name demo-app
aws cloudformation wait stack-update-complete --stack-name demo-app
aws lambda wait function-updated --function-name my-fn
aws ecs wait services-stable --cluster c --services s
```

List waiters for a service with `aws <command> wait help`.

## Skeletons

```bash
aws ec2 run-instances --generate-cli-skeleton input > req.json      # JSON input template
aws ec2 run-instances --generate-cli-skeleton yaml-input > req.yaml
aws ec2 run-instances --generate-cli-skeleton output                # sample output shape
aws ec2 run-instances --cli-input-json file://req.json --dry-run
```
