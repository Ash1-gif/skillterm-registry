---
name: kubectl
description: |
  kubectl is the Kubernetes command-line client. Use it to inspect, create,
  change, scale, roll out, debug and delete cluster resources (pods,
  deployments, services, jobs, config maps, secrets, nodes, RBAC). Use this
  skill when a user asks to list or describe pods, check why a pod is
  failing, read container logs, exec into a container, expose a deployment
  as a service, scale or autoscale a workload, restart or roll back a
  deployment, check rollout status, drain or cordon a node, generate YAML
  manifests with dry-run, query resource fields with jsonpath or
  custom-columns, look up field docs with kubectl explain, or safely delete
  resources. Triggers on: kubectl, k8s, kubernetes, kube, pod, deployment,
  namespace, rollout, rollback, scale replicas, HPA, autoscale, port-forward,
  CrashLoopBackOff, drain node, kustomize, "kubectl get", "kubectl apply",
  "kubectl delete", manifest, cluster.
metadata:
  version: "1.0.0"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "<command> [TYPE[.VERSION][.GROUP]] [NAME | -l selector] [flags]"
  tags:
    - kubernetes
    - containers
    - devops
    - cli
---

# kubectl

`kubectl` controls the Kubernetes cluster manager. It talks to the API server
configured in your kubeconfig and lets you read, create, change and delete
cluster resources, debug workloads, and manage rollouts and nodes.

Official reference: https://kubernetes.io/docs/reference/kubectl/

## Key Concepts

- **Command shape**: `kubectl <command> [TYPE] [NAME] [flags]`. Resources can be
  addressed as `TYPE NAME`, `TYPE/NAME`, several at once (`rc/web service/frontend`),
  by file (`-f FILE`), by kustomization dir (`-k DIR`), or by label selector (`-l k=v`).
- **Fully qualified types**: `TYPE[.VERSION][.GROUP]`, e.g. `deployments.v1.apps`,
  `job.v1.batch`. Use `kubectl api-resources` to list types and short names
  (`po`, `svc`, `rc`, `deploy`, `rs`).
- **Namespaces**: namespaced resources only show results from the *current
  namespace* unless you pass `--namespace <ns>` or `-A/--all-namespaces`.
  `-A` ignores `--namespace`.
- **Dry run**: most mutating commands accept `--dry-run=none|server|client`.
  `client` prints the object without sending it; `server` sends it for full
  validation without persisting.
- **Global options**: `kubectl options` lists flags that apply to every command.
  Per-command help: `kubectl <command> --help`, `kubectl <command> <sub> --help`.

## Quick Orientation

```bash
kubectl version                 # client and server versions
kubectl cluster-info            # control plane endpoints
kubectl api-resources           # every resource type the server supports (also refreshes discovery cache)
kubectl api-versions            # supported group/version pairs
kubectl config --help           # kubeconfig management (contexts, clusters, users)
kubectl explain pods            # field docs straight from the server's OpenAPI schema
kubectl explain pods.spec.containers
kubectl explain deployments --api-version=apps/v1
kubectl explain pods --recursive   # all field names (one level deep)
```

Use `kubectl explain` instead of guessing manifest field names.

## Common Operations

### Viewing Resources

```bash
kubectl get pods                                  # current namespace
kubectl get pods -o wide                          # + node name, IPs
kubectl get pods --all-namespaces                 # or -A
kubectl get deployments.apps --namespace backend
kubectl get rc,services                           # several types at once
kubectl get rc/web service/frontend pods/web-pod-13je7
kubectl get pods -l app=nginx,tier!=cache         # label selector
kubectl get pods --field-selector status.phase=Running
kubectl get pods --show-labels
kubectl get pods -L app -L version                # labels as columns
kubectl get pods --sort-by='{.metadata.creationTimestamp}'
kubectl get -f pod.yaml -o json                   # resources named in a file
kubectl get -k dir/                               # resources in a kustomization
kubectl get pod web-pod-13je7 --subresource status
kubectl get pod foo --ignore-not-found            # no NotFound error
```

