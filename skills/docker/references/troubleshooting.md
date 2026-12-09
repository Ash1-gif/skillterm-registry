# Docker Troubleshooting

## Quick Diagnostics

```bash
docker -v                    # client version
docker version               # client + server; server section fails if daemon unreachable
docker info                  # daemon details
docker -D info               # with debug output
docker -l debug ps           # debug log level for one command
```

## Cannot connect to the Docker daemon

**Cause:** daemon not running, wrong socket/host, or a context/`DOCKER_HOST` pointing elsewhere.

**Check, in precedence order:**
1. `-c/--context` on the command line
2. `DOCKER_HOST` environment variable
3. Default context set with `docker context use`

```bash
echo "$DOCKER_HOST"
docker -H unix:///var/run/docker.sock version   # test the local socket explicitly
unset DOCKER_HOST                                # if it points at a stale host
```

For remote TCP daemons, port 2375 is the non-TLS default and 2376 the TLS default; use `--tlsverify` with `--tlscacert/--tlscert/--tlskey` (defaults under `~/.docker/`).

## "the input device is not a TTY"

`-t` was used without a terminal (CI, pipes). Drop `-t`; keep `-i` if you need to pipe stdin:

```bash
echo data | docker exec -i mycontainer cat
```

## Container exits immediately after `docker run -d`

The main process finished or crashed. Inspect:

```bash
docker ps -a                  # see status
docker logs <container>       # see output/errors
docker inspect <container>    # state, exit code, config
```

Run interactively to debug: `docker run --rm -it --entrypoint sh <image>`.

## Port not reachable from host

- `--expose` only documents a port; publish with `-p HOST:CONTAINER` or `-P`.
- Check mappings with `docker port <container>`.
- The app inside must listen on all interfaces, not only `127.0.0.1` in the container.

## Files on bind mount owned by root

Run as your user: `docker run -u "$(id -u):$(id -g)" -v "$PWD":/work ...`

## Wrong architecture / "exec format error"

Image platform does not match host. Choose explicitly:

```bash
docker pull --platform linux/amd64 <image>
docker run --platform linux/amd64 <image>
docker build --platform linux/arm64 -t app .
```

## Built image does not appear in `docker images`

The builder kept the result in cache only (common with non-default builders or multi-platform builds). Add `--load` (single platform) or `--push`, or use `-o` to export.

## Build output hides RUN logs / cache masks a change

```bash
docker build --progress plain --no-cache -t app .
docker build --no-cache-filter <stage> -t app .    # bust cache for one stage
docker build --pull -t app .                       # refresh base images
```

## Stale image when running `:latest`

`docker run --pull` defaults to `missing`. Use `--pull always` or `docker pull` first, or pin a digest (`image@sha256:...`).

## Pushed multi-arch image lost other platforms

`docker push --platform` pushes a single-platform manifest without the image index or attestations. Push without `--platform`, or build multi-platform with `docker build --platform ... --push`.

## Login problems

- Use `--password-stdin` with a token: `printf '%s' "$TOKEN" | docker login -u user --password-stdin SERVER`.
- `docker login` with no server targets Docker Hub; pass the registry host for others.
- Credentials are stored under the client config dir (`--config`, default `~/.docker`).

## Disk filling up

List before deleting, then remove specific items:

```bash
docker ps -a -s               # container sizes
docker images -a              # all images incl. intermediate
docker rm <container>         # remove stopped containers
docker rmi <image>            # remove images
```

Check `docker system --help`, `docker image --help`, `docker volume --help` for disk-usage and prune subcommands, and confirm with the user before running any bulk prune: it is irreversible.

## Getting Help

- `docker COMMAND --help`, `man docker-run`
- https://docs.docker.com/go/guides/
- https://docs.docker.com/go/formatting/
