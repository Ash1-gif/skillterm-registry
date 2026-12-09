---
name: terraform
description: |
  HashiCorp Terraform CLI for infrastructure as code (IaC). It provisions, changes and destroys cloud
  and on-prem resources (AWS, Azure, GCP, Kubernetes and more) from declarative HCL (.tf) files.
  Use this skill to write or review Terraform configuration and to run init/plan/apply/destroy safely.
  It also covers remote state backends (S3, HCP Terraform), state locking, workspaces and importing
  existing resources (import blocks, terraform query). Other topics: refactoring with moved/removed
  blocks and terraform state mv/rm, saved plans in CI, provider lock files, terraform fmt/validate/test,
  and debugging with TF_LOG. Triggers on: terraform, tf, tfstate, tfvars, HCL, IaC, terraform plan,
  terraform apply, terraform init, terraform destroy, state lock, backend config, provider version,
  .terraform.lock.hcl, import existing resource, drift detection, HCP Terraform, Terraform Cloud.
metadata:
  version: "1.0.0"
  tool-version: "1.17.3"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[global options] <subcommand> [options] [args]"
  tags:
    - infrastructure-as-code
    - devops
    - cloud
---

# Terraform

Terraform reads declarative HCL configuration (`*.tf`), compares it with the recorded **state** and the real infrastructure, and then makes changes through **providers**. The core loop is `init` → `plan` → `apply`. Almost every risky action can be previewed first with `plan`, a saved plan file, or `-dry-run`.

## Key Concepts

- **Working directory**: the folder that holds the `.tf` files (the root module). `terraform init` creates `.terraform/` there and writes `.terraform.lock.hcl`.
- **State**: a mapping from resource addresses (such as `aws_instance.web`) to real objects. It can be local (`terraform.tfstate`) or stored in a remote **backend** (S3, HCP Terraform, and others). State can hold secrets in plain text.
- **Providers**: plugins (such as `hashicorp/aws`). The versions you pick are pinned in `.terraform.lock.hcl`. Commit this file.
- **Resource address**: `TYPE.NAME`, `module.NAME.TYPE.NAME`, `TYPE.NAME[0]`, `TYPE.NAME["key"]`. Quote these in the shell.
- **Workspaces**: separate state instances that share one configuration.

## Installation

```bash
# macOS
brew tap hashicorp/tap
brew install hashicorp/tap/terraform

# Ubuntu/Debian
wget -O - https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(grep -oP '(?<=UBUNTU_CODENAME=).*' /etc/os-release || lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
sudo apt update && sudo apt install terraform

# RHEL/CentOS
sudo yum install -y yum-utils
sudo yum-config-manager --add-repo https://rpm.releases.hashicorp.com/RHEL/hashicorp.repo
sudo yum -y install terraform

# Verify
terraform -version
terraform -install-autocomplete   # bash/zsh tab completion
```

Windows and other platforms: download the zip from https://developer.hashicorp.com/terraform/install.

## Authentication

Terraform does not have one login of its own. **Each provider handles its own credentials**, usually through the cloud's standard environment variables or config files. Never hard-code credentials in `.tf` files.

```bash
# AWS provider: uses the standard AWS credential chain
export AWS_PROFILE=dev            # or AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY / AWS_SESSION_TOKEN
export AWS_REGION=us-east-1

# HCP Terraform / Terraform Enterprise (remote runs, private registry)
terraform login                   # interactive, opens a browser; defaults to app.terraform.io
terraform login tfe.example.com
terraform logout

# Non-interactive token for a host (CI): TF_TOKEN_<hostname with dots as underscores>
export TF_TOKEN_app_terraform_io="<token>"
```

`terraform login` stores the token in plain text in `credentials.tfrc.json`. See [configuration](references/configuration.md).

## Global Syntax

```bash
terraform [global options] <subcommand> [options] [args]
terraform -chdir=envs/prod plan      # -chdir MUST come before the subcommand
terraform plan -help                 # help for one subcommand
```

## Core Workflow