### Extracting Fields (for scripts)

```bash
kubectl get pod web-pod-13je7 -o yaml
kubectl get pods -o name                                   # pod/<name> lines
kubectl get pod web-pod-13je7 -o jsonpath='{.status.phase}'
kubectl get -o template pod/web-pod-13je7 --template='{{.status.phase}}'
kubectl get pod test-pod -o 'custom-columns=CONTAINER:.spec.containers[0].name,IMAGE:.spec.containers[0].image'
kubectl get pods --no-headers -o 'custom-columns=NAME:.metadata.name'
```

Always single-quote jsonpath, Go templates and custom-columns specs: `{}`,
`[]` and `$` are special to the shell. See
[Output formats and selectors](references/output-and-selectors.md).

### Inspecting and Debugging

```bash
kubectl describe pod <name>      # details + recent events (best first step for a failing pod)
kubectl events                   # list events
kubectl top --help               # CPU/memory usage (needs metrics in the cluster)
kubectl logs --help              # container logs
kubectl exec --help              # run a command in a container
kubectl port-forward --help      # forward local ports to a pod
kubectl cp --help                # copy files to/from containers
kubectl debug --help             # ephemeral debug sessions for workloads and nodes
kubectl auth --help              # inspect authorization (what can I do?)
```

The flags for `logs`, `exec`, `port-forward`, `cp`, `debug`, `auth`, `top` and
`events` are not covered here; read `kubectl <command> --help` before using them.

#### Throwaway Debug Pod

```bash
# Interactive shell in a fresh pod, never restarted, deleted on exit
kubectl run -i -t busybox --image=busybox --restart=Never --rm

# Run a one-off command; with --restart=Never the container exit code is returned
kubectl run check --image=busybox --restart=Never --rm --attach -- nslookup kubernetes
```

`--rm` is only valid when attaching (`--attach` or `-i/--stdin`).

### Creating Resources

```bash
kubectl create -f ./pod.json               # from file (JSON or YAML)
cat pod.json | kubectl create -f -         # from stdin
kubectl create -f ./manifests/ -R          # whole directory tree
kubectl create -k overlays/prod            # kustomization dir (not with -f / -R)
kubectl create namespace staging
kubectl create -f app.yaml --save-config   # keep config annotation for future `kubectl apply`

# Start a pod from an image
kubectl run nginx --image=nginx
kubectl run hazelcast --image=hazelcast/hazelcast --port=5701 \
  --env="DNS_DOMAIN=cluster" --env="POD_NAMESPACE=default" \
  --labels="app=hazelcast,env=prod"

# Custom args vs custom command (everything after -- goes to the container)
kubectl run nginx --image=nginx -- arg1 arg2
kubectl run nginx --image=nginx --command -- /bin/sh -c 'echo hi'
```

`kubectl create` generators: `clusterrole`, `clusterrolebinding`, `configmap`,
`cronjob`, `deployment`, `ingress`, `job`, `namespace`, `poddisruptionbudget`,
`priorityclass`, `quota`, `role`, `rolebinding`, `secret`, `service`,
`serviceaccount`, `token`. Check `kubectl create <generator> --help` for their flags.

### Generating Manifests Without Touching the Cluster

```bash
kubectl run nginx --image=nginx --dry-run=client -o yaml > pod.yaml
kubectl expose deployment nginx --port=80 --target-port=8000 --dry-run=client -o yaml > svc.yaml
kubectl autoscale deployment foo --min=2 --max=10 --dry-run=client -o yaml > hpa.yaml

# Validate against the real API server (admission, schema) without persisting
kubectl create -f app.yaml --dry-run=server
```

### Exposing a Workload as a Service

