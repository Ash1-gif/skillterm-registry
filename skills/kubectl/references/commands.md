# kubectl Command Reference

Commands grouped as in `kubectl --help`. Option tables are reproduced for the
commands whose `--help` output was captured. For everything else, run
`kubectl <command> --help`. Global flags: `kubectl options`.

## Command Catalogue

| Group | Command | Purpose |
|-------|---------|---------|
| Basic (beginner) | `create` | Create a resource from a file or stdin |
| | `expose` | Expose rc/service/deployment/pod as a new Service |
| | `run` | Run a particular image on the cluster |
| | `set` | Set specific features on objects |
| Basic (intermediate) | `explain` | Documentation for a resource |
| | `get` | Display one or many resources |
| | `edit` | Edit a resource on the server |
| | `delete` | Delete resources by files, stdin, names or selector |
| Deploy | `rollout` | Manage the rollout of a resource |
| | `scale` | Set new size for deployment/rs/rc/statefulset |
| | `autoscale` | Create a HorizontalPodAutoscaler |
| Cluster management | `certificate` | Approve/deny CSRs |
| | `cluster-info` | Display cluster information |
| | `top` | Resource (CPU/memory) usage |
| | `cordon` / `uncordon` | Mark node unschedulable / schedulable |
| | `drain` | Drain node in preparation for maintenance |
| | `taint` | Update taints on nodes |
| Troubleshooting | `describe` | Details of a resource or group of resources |
| | `logs` | Print container logs |
| | `attach` | Attach to a running container |
| | `exec` | Execute a command in a container |
| | `port-forward` | Forward local ports to a pod |
| | `proxy` | Run a proxy to the API server |
| | `cp` | Copy files to/from containers |
| | `auth` | Inspect authorization |
| | `debug` | Debugging sessions for workloads and nodes |
| | `events` | List events |
| Advanced | `diff` | Diff live vs would-be-applied |
| | `apply` | Apply configuration by file name or stdin |
| | `patch` | Update fields of a resource |
| | `replace` | Replace a resource by file name or stdin |
| | `wait` | Wait for a condition on resources |
| | `kustomize` | Build a kustomization target from a dir or URL |
| Settings | `label` | Update labels |
| | `annotate` | Update annotations |
| | `completion` | Shell completion (bash, zsh, fish, powershell) |
| Other | `api-resources` | Supported resource types |
| | `api-versions` | Supported `group/version` pairs |
| | `config` | Modify kubeconfig files |
| | `kuberc` | Manage kuberc configuration files |
| | `plugin` | Plugin utilities |
| | `version` | Client and server version |

## Options Shared by Many Commands

| Option | Description |
|--------|-------------|
| `--allow-missing-template-keys=true` | Ignore template errors for missing fields (golang/jsonpath output only) |
| `--dry-run='none'` | `none`, `server`, or `client` |
| `--field-manager=<name>` | Manager name for field ownership tracking (defaults like `kubectl-create`, `kubectl-run`) |
| `-f, --filename=[]` | File, directory, or URL; `-` for stdin |
| `-k, --kustomize=''` | Kustomization directory; not with `-f` or `-R` |
| `-o, --output=''` | json, yaml, kyaml, name, go-template, go-template-file, template, templatefile, jsonpath, jsonpath-as-json, jsonpath-file |
| `-R, --recursive=false` | Recurse into `-f` directories |
| `--save-config=false` | Store config in annotation, for later `kubectl apply` |
| `--show-managed-fields=false` | Keep managedFields in JSON/YAML output |
| `--template=''` | Template string/file for go-template output |

---

## `kubectl create`

```bash
kubectl create -f FILENAME [options]
kubectl create <generator> NAME [options]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--edit` | | false | Edit the object before creating |
| `--raw` | | '' | Raw URI to POST to the server |
| `--selector` | `-l` | '' | Label query filter |
| `--validate` | | strict | `strict`/`true`, `warn`, `ignore`/`false` |
| `--windows-line-endings` | | false | Only with `--edit` |
| + shared options | | | |

Generators: `clusterrole`, `clusterrolebinding`, `configmap`, `cronjob`,
`deployment`, `ingress`, `job`, `namespace`, `poddisruptionbudget`,
`priorityclass`, `quota`, `role`, `rolebinding`, `secret`, `service`,
`serviceaccount`, `token`.

