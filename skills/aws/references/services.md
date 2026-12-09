# AWS CLI Service Command Reference

Frequently used commands grouped by service. Confirm parameters with
`aws <command> <subcommand> help`. Add `--no-cli-pager` in scripts.

## STS

```bash
aws sts get-caller-identity
aws sts get-caller-identity --query Arn --output text
aws sts decode-authorization-message --encoded-message <msg>   # decode some AccessDenied details
```

## S3 High-Level (`aws s3`)

| Command | Purpose |
|---------|---------|
| `ls [s3://bucket/prefix]` | List buckets or objects |
| `cp SRC DST` | Copy local<->S3 or S3<->S3 |
| `mv SRC DST` | Move (copy then delete source) |
| `rm s3://...` | Delete objects |
| `sync SRC DST` | Copy only changed files |
| `mb s3://bucket` | Make bucket |
| `rb s3://bucket` | Remove empty bucket (`--force` deletes contents first) |
| `presign s3://bucket/key` | Pre-signed GET URL |

Common flags: `--recursive`, `--dryrun`, `--exclude PATTERN`, `--include PATTERN`,
`--delete` (sync), `--size-only`, `--exact-timestamps`, `--storage-class`,
`--sse`, `--sse-kms-key-id`, `--content-type`, `--cache-control`,
`--human-readable`, `--summarize`, `--expires-in` (presign).

```bash
# Filters apply in order; later ones win
aws s3 cp ./logs s3://my-bucket/logs/ --recursive --exclude "*" --include "*.gz"
aws s3 sync ./build s3://my-bucket/ --delete --cache-control max-age=300 --dryrun
aws s3 cp s3://src-bucket/key s3://dst-bucket/key
aws s3 cp - s3://my-bucket/stream.txt < input.txt     # upload from stdin
aws s3 cp s3://my-bucket/file.txt -                    # download to stdout
```

## S3 Low-Level (`aws s3api`)

```bash
aws s3api list-objects-v2 --bucket my-bucket --prefix logs/ --query 'Contents[].Key'
aws s3api head-object --bucket my-bucket --key path/file.txt
aws s3api get-bucket-versioning --bucket my-bucket
aws s3api get-bucket-location --bucket my-bucket
aws s3api put-bucket-tagging --bucket my-bucket \
  --tagging 'TagSet=[{Key=Project,Value=demo},{Key=Owner,Value=platform}]'
aws s3api put-public-access-block --bucket my-bucket \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

`create-bucket` outside `us-east-1` requires
`--create-bucket-configuration LocationConstraint=<region>`. Prefer IaC.

## EC2

```bash
aws ec2 describe-instances --instance-ids i-0123456789abcdef0
aws ec2 describe-instances --filters "Name=tag:Name,Values=web-*"
aws ec2 describe-vpcs --query 'Vpcs[].[VpcId,CidrBlock,IsDefault]' --output table
aws ec2 describe-subnets --filters Name=vpc-id,Values=vpc-0abc
aws ec2 describe-security-groups --group-ids sg-0abc
aws ec2 describe-images --owners amazon --filters "Name=name,Values=al2023-ami-*-x86_64" \
  --query 'sort_by(Images,&CreationDate)[-1].ImageId' --output text

# State changes (dry-run first)
aws ec2 start-instances --instance-ids i-0abc --dry-run
aws ec2 stop-instances --instance-ids i-0abc
aws ec2 reboot-instances --instance-ids i-0abc
aws ec2 terminate-instances --instance-ids i-0abc --dry-run   # irreversible when run for real

# Waiters
aws ec2 wait instance-running --instance-ids i-0abc
aws ec2 wait instance-terminated --instance-ids i-0abc

# Tags on create (prefer IaC for real workloads)
aws ec2 run-instances --image-id ami-0abc --instance-type t3.micro --count 1 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Project,Value=demo},{Key=Owner,Value=platform}]' \
  --dry-run

aws ec2 create-tags --resources i-0abc --tags Key=Environment,Value=dev
```

## CloudFormation

```bash
aws cloudformation validate-template --template-body file://template.yaml
aws cloudformation package --template-file template.yaml \
  --s3-bucket my-artifacts --output-template-file packaged.yaml
aws cloudformation deploy --stack-name demo-app --template-file packaged.yaml \
  --parameter-overrides Env=dev --tags Project=demo Owner=platform \
  --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM --no-execute-changeset
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE
aws cloudformation describe-stacks --stack-name demo-app --query 'Stacks[0].Outputs'
aws cloudformation describe-stack-events --stack-name demo-app \
  --query 'StackEvents[?contains(ResourceStatus,`FAILED`)].[LogicalResourceId,ResourceStatusReason]'
aws cloudformation list-stack-resources --stack-name demo-app
aws cloudformation detect-stack-drift --stack-name demo-app
aws cloudformation delete-stack --stack-name demo-app
aws cloudformation wait stack-delete-complete --stack-name demo-app
```

`deploy` exits non-zero with "No changes to deploy" when nothing changed; add
`--no-fail-on-empty-changeset` in CI.

## Lambda

```bash
aws lambda list-functions --query 'Functions[].[FunctionName,Runtime]' --output table
aws lambda get-function-configuration --function-name my-fn
aws lambda invoke --function-name my-fn --cli-binary-format raw-in-base64-out \
  --payload file://event.json out.json
