# docker build and docker bake

`docker build` is an alias of `docker buildx build` (BuildKit). Also aliased as `docker builder build`, `docker image build`, `docker buildx b`.

```bash
docker build [OPTIONS] PATH | URL | -
```

## docker build Options

| Option | Short | Description |
|--------|-------|-------------|
| `--tag stringArray` | `-t` | Image name `[registry/]repository[:tag]` (repeatable) |
| `--file string` | `-f` | Dockerfile name (default `PATH/Dockerfile`) |
| `--target string` | | Build a specific stage |
| `--build-arg stringArray` | | Build-time variables `KEY=VALUE` |
| `--build-context stringArray` | | Additional contexts `name=path` |
| `--platform stringArray` | | Target platform(s), e.g. `linux/amd64,linux/arm64` |
| `--load` | | Shorthand for `--output=type=docker` (load into local image store) |
| `--push` | | Shorthand for `--output=type=registry,unpack=false` |
| `--output stringArray` | `-o` | Output destination, e.g. `type=local,dest=path` |
| `--no-cache` | | Do not use cache |
| `--no-cache-filter stringArray` | | Do not cache specified stages |
| `--pull` | | Always attempt to pull referenced images |
| `--cache-from stringArray` | | External cache sources (`user/app:cache`, `type=local,src=dir`) |
| `--cache-to stringArray` | | Cache export (`user/app:cache`, `type=local,dest=dir`) |
| `--secret stringArray` | | Secret: `id=mysecret[,src=/local/secret]` |
| `--ssh stringArray` | | SSH agent/keys: `default|<id>[=<socket>|<key>[,<key>]]` |
| `--progress string` | | `auto`, `none`, `plain`, `quiet`, `rawjson`, `tty` (default `auto`) |
| `--quiet` | `-q` | Suppress output, print image ID |
| `--iidfile string` | | Write image ID to a file |
| `--metadata-file string` | | Write build result metadata to a file |
| `--label stringArray` | | Image metadata |
| `--annotation stringArray` | | Image annotation |
| `--attest stringArray` | | Attestations, e.g. `type=sbom,generator=image` |
| `--sbom string` | | Shorthand for `--attest=type=sbom` |
| `--provenance string` | | Shorthand for `--attest=type=provenance` |
| `--call string` | | `build` (default), `check`, `outline`, `targets` |
| `--check` | | Shorthand for `--call=check` |
| `--builder string` | | Builder instance (default `default`) |
| `--network string` | | Network mode for RUN instructions |
| `--add-host strings` | | Host-to-IP mapping `host:ip` |
| `--allow stringArray` | | Extra entitlements: `network.host`, `security.insecure`, `device`, `buildx.local.delete` |
| `--policy stringArray` | | Policy configuration |
| `--resource stringArray` | | Build container limits (`memory=2g`, `cpu-quota=50000`) |
| `--shm-size bytes` | | Shared memory for build containers |
| `--ulimit ulimit` | | Ulimit options |
| `--cgroup-parent string` | | Parent cgroup for RUN |
| `--debug` | `-D` | Debug logging |

## Build Recipes

```bash
# Standard tagged build, two tags
docker build -t myapp:1.4.0 -t myapp:latest .

# Build from stdin Dockerfile with no context
docker build -t tiny - < Dockerfile

# Build from a remote Git context
docker build -t myapp https://github.com/org/repo.git

# Inspect without building
docker build --call targets .      # list stages/targets
docker build --call outline .      # show build args and secrets used
docker build --check .             # Dockerfile lint checks

# Show RUN output when debugging
docker build --progress plain --no-cache -t myapp .

# Export build output files to a local dir instead of an image
docker build -o type=local,dest=./out --target artifacts .

# Registry cache for CI
docker build -t reg.example.com/app:sha \
  --cache-from reg.example.com/app:cache \
  --cache-to reg.example.com/app:cache \
  --push .

# Secrets at build time (in Dockerfile: RUN --mount=type=secret,id=npmrc ...)
docker build --secret id=npmrc,src=$HOME/.npmrc -t myapp .

# Multi-platform image straight to a registry
docker build --platform linux/amd64,linux/arm64 -t reg.example.com/app:1.0 --push .

# SBOM + provenance attestations
docker build --sbom true --provenance true -t reg.example.com/app:1.0 --push .

# Capture ID / metadata for later steps
docker build --iidfile image.id --metadata-file build.json -t myapp .
```

## docker bake

```bash
docker bake [OPTIONS] [TARGET...]
```

Builds one or more targets from a bake definition file (aliases: `docker buildx bake`, `docker buildx f`).

| Option | Short | Description |
|--------|-------|-------------|
| `--file stringArray` | `-f` | Build definition file(s) |
| `--list string` | | List targets or variables |
| `--print` | | Print resolved options without building (dry run) |
| `--set stringArray` | | Override target value `targetpattern.key=value` |
| `--var stringArray` | | Set variable `name=value` |
| `--load` | | Shorthand for `--set=*.output=type=docker` |
| `--push` | | Shorthand for `--set=*.output=type=registry` |
| `--no-cache` | | Do not use cache |
| `--pull` | | Always pull referenced images |
| `--sbom string` | | Shorthand for `--set=*.attest=type=sbom` |
| `--provenance string` | | Shorthand for `--set=*.attest=type=provenance` |
| `--call string` | | `build` (default), `check`, `outline`, `targets` |
| `--check` | | Shorthand for `--call=check` |
| `--allow stringArray` | | Allow access to resources |
| `--builder string` | | Builder instance |
| `--metadata-file string` | | Write result metadata |
| `--progress string` | | Progress output type |
| `--policy stringArray` | | Global policy options |
| `--debug` | `-D` | Debug logging |

```bash
docker bake --list targets             # what can be built
docker bake --print                    # resolved config, no build
docker bake                            # build default target
docker bake app worker                 # specific targets
docker bake --set app.tags=myapp:dev --load app
docker bake --var TAG=1.2.3 --push
docker bake -f docker-bake.hcl -f override.hcl --print
```

Always run `--print` first when changing `--set`/`--var` overrides to confirm what will be built and where it will be pushed.