```bash
terraform init                         # download providers/modules, configure backend
terraform fmt -recursive               # canonical formatting
terraform validate                     # syntax and internal consistency (needs init)
terraform plan -out=tfplan             # preview and save the exact plan
terraform show tfplan                  # review the saved plan
terraform apply tfplan                 # apply exactly what was reviewed (no prompt)
```

Without a plan file, `terraform apply` builds a fresh plan and asks for `yes` before it changes anything.

## Common Operations

### Initialize

```bash
terraform init                                   # first run, or after adding providers/modules/backend
terraform init -upgrade                          # move to newest provider/module versions allowed by constraints
terraform init -backend=false                    # skip backend (for validate/lint in CI)
terraform init -reconfigure                      # re-init backend, ignore existing backend config (no migration)
terraform init -migrate-state                    # copy existing state to a newly configured backend
terraform init -backend-config=backend.hcl       # partial backend config from file
terraform init -backend-config="bucket=my-bucket" -backend-config="key=app/terraform.tfstate"
terraform init -lockfile=readonly                # fail rather than change .terraform.lock.hcl
```

### Plan

```bash
terraform plan                                   # show proposed changes
terraform plan -out=tfplan                       # save for a later apply
terraform plan -var 'region=us-west-2' -var-file=prod.tfvars
terraform plan -destroy                          # preview a full destroy
terraform plan -refresh-only                     # detect drift only; propose updating state
terraform plan -replace='aws_instance.web'       # force recreate of one instance
terraform plan -target='module.network'          # exceptional use only, see pitfalls
terraform plan -detailed-exitcode                # 0 = no changes, 1 = error, 2 = changes present
terraform plan -refresh=false                    # faster; skips sync with real infra
terraform plan -minimal-refresh                  # only refresh resources with proposed changes
terraform plan -parallelism=5                    # default is 10
terraform plan -json                             # machine-readable streaming output
```

### Apply

```bash
terraform apply                                  # plan + interactive confirmation
terraform apply tfplan                           # apply saved plan; no prompt, no extra planning flags allowed
terraform apply -auto-approve                    # NO confirmation; only for non-critical or CI-gated runs
terraform apply -refresh-only                    # accept drift into state (replaces deprecated `terraform refresh`)
terraform apply -replace='aws_instance.web[0]'   # replaces deprecated `terraform taint`
terraform apply -lock-timeout=5m                 # wait for a busy state lock
```

### Destroy (destructive)

```bash
terraform plan -destroy -out=destroy.tfplan      # ALWAYS preview first
terraform show destroy.tfplan
terraform apply destroy.tfplan                   # executes the reviewed destroy
terraform destroy                                # same as `apply -destroy`; prompts for 'yes'
terraform destroy -target='aws_instance.tmp'     # destroy one resource (and its dependents)
```

### Inspect state and outputs

```bash
terraform state list                             # every managed address
terraform state list 'module.vpc'                # filter by address prefix
terraform state show 'aws_instance.web'          # attributes of one resource
terraform show                                   # current state, human readable
terraform show -json tfplan > plan.json          # plan as JSON (sensitive values appear in plain text!)
terraform output                                 # all root outputs (sensitive ones redacted)
terraform output -raw instance_ip                # bare string for shell scripts
terraform output -json | jq -r '.vpc_id.value'
```

### Evaluate expressions

```bash
echo 'cidrsubnet("10.0.0.0/16", 8, 2)' | terraform console
terraform console -plan                          # evaluate against planned values
```

### Workspaces

```bash
terraform workspace list
terraform workspace show
terraform workspace new staging
terraform workspace select -or-create staging
terraform workspace delete staging               # must not be current and must have empty state
```

`workspace delete -force` drops a workspace that still tracks resources. Those resources become **unmanaged** ("dangling").

### Import existing infrastructure

Prefer **import blocks** (reviewable in plan, works in CI) over the legacy CLI command:

```hcl
# imports.tf
import {
  to = aws_s3_bucket.logs
  id = "my-existing-logs-bucket"
}
```

```bash
terraform plan -generate-config-out=generated.tf   # writes resource blocks for imports lacking config
# review/edit generated.tf, then:
terraform apply
```

