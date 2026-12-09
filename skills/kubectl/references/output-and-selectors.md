# kubectl Output Formats and Selectors

## Output Formats (`-o` / `--output`)

| Format | Use |
|--------|-----|
| (default) | Human table |
| `wide` | Table with extra columns (get only) |
| `json` / `yaml` / `kyaml` | Full object |
| `name` | `type/name` per line, ideal for piping |
| `jsonpath=<expr>` | Extract fields |
| `jsonpath-as-json=<expr>` | jsonpath result rendered as JSON |
| `jsonpath-file=<file>` | jsonpath expression from file |
| `go-template=<tpl>` / `template` | Go template (also `--template=<tpl>`) |
| `go-template-file=<file>` / `templatefile` | Template from file |
| `custom-columns=<spec>` | Table with chosen columns (get only) |
| `custom-columns-file=<file>` | Column spec from file (get only) |

`managedFields` are stripped from json/yaml unless `--show-managed-fields`.

Docs: https://kubernetes.io/docs/reference/kubectl/jsonpath/ and
https://kubernetes.io/docs/reference/kubectl/#custom-columns

### Examples

```bash
kubectl get pod web-pod-13je7 -o json
kubectl get deployments.v1.apps -o json
kubectl get pods -o name
kubectl get pod web-pod-13je7 -o jsonpath='{.status.phase}'
kubectl get pods -o jsonpath='{.items[*].metadata.name}'
kubectl get -o template pod/web-pod-13je7 --template='{{.status.phase}}'
kubectl get pod test-pod -o 'custom-columns=CONTAINER:.spec.containers[0].name,IMAGE:.spec.containers[0].image'
kubectl get pods --no-headers -o 'custom-columns=NAME:.metadata.name,NODE:.spec.nodeName'
```

### Quoting Rules

- Wrap jsonpath, Go templates and custom-columns specs in **single quotes**.
  `{{ }}`, `{ }`, `[*]`, `[0]` and `$` are otherwise interpreted by the shell
  (zsh in particular globs `[0]`).
- `--allow-missing-template-keys=true` (default) means a typo in a field
  path silently prints nothing rather than erroring. Set it to `false` to
  catch mistakes.

## Label Selectors (`-l` / `--selector`)

Operators: `=`, `==`, `!=`, `in`, `notin`. Comma means AND.

```bash
kubectl get pods -l app=nginx
kubectl get pods -l 'app=nginx,tier!=cache'
kubectl get pods -l 'env in (prod,staging)'
kubectl delete pods,services -l name=myLabel --dry-run=server
kubectl rollout restart deployment --selector=app=nginx
kubectl scale --replicas=0 deployment -l app=batch
```

Quote selectors that contain spaces, `!` or parentheses.

Caveat: in `kubectl expose` and `kubectl run`, `-l` means `--labels` (labels
to *apply*), not a selector. `expose --selector` accepts equality-only
requirements.

## Field Selectors (`--field-selector`)

Operators: `=`, `==`, `!=`. Only a limited set of fields per type is supported
by the server.

```bash
kubectl get pods --field-selector status.phase=Running
kubectl get pods -A --field-selector spec.nodeName=node-1
kubectl delete pods --field-selector status.phase=Failed --dry-run=server
```

## Label Display

```bash
kubectl get pods --show-labels
kubectl get pods -L app -L version     # or -L app,version
kubectl get pods --show-kind
```

## Sorting

```bash
kubectl get pods --sort-by='{.metadata.creationTimestamp}'
kubectl get pods --sort-by='{.metadata.name}'
```

The field must be an integer or string.

## Watching

```bash
kubectl get pods -w                         # list, then stream changes
kubectl get pods --watch-only
kubectl get pods -w --output-watch-events   # emit ADDED/MODIFIED/DELETED events
```

Watches never exit on their own; avoid them in non-interactive automation.

## Large Lists

```bash
kubectl get pods -A --chunk-size=200     # default 500; 0 disables chunking
```

## Raw API Access

```bash
kubectl get --raw /api/v1/namespaces    # GET a raw URI with kubeconfig credentials
```