```bash
kubectl expose deployment nginx --port=80 --target-port=8000
kubectl expose pod valid-pod --port=444 --name=frontend
kubectl expose service nginx --port=443 --target-port=8443 --name=nginx-https
kubectl expose rc streamer --port=4100 --protocol=UDP --name=video-stream
kubectl expose deployment web --port=80 --type=LoadBalancer
kubectl expose deployment db --port=5432 --cluster-ip=None      # headless
```

`--type`: `ClusterIP` (default), `NodePort`, `LoadBalancer`, `ExternalName`.
Deployments/ReplicaSets can only be exposed if their selector uses `matchLabels` only.

### Updating Resources

```bash
kubectl edit svc/registry                         # opens $KUBE_EDITOR / $EDITOR (interactive!)
KUBE_EDITOR="nano" kubectl edit svc/registry
kubectl edit deployment/mydeployment -o yaml --save-config
kubectl label --help                              # add/change labels
kubectl annotate --help                           # add/change annotations
kubectl set --help                                # env, image, resources, selector, serviceaccount, subject
kubectl patch --help                              # update fields of a resource
kubectl apply --help                              # declarative apply from files
kubectl diff --help                               # live vs would-be-applied diff
kubectl replace --help                            # replace from file
```

`kubectl edit` needs an interactive editor; in automation prefer editing a
manifest file and re-submitting it, or a targeted command (`scale`, `set ...`).

### Scaling

```bash
kubectl scale --replicas=3 deployment/web
kubectl scale --replicas=3 statefulset/web
kubectl scale --replicas=5 rc/example1 rc/example2 rc/example3
kubectl scale --replicas=3 -f foo.yaml
# Only scale if currently at 2 (safe against concurrent changes)
kubectl scale --current-replicas=2 --replicas=3 deployment/mysql
```

### Autoscaling (HPA)

```bash
kubectl autoscale deployment foo --min=2 --max=10                 # default policy
kubectl autoscale deployment foo --min=2 --max=10 --cpu=80%       # % of requested CPU
kubectl autoscale deployment bar --min=3 --max=6 --cpu=500m --memory=200Mi   # absolute averages
```

`--max` is required. Uses `autoscaling/v2`, falling back to `autoscaling/v1`.

### Rollouts (deployments, daemonsets, statefulsets)

```bash
kubectl rollout status deployment/abc       # wait/report progress
kubectl rollout history deployment/abc
kubectl rollout restart deployment/abc      # rolling restart of all pods
kubectl rollout restart deployment --selector=app=nginx
kubectl rollout undo deployment/abc         # roll back to previous revision
kubectl rollout pause deployment/abc
kubectl rollout resume deployment/abc
```

### Node Maintenance

```bash
kubectl cordon <node>        # mark unschedulable
kubectl drain <node>         # evict workloads before maintenance (see --help for flags)
kubectl uncordon <node>      # schedulable again
kubectl taint --help         # manage node taints
kubectl certificate approve <csr-name>   # approve a CertificateSigningRequest
kubectl certificate deny <csr-name>
```

### Deleting Resources

```bash
kubectl delete -f ./pod.json
kubectl delete -k dir
kubectl delete pod,service baz foo
kubectl delete pods,services -l name=myLabel
kubectl delete pod foo --now                 # grace period of 1s
kubectl delete pods --all --interactive      # asks for confirmation
```

See "Safe Destructive Operations" below before deleting anything.

## Safe Destructive Operations

1. **Preview first**: list exactly what a selector or file matches before deleting.
   ```bash
   kubectl get pods -l name=myLabel --namespace prod -o name
   kubectl delete pods -l name=myLabel --namespace prod --dry-run=server
   ```
2. **Pin the namespace explicitly** (`--namespace <ns>`) on every destructive
   command; the current-context namespace may not be what you expect.
3. **Ask for confirmation** on broad deletes: `--interactive` (`-i`). Note that
   `-i` means `--interactive` for `delete` but `--stdin` for `run`.