Legacy one-off import (changes state immediately, without a plan):

```bash
terraform import 'aws_instance.web' i-abcd1234
terraform import 'module.app.aws_instance.web["blue"]' i-abcd1234
```

Bulk discovery (1.14+): define `list` blocks in `*.tfquery.hcl`, then run `terraform query -generate-config-out=to-import/generated.tf`.

### Refactor without destroying

Use config blocks rather than state surgery where possible (details in [state and refactoring](references/state-and-refactoring.md)):

```hcl
moved {
  from = aws_instance.web
  to   = module.app.aws_instance.web
}

removed {
  from = aws_instance.legacy
  lifecycle {
    destroy = false   # stop managing; keep the real object
  }
}
```

The CLI equivalents always write a backup. Preview them with `-dry-run`:

```bash
terraform state mv -dry-run 'aws_instance.a' 'aws_instance.b'
terraform state mv 'aws_instance.a' 'aws_instance.b'
terraform state rm -dry-run 'aws_instance.legacy'
terraform state pull > state-backup-$(date +%Y%m%d%H%M%S).tfstate   # manual backup of remote state
```

### Providers and lock file

```bash
terraform providers                              # provider requirements tree
terraform providers lock -platform=linux_amd64 -platform=darwin_arm64 -platform=windows_amd64
terraform version -json
```

### Test

```bash
terraform test                                   # runs tests/*.tftest.hcl; CAN create real (billable) infra
terraform test -filter=tests/basic.tftest.hcl -verbose
terraform test -junit-xml=results.xml
```

## Options Reference (most used)

| Option | Commands | Meaning |
|--------|----------|---------|
| `-chdir=DIR` | global | Run in DIR (must precede subcommand) |
| `-out=FILE` | plan | Save plan for `apply FILE` |
| `-var 'k=v'` / `-var-file=F` | plan, apply, destroy, import, validate, test, console | Set input variables (repeatable; later wins) |
| `-target=ADDR` | plan, apply, destroy | Limit graph to ADDR plus its dependencies |
| `-replace=ADDR` | plan, apply | Force replacement |
| `-destroy` / `-refresh-only` | plan, apply | Planning modes |
| `-refresh=false` | plan, apply | Skip refreshing remote objects |
| `-auto-approve` | apply, destroy | Skip confirmation |
| `-input=false` | most | Never prompt; fail instead |
| `-lock=false` / `-lock-timeout=D` | state-touching cmds | Locking control (`-lock=false` is dangerous) |
| `-parallelism=N` | plan, apply, import, test | Concurrent ops (default 10) |
| `-detailed-exitcode` | plan | Exit 2 when changes are present |
| `-json` / `-no-color` | most | Machine output / plain output |
| `-generate-config-out=PATH` | plan, query | Generate HCL for import targets |

Full catalogue: [references/commands.md](references/commands.md).

## Variable Input and Precedence

Lowest to highest: `TF_VAR_name` env vars → `terraform.tfvars` → `terraform.tfvars.json` → `*.auto.tfvars(.json)` (alphabetical) → `-var` / `-var-file` on the command line (in the order given).

```bash
export TF_VAR_instance_type=t3.small
terraform plan -var='tags={"env":"dev","owner":"team-a"}'   # complex values: single-quote the whole arg
terraform plan -var='azs=["us-east-1a","us-east-1b"]'
```

If a required variable has no value, Terraform prompts for it. In scripts, add `-input=false` so the run fails fast.

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `TF_LOG` | Log level to stderr: `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR` |
| `TF_LOG_PATH` | Write logs to a file |
| `TF_INPUT` | `false`/`0` disables prompts |
| `TF_VAR_<name>` | Value for input variable `<name>` |
| `TF_CLI_ARGS` / `TF_CLI_ARGS_<cmd>` | Extra args for all / one subcommand (such as `TF_CLI_ARGS_plan`) |
| `TF_DATA_DIR` | Replace `.terraform` per-directory data location |
| `TF_WORKSPACE` | Select workspace without `workspace select` |
| `TF_IN_AUTOMATION` | Any non-empty value; trims "next step" hints in CI output |
| `TF_CLI_CONFIG_FILE` | Path to CLI config (`*.tfrc`) |
| `TF_PLUGIN_CACHE_DIR` | Shared provider cache directory |
| `TF_TOKEN_<host>` | API token for a host (dots become `_`) |
| `TF_REGISTRY_CLIENT_TIMEOUT` | Registry timeout (default 10s) |

