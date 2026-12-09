# Docker Command Reference

All commands from `docker --help` (Docker 29.6.1). Run `docker COMMAND --help` or `man docker-COMMAND` for full options of commands not detailed here.

## Common Commands

| Command | Aliases | Description |
|---------|---------|-------------|
| `run` | `container run` | Create and run a new container from an image |
| `exec` | `container exec` | Execute a command in a running container |
| `ps` | `container ls`, `container list`, `container ps` | List containers |
| `build` | `buildx build`, `builder build`, `image build`, `buildx b` | Build an image from a Dockerfile |
| `bake` | `buildx bake`, `buildx f` | Build from a file (bake definition) |
| `pull` | `image pull` | Download an image from a registry |
| `push` | `image push` | Upload an image to a registry |
| `images` | `image ls`, `image list` | List images |
| `login` | | Authenticate to a registry |
| `logout` | | Log out from a registry |
| `search` | | Search Docker Hub for images |
| `version` | | Show the Docker version information |
| `info` | | Display system-wide information |

## Management Commands

| Command | Description |
|---------|-------------|
| `builder` | Manage builds |
| `buildx` (plugin) | Docker Buildx |
| `compose` (plugin) | Docker Compose |
| `container` | Manage containers |
| `context` | Manage contexts |
| `image` | Manage images |
| `manifest` | Manage Docker image manifests and manifest lists |
| `network` | Manage networks |
| `plugin` | Manage plugins |
| `system` | Manage Docker |
| `volume` | Manage volumes |
| `swarm` | Manage Swarm |

## Other Commands

| Command | Description |
|---------|-------------|
| `attach` | Attach local stdin/stdout/stderr to a running container |
| `commit` | Create a new image from a container's changes |
| `cp` | Copy files/folders between a container and the local filesystem |
| `create` | Create a new container (without starting it) |
| `diff` | Inspect changes to files or directories on a container's filesystem |
| `events` | Get real time events from the server |
| `export` | Export a container's filesystem as a tar archive |
| `history` | Show the history of an image |
| `import` | Import the contents from a tarball to create a filesystem image |
| `inspect` | Return low-level information on Docker objects |
| `kill` | Kill one or more running containers |
| `load` | Load an image from a tar archive or STDIN |
| `logs` | Fetch the logs of a container |
| `pause` | Pause all processes within one or more containers |
| `port` | List port mappings or a specific mapping for the container |
| `rename` | Rename a container |
| `restart` | Restart one or more containers |
| `rm` | Remove one or more containers |
| `rmi` | Remove one or more images |
| `save` | Save one or more images to a tar archive (streamed to STDOUT by default) |
| `start` | Start one or more stopped containers |
| `stats` | Display a live stream of container(s) resource usage statistics |
| `stop` | Stop one or more running containers |
| `tag` | Create a tag TARGET_IMAGE that refers to SOURCE_IMAGE |
| `top` | Display the running processes of a container |
| `unpause` | Unpause all processes within one or more containers |
| `update` | Update configuration of one or more containers |
| `wait` | Block until one or more containers stop, then print their exit codes |

## Detailed Commands

### `docker ps`

```bash
docker ps [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--all` | `-a` | Show all containers (default: running only) |
| `--filter` | `-f` | Filter output based on conditions |
| `--format` | | `table`, `table TEMPLATE`, `json`, or `TEMPLATE` |
| `--last int` | `-n` | Show n last created containers, all states (default -1) |
| `--latest` | `-l` | Show the latest created container, all states |
| `--no-trunc` | | Don't truncate output |
| `--quiet` | `-q` | Only display container IDs |
| `--size` | `-s` | Display total file sizes |

### `docker images`

```bash
docker images [OPTIONS] [REPOSITORY[:TAG]]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--all` | `-a` | Show all images (default hides intermediate and dangling) |
| `--digests` | | Show digests |
| `--filter` | `-f` | Filter output based on conditions |
| `--format` | | `table`, `table TEMPLATE`, `json`, or `TEMPLATE` |
| `--no-trunc` | | Don't truncate output |
| `--quiet` | `-q` | Only show image IDs |
| `--tree` | | List multi-platform images as a tree (EXPERIMENTAL) |

### `docker pull`

```bash
docker pull [OPTIONS] NAME[:TAG|@DIGEST]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--all-tags` | `-a` | Download all tagged images in the repository |
| `--platform` | | Set platform if server is multi-platform capable |
| `--quiet` | `-q` | Suppress verbose output |

### `docker push`

```bash
docker push [OPTIONS] NAME[:TAG]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--all-tags` | `-a` | Push all tags of an image to the repository |
| `--platform` | | Push a single platform manifest (`os[/arch[/variant]]`, e.g. `linux/amd64`). Image index, other manifests and attestations are NOT pushed |
| `--quiet` | `-q` | Suppress verbose output |

### `docker login` / `docker logout`

```bash
docker login [OPTIONS] [SERVER]     # defaults to Docker Hub
docker logout [SERVER]              # default server defined by the daemon
```

| Option | Short | Description |
|--------|-------|-------------|
| `--username` | `-u` | Username |
| `--password-stdin` | | Read password / Personal Access Token from stdin (preferred) |
| `--password` | `-p` | Password or PAT, or `-` to read from stdin. Avoid literal values: they leak into shell history |

```bash
printf '%s' "$TOKEN" | docker login -u myuser --password-stdin ghcr.io
```

### `docker search`

```bash
docker search [OPTIONS] TERM
```

| Option | Short | Description |
|--------|-------|-------------|
| `--filter` | `-f` | Filter output based on conditions |
| `--format` | | Pretty-print using a Go template |
| `--limit int` | | Max number of results |
| `--no-trunc` | | Don't truncate output |

### `docker version`

```bash
docker version [OPTIONS]
```

| Option | Short | Description |
|--------|-------|-------------|
| `--format` | `-f` | `json` or a Go `TEMPLATE` |

## Global Options (before COMMAND)

| Option | Short | Description |
|--------|-------|-------------|
| `--config string` | | Client config location (default `~/.docker`) |
| `--context string` | `-c` | Context name; overrides `DOCKER_HOST` and `docker context use` |
| `--debug` | `-D` | Enable debug mode |
| `--host string` | `-H` | Daemon socket: `unix:///path`, `tcp://host:port/path`, `fd://*`, `fd://socketfd` |
| `--log-level string` | `-l` | `debug`, `info`, `warn`, `error`, `fatal` (default `info`) |
| `--tls` | | Use TLS; implied by `--tlsverify` |
| `--tlscacert string` | | CA file (default `~/.docker/ca.pem`) |
| `--tlscert string` | | Cert file (default `~/.docker/cert.pem`) |
| `--tlskey string` | | Key file (default `~/.docker/key.pem`) |
| `--tlsverify` | | Use TLS and verify the remote |
| `--version` | `-v` | Print version information and quit |