```bash
kubectl create -f ./pod.json
cat pod.json | kubectl create -f -
kubectl create -f registry.yaml --edit -o json
kubectl create namespace dev
```

## `kubectl expose`

```bash
kubectl expose (-f FILENAME | TYPE NAME) [--port=port] [--protocol=TCP|UDP|SCTP] \
  [--target-port=number-or-name] [--name=name] [--external-ip=ip] [--type=type] [options]
```

Exposable types: pod (po), service (svc), replicationcontroller (rc),
deployment (deploy), replicaset (rs).

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--port` | | '' | Service port; copied from the resource if unspecified |
| `--target-port` | | '' | Container port name or number |
| `--protocol` | | TCP | TCP, UDP, SCTP |
| `--name` | | '' | Name of the new Service |
| `--type` | | ClusterIP | ClusterIP, NodePort, LoadBalancer, ExternalName |
| `--cluster-ip` | | '' | Fixed IP, or `None` for headless |
| `--external-ip` | | '' | Extra external IP to accept |
| `--load-balancer-ip` | | '' | LoadBalancer IP (cloud-specific) |
| `--labels` | `-l` | '' | Labels for the new Service (note: `-l` is labels here, not selector) |
| `--selector` | | '' | Equality-only selector; inferred if empty |
| `--session-affinity` | | '' | `None` or `ClientIP` |
| `--overrides` | | '' | Inline JSON override (must include apiVersion) |
| `--override-type` | | merge | json, merge, strategic |
| + shared options | | | |

```bash
kubectl expose deployment nginx --port=80 --target-port=8000
kubectl expose -f nginx-controller.yaml --port=80 --target-port=8000
kubectl expose rs nginx --port=80 --target-port=8000
```

## `kubectl run`

```bash
kubectl run NAME --image=image [--env="key=value"] [--port=port] \
  [--dry-run=server|client] [--overrides=inline-json] [--command] -- [COMMAND] [args...]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--image` | | '' | Container image |
| `--image-pull-policy` | | '' | Server default if empty |
| `--env` | | [] | Env vars (repeatable) |
| `--port` | | '' | Container port |
| `--expose` | | false | Also create ClusterIP Service; requires `--port` |
| `--labels` | `-l` | '' | Comma-separated pod labels |
| `--annotations` | | [] | Pod annotations |
| `--restart` | | Always | Always, OnFailure, Never |
| `--command` | | false | Treat extra args as `command` instead of `args` |
| `--stdin` | `-i` | false | Keep stdin open |
| `--tty` | `-t` | false | Allocate TTY |
| `--attach` | | false | Wait and attach (default true with `-i`); with `--restart=Never` returns container exit code |
| `--rm` | | false | Delete pod after exit; only with attach / `-i` |
| `--leave-stdin-open` | | false | Keep stdin open after first attach |
| `--detach-keys` | | ctrl-p,ctrl-q | Detach key sequence |
| `--privileged` | | false | Privileged container |
| `--pod-running-timeout` | | 1m0s | Wait for pod to be running |
| `--quiet` | `-q` | false | Suppress prompt messages |
| `--overrides` / `--override-type` | | '' / merge | Inline JSON override |
| `--cascade`, `--force`, `--grace-period`, `--timeout`, `--wait` | | | Deletion behaviour (used with `--rm`) |
| + shared options | | | |

```bash
kubectl run nginx --image=nginx --dry-run=client
kubectl run nginx --image=nginx --overrides='{ "apiVersion": "v1", "spec": { ... } }'
kubectl run -i -t busybox --image=busybox --restart=Never
```

## `kubectl set`

```bash
kubectl set SUBCOMMAND [options]
```

Subcommands: `env` (env vars on a pod template), `image` (container image),
`resources` (requests/limits), `selector`, `serviceaccount`, `subject`
(user/group/SA in a (cluster) role binding). Check
`kubectl set <sub> --help` for each subcommand's syntax.

## `kubectl explain`

```bash
kubectl explain TYPE[.field[.field]] [--recursive] [--api-version=group/version] [-o plaintext|plaintext-openapiv2]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--api-version` | | '' | Explain a specific group/version |
| `--output` | `-o` | plaintext | plaintext, plaintext-openapiv2 |
| `--recursive` | `-R` | false | Print fields of fields (1 level) |

## `kubectl get`

```bash
kubectl get [-o FORMAT] (TYPE[.VERSION][.GROUP] [NAME | -l label] | TYPE/NAME ...) [flags]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--all-namespaces` | `-A` | false | All namespaces |
| `--chunk-size` | | 500 | List page size; 0 disables |
| `--field-selector` | | '' | `=`, `==`, `!=` |
| `--selector` | `-l` | '' | Label query |
| `--ignore-not-found` | | false | Suppress NotFound for named objects |
| `--label-columns` | `-L` | [] | Labels as columns |
| `--no-headers` | | false | Omit headers (default/custom-columns) |
| `--output` | `-o` | '' | Also custom-columns, custom-columns-file, wide |
| `--output-watch-events` | | false | Emit watch event objects |
| `--raw` | | '' | Raw URI GET |
| `--server-print` | | true | Server-side table output |
| `--show-kind` | | false | Show resource type |
| `--show-labels` | | false | Labels column |
| `--sort-by` | | '' | JSONPath to int/string field |
| `--subresource` | | '' | e.g. `status` |
| `--watch` | `-w` | false | Watch after listing |
| `--watch-only` | | false | Watch without initial list |
| + shared options | | | |

## `kubectl edit`

```bash
kubectl edit (RESOURCE/NAME | -f FILENAME) [options]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--output-patch` | false | Print the patch applied |
| `--subresource` | '' | Edit a subresource (e.g. `status`) |
| `--validate` | strict | strict, warn, ignore |
| `--windows-line-endings` | false | Force CRLF |
| `-o json` | yaml | Edit as JSON |
| + shared options | | |

Editor: `KUBE_EDITOR`, then `EDITOR`, then `vi`/`notepad`.

## `kubectl delete`

```bash
kubectl delete ([-f FILENAME] | [-k DIRECTORY] | TYPE [(NAME | -l label | --all)]) [options]
```

Only one kind of argument: files, type+names, or type+selector.

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--all` | | false | All resources of the type in the namespace |
| `--all-namespaces` | `-A` | false | Across namespaces |
| `--cascade` | | background | background, orphan, foreground |
| `--dry-run` | | none | none, server, client |
| `--field-selector` | | '' | Field query |
| `--selector` | `-l` | '' | Label query |
| `--force` | | false | Bypass graceful deletion |
| `--grace-period` | | -1 | Seconds; 0 only with `--force` |
| `--now` | | false | Same as `--grace-period=1` |
| `--ignore-not-found` | | false | Defaults true with `--all` |
| `--interactive` | `-i` | false | Confirm before deleting |
| `--output` | `-o` | '' | `name` for short output |
| `--raw` | | '' | Raw URI DELETE |
| `--timeout` | | 0s | Give-up time; 0 = size-based |
| `--wait` | | true | Wait for finalizers |
| `-f`, `-k`, `-R` | | | Shared |