## Safety Rules for Agents

1. **Never run `apply`, `destroy`, `import`, `state mv/rm`, `force-unlock` or `workspace delete -force` without explicit user approval.** Run and show `plan` (or `-dry-run`) first.
2. Use `plan -out=tfplan`, then `apply tfplan`, so that what gets applied is exactly what was reviewed. Saved plans cannot take `-var`, `-target` or `-destroy`. Those choices are baked into the file.
3. Read the plan summary line (`Plan: X to add, Y to change, Z to destroy`). Look for `# forces replacement` and `must be replaced`, because these mean destroy-then-create and can cause data loss.
4. Before billable creates, tell the user about likely cost and the teardown command (`terraform plan -destroy -out=d.tfplan && terraform apply d.tfplan`).
5. Keep all resources in a named, tracked configuration with remote state. Add tags (for AWS: provider `default_tags`) so nothing ends up orphaned.
6. Don't use `-auto-approve` interactively. Don't use `-lock=false` on shared state.
7. Treat state, plan files and `show -json` / `output -json` output as **secret-bearing**. Don't paste them into chat or logs.
8. Never put secrets in `.tf` or committed `.tfvars`. Mark variables `sensitive = true` and supply them through env vars or a secrets manager.

## Common Pitfalls

- **Forgetting `init`**: errors such as "Missing required provider", "Module not installed" or "Backend initialization required" mean you need to run `terraform init` (add `-upgrade` after changing version constraints).
- **Global flag position**: `terraform plan -chdir=x` is wrong. Use `terraform -chdir=x plan`.
- **Unquoted addresses**: `aws_instance.web["a"]` and `[0]` get mangled by the shell, so wrap them in single quotes. In PowerShell, escape the inner double quotes.
- **`-target` habit**: it is meant for recovering from errors. Overusing it leaves the config and the infrastructure out of step.
- **Deprecated commands**: `taint` → `apply -replace=ADDR`. `refresh` → `apply -refresh-only`.
- **`.terraform.lock.hcl` platform mismatch** in CI: run `terraform providers lock -platform=...` for every OS/arch you use and commit the result.
- **Changing a backend** without `-migrate-state` (to copy state) or `-reconfigure` (to start fresh) makes init fail. Choosing the wrong one can strand state.
- **`terraform test` and `plan -generate-config-out`** touch real infrastructure or read it. Tests create real resources and try to destroy them afterwards.
- **`output -raw`** works only with strings, numbers and booleans. Use `-json` for maps and lists.
- **Ephemeral values** are never written to state, and `terraform output` omits them.

## Debugging

```bash
TF_LOG=DEBUG TF_LOG_PATH=./tf-debug.log terraform plan
terraform validate -json
terraform force-unlock <LOCK_ID>     # only when sure no other run holds the lock
```

More fixes: [references/troubleshooting.md](references/troubleshooting.md).

## Reference Files

- [references/commands.md](references/commands.md): every subcommand with its options
- [references/state-and-refactoring.md](references/state-and-refactoring.md): backends, locking, state commands, moved/removed/import blocks
- [references/automation.md](references/automation.md): CI/CD patterns, exit codes, plan JSON, GitHub Actions
- [references/configuration.md](references/configuration.md): HCL project layout, providers, version pinning, CLI config file
- [references/troubleshooting.md](references/troubleshooting.md): common errors and fixes

## See Also

- CLI docs: https://developer.hashicorp.com/terraform/cli/commands
- Language docs: https://developer.hashicorp.com/terraform/language
- Provider registry: https://registry.terraform.io
- Install: https://developer.hashicorp.com/terraform/install
