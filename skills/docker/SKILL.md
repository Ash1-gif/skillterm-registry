---
name: docker
description: |
  Docker CLI (client for the Docker daemon) for building images, running and
  managing containers, and moving images to and from registries. Use when the
  user wants to run a container, open a shell in a running container, build an
  image from a Dockerfile, use buildx/bake, pull/push/tag images, log in to a
  registry, list or inspect containers and images, view logs, copy files in or
  out of a container, limit CPU/memory, publish ports, mount volumes, or point
  the CLI at a remote daemon via contexts/DOCKER_HOST. Triggers on: docker,
  docker run, docker exec, docker ps, docker build, docker buildx, docker bake,
  Dockerfile, container, image, registry, docker login, docker push, docker
  pull, docker logs, docker compose, port mapping, bind mount, multi-platform
  build, "shell into container", "containerize this app".
metadata:
  version: "1.0.0"
  tool-version: "29.6.1"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[OPTIONS] COMMAND [ARG...]"
  tags:
    - containers
    - devops
    - build
---

# Docker

`docker` is the command-line client for the Docker daemon (`dockerd`). It creates and runs containers from images, builds images (via BuildKit/buildx), and pushes/pulls images to registries.

## Overview

- **Image**: read-only template, named `[registry/]repository[:tag]` or pinned by `@DIGEST`.
- **Container**: a running (or stopped) instance of an image. Identified by ID or `--name`.
- **Daemon / context**: the CLI talks to a daemon. Target selection order: `-c/--context` overrides `DOCKER_HOST`, which overrides the default context set with `docker context use`.
- Many short commands are aliases of management commands: `docker ps` = `docker container ls`, `docker images` = `docker image ls`, `docker build` = `docker buildx build`, `docker run` = `docker container run`.
- `buildx` and `compose` are CLI plugins (marked `*` in `docker --help`); run `docker compose --help` / `docker buildx --help` for their subcommands.

General syntax: **global options go before the command, command options go before the image/container, and anything after the image is the command passed to the container.**

```bash
docker [GLOBAL OPTIONS] COMMAND [COMMAND OPTIONS] IMAGE|CONTAINER [ARGS...]
docker -c myremote run --rm -e DEBUG=1 alpine:3 env   # "env" runs inside the container
```

## Quick Checks

```bash
docker version                 # client + server versions (fails on server part if daemon unreachable)
docker version --format json   # machine-readable
docker info                    # system-wide info about the daemon
docker -v                      # client version only, e.g. "Docker version 29.6.1, build 8900f1d"
```

## Common Operations

### Run containers

```bash
# One-off command, remove container (and its anonymous volumes) when it exits
docker run --rm alpine:3 echo hello

# Interactive shell (needs both -i and -t)
docker run --rm -it ubuntu bash

# Background service with name, published port, env vars, restart policy
docker run -d --name web -p 8080:80 -e APP_ENV=prod --restart no nginx

# Bind-mount current dir and set working dir
docker run --rm -v "$PWD":/src -w /src node:22 npm test

# Same mount with --mount syntax (more explicit)
docker run --rm --mount type=bind,source="$PWD",target=/src -w /src node:22 npm test

# Env from file, run as current user (avoids root-owned files on bind mounts)
docker run --rm --env-file .env -u "$(id -u):$(id -g)" -v "$PWD":/work -w /work python:3 python app.py

# Override the image ENTRYPOINT (args after image become the new args)
docker run --rm --entrypoint sh alpine:3 -c 'echo from sh'

# Resource limits
docker run -d --name worker -m 512m --cpus 1.5 --pids-limit 200 myimage:1.0

# Force a specific platform / always pull fresh
docker run --rm --platform linux/amd64 --pull always myimage:latest

# Hardened run
docker run --rm --read-only --cap-drop ALL --init myimage:1.0
```

See [references/run-options.md](references/run-options.md) for every `docker run` flag.

### Execute in a running container