## `kubectl rollout`

```bash
kubectl rollout SUBCOMMAND TYPE/NAME [options]
```

Valid types: deployments, daemonsets, statefulsets.
Subcommands: `history`, `pause`, `restart`, `resume`, `status`, `undo`.

```bash
kubectl rollout undo deployment/abc
kubectl rollout status daemonset/foo
kubectl rollout restart deployment/abc
kubectl rollout restart deployment --selector=app=nginx
```

## `kubectl scale`

```bash
kubectl scale [--resource-version=version] [--current-replicas=count] --replicas=COUNT (-f FILENAME | TYPE NAME) [options]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--replicas` | | 0 | Required: new size |
| `--current-replicas` | | -1 | Precondition on current size |
| `--resource-version` | | '' | Precondition on resource version |
| `--all` | | false | All resources of the type in namespace |
| `--selector` | `-l` | '' | Label query |
| `--timeout` | | 0s | Wait for scale; 0 = don't wait |
| + shared options | | | |

## `kubectl autoscale`

```bash
kubectl autoscale (-f FILENAME | TYPE NAME | TYPE/NAME) [--min=MINPODS] --max=MAXPODS [--cpu=CPU] [--memory=MEMORY] [options]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--max` | -1 | Required upper bound |
| `--min` | -1 | Lower bound; server default if unset |
| `--cpu` | '' | `70%` = utilization; `500m` = average value; bare number = milliCPU |
| `--memory` | '' | `60%` = utilization; `200Mi`/`1Gi` = average value; bare number = Mi |
| `--name` | '' | HPA name (defaults to target name) |
| + shared options | | |

## `kubectl certificate`

```bash
kubectl certificate approve <csr-name>
kubectl certificate deny <csr-name>
```
