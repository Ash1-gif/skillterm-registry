# Terraform Command Reference

Syntax: `terraform [global options] <subcommand> [options] [args]`. Documented for Terraform 1.17.x.

## Global Options

| Option | Description |
|--------|-------------|
| `-chdir=DIR` | Switch to DIR before running the subcommand. Must come before the subcommand |
| `-help` | Help for the given subcommand (`terraform plan -help`) |
| `-version` | Print the version (`terraform -version`) |

`terraform -install-autocomplete` / `-uninstall-autocomplete` set up bash/zsh completion.

## Main Commands

### `terraform init`

Prepares the working directory: configures the backend, installs modules and providers, and writes `.terraform.lock.hcl`. Re-running it is safe.

| Option | Description |
|--------|-------------|
| `-input=true\|false` | Prompt for input when needed |
| `-lock=false` | Don't lock state during backend operations |
| `-lock-timeout=<duration>` | Wait time for the lock |
| `-no-color` | Plain output |
| `-json` | Machine-readable output |
| `-upgrade` | Upgrade modules and providers to the newest allowed versions |
| `-backend=false` | Skip backend configuration |
| `-reconfigure` | Reconfigure backend without migrating state |
| `-migrate-state` | Migrate existing state to the new backend |
| `-force-copy` | Answer "yes" to migration prompts (implies `-migrate-state`) |
| `-backend-config=PATH\|"k=v"` | Partial backend config (repeatable) |
| `-get=false` | Skip child module installation |
| `-plugin-dir=PATH` | Install providers only from PATH (repeatable) |
| `-lockfile=readonly` | Fail if the lock file would change |
| `-from-module=SOURCE` | Copy a module into an empty directory, then init |

```bash
terraform init -input=false -backend-config=envs/prod.backend.hcl
terraform init -upgrade
terraform init -from-module=github.com/org/template
```

### `terraform validate`

Checks syntax and internal consistency. It needs an initialized directory but does not contact remote APIs or state.

| Option | Description |
|--------|-------------|
| `-var 'NAME=VALUE'`, `-var-file=FILE` | Variable values |
| `-json` | Machine-readable diagnostics (implies no color) |
| `-no-color` | Plain output |

```bash
terraform init -backend=false && terraform validate
```

### `terraform plan`

`terraform plan [options]`

Planning modes: default (normal), `-destroy`, `-refresh-only`.

| Option | Description |
|--------|-------------|
| `-destroy` | Plan to destroy all managed objects |
| `-refresh-only` | Plan only to update state to match remote objects |
| `-refresh=false` | Skip syncing state with remote objects |
| `-minimal-refresh` | Refresh only resources with planned changes |
| `-replace=ADDRESS` | Plan replacement of an instance (repeatable) |
| `-target=ADDRESS` | Restrict to ADDRESS and its dependencies (repeatable) |
| `-invoke=action.<TYPE>.<LABEL>` | Plan to invoke a provider action |
| `-var 'NAME=VALUE'` | Set a variable (repeatable) |
| `-var-file=FILE` | Load variables from file (repeatable) |
| `-out=FILE` | Save the plan |
| `-detailed-exitcode` | 0 = no changes, 1 = error, 2 = changes |
| `-generate-config-out=PATH` | Generate HCL for `import` blocks that lack resource config. PATH must not already exist |
| `-input=false` | No prompts |
| `-json` | Machine-readable output |
| `-compact-warnings` | Summarized warnings |
| `-no-color` | Plain output |
| `-lock=false`, `-lock-timeout=D` | Locking |
| `-parallelism=N` | Concurrency (default 10) |

### `terraform apply`

`terraform apply [options] [PLANFILE]`

- Without PLANFILE, it plans in automatic mode and asks for confirmation.
- With PLANFILE, it applies immediately with no prompt. Planning options (`-var`, `-var-file`, `-destroy`, `-refresh-only`, `-replace`, `-target`) cannot be given with a plan file.

| Option | Description |
|--------|-------------|
| `-auto-approve` | Skip interactive approval |
| `-input=false` | No prompts. Without `-auto-approve` (and without a plan file) the run fails |
| `-json` | Machine-readable output; implies `-input=false` |
| `-lock=false`, `-lock-timeout=D` | Locking |
| `-parallelism=N` | Concurrency (default 10) |
| `-replace=ADDRESS` | Replace instead of update |
| `-invoke=action.<TYPE>.<LABEL>` | Invoke a provider action |
| `-compact-warnings`, `-no-color` | Output formatting |
| all plan options | When no plan file is given |

### `terraform destroy`

An alias for `terraform apply -destroy`. It accepts the same options and prompts unless given `-auto-approve`. Preview it with `terraform plan -destroy`.

## Inspection Commands

### `terraform show [options] [FILE]`

Shows the latest state snapshot, or a plan/state FILE.