```bash
docker exec -it web sh                         # shell (use bash if the image has it)
docker exec web ls /etc                        # non-interactive command
docker exec -u root -w /tmp web id             # as another user, in another dir
docker exec -e FOO=bar web printenv FOO        # extra env for this exec only
docker exec -d web touch /tmp/marker           # run in background
```

### List and inspect

```bash
docker ps                      # running containers
docker ps -a                   # all containers, including stopped
docker ps -q                   # IDs only (for scripting)
docker ps -l                   # latest created container
docker ps -n 5                 # last 5 created
docker ps -s                   # include sizes
docker ps --no-trunc           # full IDs and commands
docker ps --format json        # one JSON object per container

docker images                  # images (hides intermediate/dangling)
docker images -a --digests     # all images with digests
docker images nginx            # filter by REPOSITORY[:TAG]
docker images -q               # image IDs only

docker inspect web             # low-level JSON for any object (container, image, network, volume...)
docker logs web                # container logs
docker top web                 # processes in container
docker stats                   # live resource usage
docker port web                # port mappings
docker diff web                # filesystem changes vs image
docker history nginx           # image layers
```

### Lifecycle

```bash
docker stop web                # graceful stop
docker start web               # start a stopped container
docker restart web
docker kill web                # immediate kill
docker pause web && docker unpause web
docker rename web web-old
docker wait web                # block until it stops, print exit code
docker update -m 1g web        # change config of an existing container (see docker update --help)
```

### Copy files

```bash
docker cp web:/etc/nginx/nginx.conf ./nginx.conf   # container -> host
docker cp ./site web:/usr/share/nginx/html         # host -> container
```

### Remove (destructive)

```bash
docker rm web                  # remove a stopped container
docker rmi myimage:old         # remove an image

# Safe bulk pattern: list first, review, then remove
docker ps -a                   # review
docker rm $(docker ps -aq)     # removes ALL stopped containers listed
```

Stop a container before `docker rm`; check `docker rm --help` / `docker system --help` for force and prune options before using them. Removing containers started without `--rm` does not delete their named volumes.

### Build images

```bash
docker build -t myapp:1.0 .                          # Dockerfile in current dir
docker build -t myapp:1.0 -f docker/Dockerfile.prod .
docker build -t myapp:dev --target dev .             # specific stage
docker build --build-arg VERSION=1.2.3 -t myapp:1.2.3 .
docker build --no-cache --pull -t myapp:fresh .      # no cache, refresh base images
docker build --progress plain -t myapp .             # full logs incl. RUN output
docker build --secret id=npmrc,src=$HOME/.npmrc -t myapp .   # secret not baked into layers
docker build --ssh default -t myapp .                # forward SSH agent
docker build --check .                               # lint Dockerfile, no build
docker build --platform linux/amd64,linux/arm64 -t user/myapp:1.0 --push .   # multi-platform to registry
docker build -q -t myapp .                           # print only image ID
```

See [references/build-and-bake.md](references/build-and-bake.md) for all build and bake options.

### Registries

```bash
# Log in non-interactively (preferred: token via stdin, never on the command line)
printf '%s' "$REGISTRY_TOKEN" | docker login -u myuser --password-stdin registry.example.com
docker login                                  # Docker Hub, interactive prompt
docker logout registry.example.com

docker pull nginx:1.27
docker pull nginx@sha256:<digest>             # pin by digest
docker pull --platform linux/arm64 nginx
docker tag myapp:1.0 registry.example.com/team/myapp:1.0
docker push registry.example.com/team/myapp:1.0
docker push -a registry.example.com/team/myapp   # all tags
docker search --limit 10 postgres
```

### Save / load / export

```bash
docker save myapp:1.0 > myapp.tar            # image(s) to tar (stdout by default)
docker load < myapp.tar                      # image(s) from tar
docker export web > web-fs.tar               # container filesystem (no image metadata/history)
docker import web-fs.tar myapp:flat          # tarball -> filesystem image
docker commit web myapp:snapshot             # image from container's changes
```