aws lambda invoke --function-name my-fn --invocation-type Event out.json   # async
aws lambda update-function-code --function-name my-fn --zip-file fileb://fn.zip
aws lambda wait function-updated --function-name my-fn
```

## CloudWatch Logs

```bash
aws logs tail /aws/lambda/my-fn --follow --since 10m
aws logs tail /aws/ecs/my-service --since 2h --filter-pattern '"Exception"'
aws logs filter-log-events --log-group-name /aws/lambda/my-fn \
  --filter-pattern ERROR --start-time $(($(date +%s) - 3600))000
aws logs put-retention-policy --log-group-name /aws/lambda/my-fn --retention-in-days 14
```

`--start-time`/`--end-time` on `filter-log-events` are epoch **milliseconds**.

## IAM

```bash
aws iam list-users --query 'Users[].UserName'
aws iam list-roles --query 'Roles[?starts_with(RoleName,`demo`)].Arn'
aws iam get-role --role-name MyRole --query 'Role.AssumeRolePolicyDocument'
aws iam list-attached-role-policies --role-name MyRole
aws iam list-role-policies --role-name MyRole              # inline policies
aws iam get-policy-version --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess --version-id v1
aws iam create-role --role-name MyRole --assume-role-policy-document file://trust.json \
  --tags Key=Project,Value=demo
aws iam attach-role-policy --role-name MyRole --policy-arn arn:aws:iam::aws:policy/ReadOnlyAccess
```

IAM is global; `--region` is not needed.

## ECR

```bash
aws ecr describe-repositories --query 'repositories[].repositoryUri'
aws ecr get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin 123456789012.dkr.ecr.us-east-1.amazonaws.com
aws ecr list-images --repository-name my-repo
```

## EKS / ECS

```bash
aws eks list-clusters
aws eks describe-cluster --name my-cluster --query 'cluster.status'
aws eks update-kubeconfig --name my-cluster --region us-east-1 --alias my-cluster

aws ecs list-clusters
aws ecs list-services --cluster my-cluster
aws ecs describe-services --cluster my-cluster --services my-svc
aws ecs update-service --cluster my-cluster --service my-svc --force-new-deployment
aws ecs wait services-stable --cluster my-cluster --services my-svc
```

## SSM

```bash
aws ssm start-session --target i-0abc          # requires the Session Manager plugin
aws ssm describe-instance-information
aws ssm get-parameter --name /app/dev/feature-flag --query Parameter.Value --output text
aws ssm get-parameters-by-path --path /app/dev/ --recursive --query 'Parameters[].Name'
aws ssm send-command --instance-ids i-0abc --document-name AWS-RunShellScript \
  --parameters 'commands=["uptime"]'
```

Do not use `--with-decryption` to read SecureString secrets into the
conversation; use the `aws-secrets-manager` skill workflow for secrets.

## DynamoDB

```bash
aws dynamodb list-tables
aws dynamodb describe-table --table-name my-table
aws dynamodb get-item --table-name my-table --key '{"pk":{"S":"user#1"}}'
aws dynamodb query --table-name my-table \
  --key-condition-expression "pk = :pk" \
  --expression-attribute-values '{":pk":{"S":"user#1"}}'
aws dynamodb put-item --table-name my-table \
  --item '{"pk":{"S":"user#1"},"name":{"S":"Alice"}}'
```

`scan` reads the entire table and consumes capacity; use `--max-items` and avoid
on large tables.

## SQS / SNS

```bash
aws sqs list-queues
aws sqs get-queue-attributes --queue-url <url> --attribute-names ApproximateNumberOfMessages
aws sqs send-message --queue-url <url> --message-body '{"hello":"world"}'
aws sqs receive-message --queue-url <url> --max-number-of-messages 10
aws sqs purge-queue --queue-url <url>          # destructive, deletes all messages

aws sns list-topics
aws sns publish --topic-arn <arn> --message "test"
```

## Route 53 / ACM / KMS

```bash
aws route53 list-hosted-zones
aws route53 list-resource-record-sets --hosted-zone-id Z0123
aws acm list-certificates --region us-east-1
aws kms list-aliases
```

## Tagging and Inventory

```bash
aws resourcegroupstaggingapi get-resources --tag-filters Key=Project,Values=demo
aws resourcegroupstaggingapi get-resources --resource-type-filters ec2:instance
aws resourcegroupstaggingapi tag-resources --resource-arn-list <arn> --tags Project=demo
```

## Cost

```bash
aws ce get-cost-and-usage \
  --time-period Start=2026-11-01,End=2026-12-01 \
  --granularity MONTHLY --metrics UnblendedCost \
  --group-by Type=TAG,Key=Project
```

Cost Explorer API calls are billed per request.
