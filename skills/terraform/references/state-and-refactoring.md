# State, Backends and Refactoring

## Remote Backend (S3 example)

```hcl
terraform {
  backend "s3" {
    bucket       = "my-org-tfstate"
    key          = "app/prod/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true    # native S3 locking (default false)
  }
}
```

- DynamoDB-based locking (`dynamodb_table`) is **deprecated**. Switch to `use_lockfile = true`. Both can run side by side while you migrate.
- Turn on bucket versioning so you can recover earlier state versions.
- Backend blocks cannot reference variables. Use **partial configuration** instead:

```hcl
# envs/prod.backend.hcl
bucket = "my-org-tfstate"
key    = "app/prod/terraform.tfstate"
region = "us-east-1"
```

```bash
terraform init -backend-config=envs/prod.backend.hcl
terraform init -backend-config="key=app/dev/terraform.tfstate"
```

### HCP Terraform

```hcl
terraform {
  cloud {
    organization = "my-org"
    workspaces {
      name = "app-prod"
    }
  }
}
```

Run `terraform login` once, or set `TF_TOKEN_app_terraform_io` in CI.

## Changing Backends

```bash
# Keep state: copy it to the new backend
terraform init -migrate-state
# Non-interactive migration
terraform init -migrate-state -force-copy
# Start clean without migrating (existing state stays where it was)
terraform init -reconfigure
```

Back up state before migrating: `terraform state pull > pre-migration.tfstate`.

## State Locking

Operations that write state take a lock. If a run crashes, the lock can stay behind:

```text
Error acquiring the state lock ... Lock Info: ID: 1b2c3d...
```

1. Confirm that no other plan or apply is running (check CI pipelines and teammates).
2. `terraform force-unlock 1b2c3d...` (add `-force` to skip the prompt).

Use `-lock-timeout=5m` to wait instead of failing. Do not use `-lock=false` on shared state.

## Inspecting State

```bash
terraform state list
terraform state list 'module.network'
terraform state list -id=i-0abc123              # which address manages this ID?
terraform state show 'aws_s3_bucket.logs'
terraform state pull > backup.tfstate            # full JSON snapshot (contains secrets)
```

## Refactoring: Prefer Config Blocks

Config blocks show up in `plan`, go through code review, and apply the same way in every workspace or environment.

### `moved` (rename, move into a module, add count/for_each)

```hcl
moved {
  from = aws_instance.web
  to   = aws_instance.app
}

moved {
  from = aws_instance.app
  to   = module.compute.aws_instance.app
}

moved {
  from = aws_instance.worker
  to   = aws_instance.worker["primary"]
}
```

`terraform plan` should then report `has moved to` with **0 to destroy**. Leave the `moved` blocks in place until every environment has applied them.

### `removed` (stop managing without destroying)

```hcl
removed {
  from = aws_instance.legacy
  lifecycle {
    destroy = false
  }
}
```

Delete the matching `resource` block at the same time.

### `import` blocks

```hcl
import {
  to = aws_iam_role.ci
  id = "ci-deploy-role"
}

resource "aws_iam_role" "ci" {
  name = "ci-deploy-role"
  # ...
}
```

Or let Terraform write the resource block:

```bash
terraform plan -generate-config-out=generated.tf   # file must not exist yet
# edit generated.tf (remove computed/conflicting attrs), then
terraform plan    # should show "1 to import, 0 to add, 0 to change, 0 to destroy"
terraform apply
```

The ID format depends on the resource type. Check the provider docs' "Import" section for each resource.

### `terraform query` (bulk discovery, 1.14+)

Write `list` blocks in a `*.tfquery.hcl` file, then:

```bash
terraform query                                          # show discovered resources
terraform query -generate-config-out=to-import/main.tf   # write import + resource blocks
terraform query -json -var 'env=prod'
```

## Refactoring: CLI State Surgery

Use this when config blocks won't work (one-off fixes, splitting state). Every modifying `state` command writes a backup, and you cannot turn that off. Preview first:

```bash
terraform state mv -dry-run 'aws_instance.a' 'aws_instance.b'
terraform state mv 'aws_instance.a' 'aws_instance.b'
terraform state mv 'packet_device.worker[0]' 'packet_device.helper[0]'
terraform state mv 'aws_instance.w["old"]' 'aws_instance.w["new"]'
terraform state mv 'aws_instance.web' 'module.app.aws_instance.web'

terraform state rm -dry-run 'module.old'
terraform state rm 'aws_instance.legacy'           # the real object keeps existing, unmanaged

terraform state replace-provider registry.terraform.io/-/aws registry.terraform.io/hashicorp/aws
```

After any state surgery, run `terraform plan` and confirm there are no unexpected creates or destroys. Tell teammates about it, because concurrent runs against old code will undo the change.

## Workspaces vs Separate Directories

- CLI workspaces give each environment its own state while sharing the same backend and config. Inside config, `terraform.workspace` gives the current name.
- For strongly isolated environments (different accounts or credentials), many teams use separate root directories or a separate backend `key` for each environment, chosen with `-backend-config`.

## Drift Detection

```bash
terraform plan -refresh-only                 # show what changed outside Terraform
terraform apply -refresh-only                # accept the drift into state (no infra change)
terraform plan -detailed-exitcode            # exit 2 if config and reality differ
```
