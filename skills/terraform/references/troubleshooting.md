# Terraform Troubleshooting

## Quick Diagnostics

```bash
terraform version                 # Terraform + provider versions
terraform providers               # what the config requires
terraform validate                # config errors
terraform state list              # what state thinks exists
TF_LOG=DEBUG TF_LOG_PATH=tf.log terraform plan
```

`TF_LOG` levels: `TRACE` (most verbose), `DEBUG`, `INFO`, `WARN`, `ERROR`. Logs can contain secrets, so delete them after use.

## Common Issues

### "Backend initialization required" / "Module not installed" / "Missing required provider"
**Cause:** `init` was never run, or the backend, modules or providers changed since it last ran.
**Fix:** `terraform init`. After changing version constraints, run `terraform init -upgrade`.

### "Backend configuration changed"
**Cause:** the backend block or `-backend-config` values differ from what is recorded in `.terraform/`.
**Fix:** `terraform init -migrate-state` to move state, or `terraform init -reconfigure` to point at the new backend without copying. Back up first with `terraform state pull > backup.tfstate`.

### "Error acquiring the state lock"
**Cause:** another run is in progress, or a crashed run left its lock behind.
**Fix:** wait for it (`-lock-timeout=10m`). Only when you are sure no other run is active, use `terraform force-unlock <LOCK_ID>`. Local state cannot be unlocked by another process.

### Provider checksum / "doesn't match any of the checksums" in lock file
**Cause:** the lock file was generated on a different OS/arch, or a mirror serves different packages.
**Fix:** `terraform providers lock -platform=linux_amd64 -platform=darwin_arm64 ...` and commit the result. If an upgrade was intended, use `terraform init -upgrade`.

### "Failed to query available provider packages"
**Cause:** no network or registry access, a wrong `source`, or an impossible version constraint.
**Fix:** check `required_providers` source and version. Behind firewalls, use `-plugin-dir` or a `provider_installation` mirror. Raise the timeout with `TF_REGISTRY_CLIENT_TIMEOUT=30s`.

### Plan wants to destroy/recreate something unexpectedly
- Look for `# forces replacement` next to the attribute that triggers it.
- A resource was renamed or moved: add a `moved` block rather than accepting destroy/create.
- Drift happened outside Terraform: inspect it with `terraform plan -refresh-only`.
- Protect critical resources with `lifecycle { prevent_destroy = true }`.

### Plan hangs waiting for input
**Cause:** a required variable has no value, or apply is waiting for confirmation.
**Fix:** supply `-var` / `-var-file` / `TF_VAR_*`, and add `-input=false` so it fails rather than hangs.

### "Saved plan is stale"
**Cause:** state changed after the plan was created (someone else applied).
**Fix:** re-run `terraform plan -out=tfplan` and review again.

### "Can't set variables / planning options with a saved plan"
**Cause:** `terraform apply tfplan -var ...`. A saved plan already has those decisions baked in.
**Fix:** pass the variables and options to `plan`, not to `apply tfplan`.

### Import fails or produces a diff afterwards
- The ID format is specific to each resource type. Check the provider docs' "Import" section.
- After `plan -generate-config-out`, remove conflicting or computed attributes from the generated file until the plan shows `0 to change`.
- An object should be bound to only one address. Importing it twice causes conflicts.

### Shell mangles resource addresses
Single-quote addresses that contain brackets: `terraform state show 'aws_instance.web["a"]'`. In PowerShell, escape the inner double quotes or use a different quoting style.

### Workspace delete fails
The workspace is the current one (`workspace select default` first), or its state is not empty. Destroy its resources first. Use `-force` only if you accept leaving them dangling.

### Output `-raw` error
`-raw` handles only string, number and bool values. Use `terraform output -json NAME | jq ...` for lists and maps.

### Destroy blocked by `prevent_destroy`
This is intentional. Remove the lifecycle flag through code review, then plan and apply the destroy.

## Recovering State

- For a remote backend with versioning (such as an S3 bucket), restore an earlier object version of the state file.
- State commands write `*.backup` files for local state. Keep your own `terraform state pull` snapshots before any surgery.
- Never hand-edit state JSON when a `state` subcommand, `moved`, `removed` or `import` block can do the job.

## Getting Help

- Docs: https://developer.hashicorp.com/terraform
- Issues: https://github.com/hashicorp/terraform/issues
- Community forum: https://discuss.hashicorp.com/c/terraform-core