### Remote daemons and contexts

```bash
docker -H ssh://user@host ps                 # one-off host override
DOCKER_HOST=tcp://host:2376 docker --tlsverify info
docker -c staging ps                         # use a named context
docker context use staging                   # make it the default (see docker context --help)
```

## Global Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--config` | | Client config dir | `~/.docker` |
| `--context` | `-c` | Context to use (overrides `DOCKER_HOST` and `docker context use`) | |
| `--debug` | `-D` | Debug mode | off |
| `--host` | `-H` | Daemon socket (`unix://...`, `tcp://host:port`, ...) | `unix:///var/run/docker.sock` |
| `--log-level` | `-l` | `debug`, `info`, `warn`, `error`, `fatal` | `info` |
| `--tls` / `--tlsverify` | | Use TLS / use TLS and verify remote | off |
| `--tlscacert`, `--tlscert`, `--tlskey` | | TLS files | `~/.docker/{ca,cert,key}.pem` |
| `--version` | `-v` | Print version and quit | |

TCP port defaults: 2375 without TLS, 2376 with `--tls`/`--tlsverify`.

## Output Formatting for Scripts

`ps`, `images`, and `version` accept `--format`:
- `table` (default), `table TEMPLATE`, `json`, or a Go `TEMPLATE`.
- Prefer `--format json` and parse with `jq`; use `-q` when you only need IDs.
- Use `--no-trunc` when you need full IDs/commands.
- Formatting reference: https://docs.docker.com/go/formatting/

```bash
docker ps -a --format json | jq -r '.Names'
docker images --format json
docker version --format json
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DOCKER_HOST` | Daemon to connect to; overridden by `-c/--context` |

## Pitfalls

- **Argument order matters.** Options after the image name are passed to the container, not to Docker: `docker run alpine --rm ls` is wrong; use `docker run --rm alpine ls`.
- **`-it` in CI**: `-t` requires a TTY. In non-interactive pipelines use `-i` alone (or neither) or the command fails with a TTY error.
- **`--expose` does not publish.** Use `-p HOST:CONTAINER` (or `-P` for random host ports) to reach a container from the host.
- **Quote `$PWD` in volume paths** (`-v "$PWD":/src`) to survive spaces.
- **`docker build` is `docker buildx build`.** With a non-default builder, results may stay in the build cache only; add `--load` to get the image into `docker images`, or `--push` to send it to a registry. Multi-platform builds generally need `--push` (or an `-o` output).
- **Secrets**: never pass secrets via `--build-arg` or `ENV` (they persist in image history); use `--secret`. Never use `docker login -p` (visible in shell history and process list); use `--password-stdin`.
- **`docker push --platform`** pushes only that single-platform manifest; the image index and attestations are not pushed.
- **`--rm` removes anonymous volumes** too. Use named volumes or bind mounts for data you want to keep.
- **`--privileged`, `--use-api-socket`, `-v /var/run/docker.sock:...`** give the container control over the host. Avoid unless explicitly required.
- **`--pull` default is `missing`**: `latest` will not refresh automatically. Use `--pull always` or `docker pull` first.
- **Destructive commands** (`rm`, `rmi`, `kill`, `system` prune operations) have no dry-run: list targets with `ps -a` / `images` first, and confirm with the user before bulk removal.

## Reference Files

- [references/commands.md](references/commands.md): every top-level and management command with aliases.
- [references/run-options.md](references/run-options.md): complete `docker run` and `docker exec` options.
- [references/build-and-bake.md](references/build-and-bake.md): `docker build` (buildx) and `docker bake` options and recipes.
- [references/troubleshooting.md](references/troubleshooting.md): common failures and fixes.

## See Also

- `man docker`, `man docker-run`, `docker COMMAND --help`
- https://docs.docker.com/go/guides/
- https://docs.docker.com/go/formatting/