- `-json`: machine-readable. **Sensitive values appear in plain text.** A plan made with `-refresh=false` cannot be shown as JSON.
- `-no-color`

### `terraform output [options] [NAME]`

| Option | Description |
|--------|-------------|
| `-json` | JSON object keyed by output name (sensitive values in plain text) |
| `-raw` | Raw string for a single string/number/bool output |
| `-no-color` | Plain output |
| `-state=PATH` | Local state file path |

### `terraform console [options]`

An interactive expression evaluator. Options: `-scope='module.child'`, `-plan`, `-var`, `-var-file`. Pipe input to use it from scripts: `echo 'expr' | terraform console`. Exit with `exit` or Ctrl-D.

### `terraform graph`

Prints the dependency graph in DOT format: `terraform graph | dot -Tsvg > graph.svg`.

### `terraform providers`

Shows the provider requirements tree.

- `terraform providers lock [-platform=OS_ARCH ...] [-fs-mirror=PATH] [-net-mirror=URL] [-enable-plugin-cache] [-var ...] [providers...]` updates `.terraform.lock.hcl` checksums without installing.
- `terraform providers mirror <DIR>` downloads providers into a local mirror directory.
- `terraform providers schema -json` dumps provider schemas.

### `terraform modules`

Lists the modules declared in the configuration.

### `terraform metadata functions -json`

Signatures of the built-in functions.

### `terraform version [-json]`

Terraform and provider versions.

## Formatting and Testing

### `terraform fmt [options] [target...]`

| Option | Description |
|--------|-------------|
| `-check` | Exit non-zero if any file is not formatted (no writes) |
| `-diff` | Show diffs |
| `-list=false` | Don't list changed files |
| `-write=false` | Don't overwrite files |
| `-recursive` | Include subdirectories |
| `-no-color` | Plain output |

A target can be a directory, a file, or `-` for stdin.

### `terraform test [options]`

Runs `*.tftest.hcl` files (default directory `tests/`). **May create real infrastructure.**

| Option | Description |
|--------|-------------|
| `-filter=FILE` | Run only this test file (repeatable) |
| `-test-directory=PATH` | Override `tests` dir |
| `-verbose` | Print plan/state for each run block |
| `-json` | JSON output |
| `-junit-xml=PATH` | JUnit report |
| `-parallelism=N` | Plan/apply concurrency (default 10) |
| `-run-parallelism=N` | Parallel run blocks (default 10) |
| `-cloud-run=SOURCE` | Run remotely in HCP Terraform |
| `-var`, `-var-file`, `-no-color` | As usual |

## State and Import Commands

See [state-and-refactoring.md](state-and-refactoring.md) for workflows.

| Command | Purpose |
|---------|---------|
| `terraform state list [-id=ID] [ADDRESS...]` | List addresses in state |
| `terraform state show ADDRESS` | Show one resource's attributes |
| `terraform state mv [-dry-run] SRC DST` | Rename/move a binding (writes backup) |
| `terraform state rm [-dry-run] ADDRESS...` | Forget objects without destroying them |
| `terraform state pull` | Print the raw state to stdout |
| `terraform state replace-provider FROM TO` | Change the provider source in state |
| `terraform state identities` | Show resource identities |
| `terraform import [options] ADDRESS ID` | Legacy one-shot import into state |
| `terraform query [-generate-config-out=PATH] [-json] [-var ...] [-policies=PATH]` | Discover resources through `list` blocks in `*.tfquery.hcl` |
| `terraform force-unlock [-force] LOCK_ID` | Remove a stuck lock (not for local state) |

Common state-modifying flags: `-lock=false`, `-lock-timeout=D`, `-var`, `-var-file`, and for local backends only `-state`, `-state-out`, `-backup`.

`terraform import` options: `-config=PATH`, `-input=false`, `-lock=false`, `-lock-timeout`, `-no-color`, `-parallelism=N`, `-var`, `-var-file`.

## Workspaces

| Command | Notes |
|---------|-------|
| `terraform workspace list` | `*` marks the current workspace |
| `terraform workspace show` | Current name |
| `terraform workspace new NAME` | Create and switch |
| `terraform workspace select [-or-create] NAME` | Switch. Without `-or-create`, NAME must already exist |
| `terraform workspace delete [-force] [-lock=false] [-lock-timeout=D] NAME` | NAME must not be current. `-force` deletes even if it tracks resources, leaving them dangling |

## HCP Terraform / Registry

| Command | Notes |
|---------|-------|
| `terraform login [HOSTNAME]` | Browser-based; default host `app.terraform.io`. Stores the token in `credentials.tfrc.json` |
| `terraform logout [HOSTNAME]` | Removes the stored token |

## Deprecated (avoid)

| Command | Use instead |
|---------|-------------|
| `terraform taint ADDR` / `untaint` | `terraform apply -replace='ADDR'` |
| `terraform refresh` | `terraform apply -refresh-only` |
| `terraform get` | `terraform init` (still installs modules) |
