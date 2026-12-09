# kubectl Troubleshooting

## Quick Diagnostics

```bash
kubectl version                  # client/server versions, connectivity
kubectl cluster-info             # API server reachable?
kubectl config --help            # inspect/switch kubeconfig contexts
kubectl auth --help              # check permissions
kubectl api-resources            # what types exist (refreshes discovery cache)
```

## Issue: "No resources found" but they exist

**Cause:** Namespaced resources are only listed from the current namespace.

```bash
kubectl get pods --all-namespaces
kubectl get pods --namespace <ns>
```

`-A` ignores any `--namespace` you also pass.

## Issue: Pod not starting / crashing

```bash
kubectl get pod <name> -o wide
kubectl describe pod <name>          # events at the bottom: image pull, scheduling, probes, OOM
kubectl get pod <name> -o jsonpath='{.status.containerStatuses[*].state}'
kubectl events                       # cluster events
kubectl logs --help                  # container logs (incl. previous container)
kubectl debug --help                 # ephemeral debug containers
```

Use `kubectl explain pods.spec.containers` to verify field names in the manifest.

## Issue: Deployment stuck mid-rollout

```bash
kubectl rollout status deployment/<name>
kubectl rollout history deployment/<name>
kubectl describe deployment <name>
kubectl rollout undo deployment/<name>     # back to previous revision
```

## Issue: `kubectl edit` fails to save

**Cause:** Usually someone else changed the object on the server (resource
version conflict), or validation failed.

**Solution:** kubectl writes your unapplied changes to a temporary file
(path printed in the error). Re-apply the changes to the latest version of the
object, or update the temporary copy to the current resource version and
submit it again.

In non-interactive environments, `edit` hangs waiting for an editor; edit a
manifest file instead or use `scale` / `set` subcommands.

## Issue: `kubectl expose` cannot expose a deployment

**Cause:** A Deployment/ReplicaSet can only be exposed when its selector uses
`matchLabels` only (no `matchExpressions`).

**Solution:** Write the Service manifest yourself, or pass an equality-based
`--selector`. Generate a starting point with:

```bash
kubectl expose deployment <name> --port=80 --selector=app=<name> --dry-run=client -o yaml
```

## Issue: Pod stuck in Terminating

**Cause:** Node down or unreachable, or finalizers pending. Termination can
take far longer than the grace period.

**Solution:** Confirm the node is really gone first. Only then:

```bash
kubectl delete pod <name> --force
kubectl delete pod <name> --force --grace-period=0
```

Force deletion does not wait for processes to stop; with shared storage or
identity-sensitive apps you can end up with two copies running and corrupted
data. The scheduler may also place new pods on that node before it frees
resources.

## Issue: `--grace-period=0` rejected

`--grace-period=0` is only allowed together with `--force`. Use `--now`
(`--grace-period=1`) for a fast but still graceful shutdown.

## Issue: Deleted CRD's type still appears

Discovery cache invalidation can take up to 6 hours after a
CustomResourceDefinition is deleted. Run `kubectl api-resources` to refresh it.

## Issue: `create` says the object already exists

`kubectl create` only creates. For updates use `kubectl apply`, `kubectl
replace` or `kubectl edit` (see their `--help`). Create objects with
`--save-config` if you plan to `kubectl apply` them later.

## Issue: Unknown or duplicate fields silently dropped

`--validate=ignore` (or `false`) drops unknown fields without error. Keep the
default `--validate=strict`, or use `--validate=warn` to see warnings without
blocking. Run a server-side dry run to catch admission and schema errors:

```bash
kubectl create -f app.yaml --dry-run=server
```

## Issue: jsonpath / template output is empty

- Field path typo: missing keys print nothing because
  `--allow-missing-template-keys=true` is the default. Re-run with
  `--allow-missing-template-keys=false`.
- Shell mangled the expression: wrap it in single quotes.
- Listing vs single object: lists need `.items[*]...`.

## Issue: `kubectl run --rm` error

`--rm` only works when attaching (`--attach` or `-i`). To get the container's
exit code back, also use `--restart=Never`:

```bash
kubectl run job-check --image=busybox --restart=Never --rm --attach -- true
echo $?
```

## Issue: Concurrent changes overwritten

`kubectl delete` does no resource version check. For scaling, guard with
preconditions:

```bash
kubectl scale --current-replicas=2 --replicas=3 deployment/mysql
kubectl scale --resource-version=<rv> --replicas=3 deployment/mysql
```

## Getting Help

- `kubectl <command> --help`, `kubectl options`
- Reference: https://kubernetes.io/docs/reference/kubectl/