4. **`--all` is per type and per namespace**: `kubectl delete pods --all` removes
   every pod in the namespace. Combined with `-A` it spans all namespaces. Avoid.
5. **Delete is unconditional**: it does not check resource versions, so a
   concurrent update is lost.
6. **Force delete is dangerous**: `--force` (and `--grace-period=0`, which
   requires `--force`) removes the object from the API without confirming the
   processes stopped. Pods with shared storage or a stable identity may end up
   running twice and corrupt data. Only use it when the node is confirmed dead.
7. **Cascade**: `--cascade=background` (default) deletes dependents;
   `--cascade=orphan` leaves them running; `foreground` deletes dependents first.
8. **Precondition scaling**: `--current-replicas` / `--resource-version` on
   `scale` refuse to act if state changed underneath you.

## Options Quick Reference

| Option | Short | Commands | Notes |
|--------|-------|----------|-------|
| `--namespace <ns>` | | all | Target namespace |
| `--all-namespaces` | `-A` | get, delete | Overrides `--namespace` |
| `--output <fmt>` | `-o` | most | json, yaml, kyaml, name, wide (get), jsonpath=..., custom-columns=..., go-template=... |
| `--selector` | `-l` | get, delete, scale, create, rollout restart | `=`, `==`, `!=`, `in`, `notin` |
| `--field-selector` | | get, delete | `=`, `==`, `!=`; limited fields per type |
| `--filename` | `-f` | most | File, dir, URL, or `-` for stdin |
| `--recursive` | `-R` | with `-f` | Recurse into directories |
| `--kustomize` | `-k` | most | Cannot combine with `-f`/`-R` |
| `--dry-run` | | mutating | `none` (default), `client`, `server` |
| `--watch` | `-w` | get | Blocks; stream changes |
| `--ignore-not-found` | | get, delete | Treat missing as success |
| `--save-config` | | create, edit, expose, run, autoscale | Enables later `kubectl apply` |
| `--validate` | | create, edit | `strict` (default), `warn`, `ignore` |

Full per-command option tables: [Command reference](references/commands.md).

## Agent Pitfalls

- **Empty results?** You are probably in the wrong namespace. Retry with
  `--namespace <ns>` or `-A`.
- **`-w/--watch` never returns.** Don't use it in non-interactive runs; use
  `kubectl rollout status` or `kubectl wait` (see `kubectl wait --help`).
- **`edit` and `run -i -t` are interactive.** They hang without a TTY/editor.
- **`--` matters in `kubectl run`**: everything after `--` becomes container
  args, or the command if `--command` is set.
- **`--rm` requires attaching**, and `--restart=Never` is needed to get the
  container's exit code back.
- **`--ignore-not-found` has no effect** on collection queries that find nothing.
- **`--sort-by`** must point to an integer or string field.
- **`--grace-period=0` without `--force` is rejected.**
- **CRD just deleted but type still listed?** Discovery cache can lag up to
  6 hours; run `kubectl api-resources` to refresh.
- **`create` fails if the object exists.** Use `apply`/`replace` for updates.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `KUBE_EDITOR` | Editor used by `kubectl edit` (takes precedence over `EDITOR`) |
| `EDITOR` | Fallback editor for `kubectl edit` (else `vi` on Linux, `notepad` on Windows) |
| `SHELL` | Shell used to launch the editor (default `/bin/bash` on Linux, `cmd` on Windows) |

## Shell Completion

```bash
source <(kubectl completion bash)     # also: zsh, fish, powershell
```

## Reference Files

- [Command reference](references/commands.md): every command group, plus full option tables for create, expose, run, explain, get, edit, delete, rollout, scale, autoscale, set, certificate.
- [Output formats and selectors](references/output-and-selectors.md): `-o` formats, jsonpath, custom-columns, Go templates, label/field selectors, sorting, watch.
- [Troubleshooting](references/troubleshooting.md): failing pods, edit conflicts, expose errors, force-delete hazards, stale discovery.
