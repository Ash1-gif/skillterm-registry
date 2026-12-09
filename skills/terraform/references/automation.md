# Running Terraform in Automation / CI

## Principles

- Set `TF_IN_AUTOMATION=1` to drop "next step" hints from the output.
- Always pass `-input=false`, or set `TF_INPUT=0`, so that missing values cause a failure rather than a hang.
- Save the plan, review or approve it, then apply **that exact file**.
- Use a remote backend that supports locking. Never run concurrent applies against the same state.
- Supply credentials through environment variables or OIDC, never in files that end up in state or the repository.
- Only use `-auto-approve` where a human gate already exists, or for non-critical infrastructure.

## Canonical Pipeline

```bash
export TF_IN_AUTOMATION=1
terraform init -input=false -lockfile=readonly
terraform fmt -check -recursive
terraform validate
terraform plan -input=false -out=tfplan
terraform show -no-color tfplan > plan.txt        # for PR comment / review
# --- approval gate ---
terraform apply -input=false tfplan
```

When plan and apply run on different machines, archive the whole working directory (including `.terraform/` and `tfplan`). Restore it at the **same absolute path** before you apply.

## Exit Codes

| Command | Codes |
|---------|-------|
| `plan -detailed-exitcode` | 0 = no changes, 1 = error, 2 = changes present |
| `fmt -check` | 0 = formatted, non-zero = needs formatting |
| most commands | 0 = success, 1 = error |

```bash
set +e
terraform plan -input=false -detailed-exitcode -out=tfplan
rc=$?
set -e
case $rc in
  0) echo "No changes" ;;
  2) echo "Changes detected" ;;
  *) echo "Plan failed"; exit 1 ;;
esac
```

## Machine-Readable Plans

```bash
terraform show -json tfplan > plan.json
# count actions
jq '[.resource_changes[] | .change.actions | join(",")] | group_by(.) | map({(.[0]): length}) | add' plan.json
# fail if anything would be deleted
jq -e '[.resource_changes[] | select(.change.actions | index("delete"))] | length == 0' plan.json
```

`plan.json` holds sensitive values in plain text. Treat it as a secret artifact.

## Passing Arguments Globally

```bash
export TF_CLI_ARGS_plan="-parallelism=5 -compact-warnings"
export TF_CLI_ARGS_apply="-parallelism=5"
export TF_VAR_environment=prod
```

## Provider Caching and Lock Files

```bash
mkdir -p "$HOME/.terraform.d/plugin-cache"
export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"

# Make the lock file valid for all CI and dev platforms, then commit it
terraform providers lock -platform=linux_amd64 -platform=linux_arm64 -platform=darwin_arm64 -platform=windows_amd64

# Air-gapped: pre-download into a mirror
terraform providers mirror ./mirror
terraform init -plugin-dir=./mirror
```

## GitHub Actions Example

```yaml
jobs:
  terraform:
    runs-on: ubuntu-latest
    permissions:
      id-token: write     # for cloud OIDC auth
      contents: read
    env:
      TF_IN_AUTOMATION: "1"
      TF_INPUT: "0"
    steps:
      - uses: actions/checkout@v4
      - uses: hashicorp/setup-terraform@v3
        with:
          terraform_version: 1.17.3
      # configure cloud credentials here (e.g. OIDC role assumption)
      - run: terraform init -lockfile=readonly
      - run: terraform fmt -check -recursive
      - run: terraform validate
      - run: terraform plan -out=tfplan
      - run: terraform apply tfplan
        if: github.ref == 'refs/heads/main' && github.event_name == 'push'
```

Use protected environments (required reviewers) for the apply job in production.

## Pull-Request Plans

```bash
terraform plan -input=false -lock-timeout=5m -no-color
```

A plan without `-out` is thrown away, but it still refreshes and takes the lock. Use `-lock-timeout` so it waits rather than fails.

## Running Tests in CI

```bash
terraform test -junit-xml=test-results.xml
```

Tests provision real resources. Run them in a dedicated sandbox account and check for leftovers if cleanup fails.
