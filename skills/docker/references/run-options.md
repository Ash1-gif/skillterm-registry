# docker run / docker exec Options

## docker run

```bash
docker run [OPTIONS] IMAGE [COMMAND] [ARG...]
```

Aliases: `docker container run`. All options must come before `IMAGE`.

### Lifecycle and I/O

| Option | Short | Description |
|--------|-------|-------------|
| `--detach` | `-d` | Run in background, print container ID |
| `--interactive` | `-i` | Keep STDIN open even if not attached |
| `--tty` | `-t` | Allocate a pseudo-TTY |
| `--attach list` | `-a` | Attach to STDIN, STDOUT or STDERR |
| `--detach-keys string` | | Override key sequence for detaching |
| `--rm` | | Remove container and its anonymous volumes on exit |
| `--name string` | | Assign a name |
| `--restart string` | | Restart policy on exit (default `"no"`) |
| `--init` | | Run an init that forwards signals and reaps processes |
| `--sig-proxy` | | Proxy received signals to the process (default true) |
| `--stop-signal string` | | Signal to stop the container |
| `--stop-timeout int` | | Stop timeout in seconds |
| `--cidfile string` | | Write the container ID to a file |
| `--pull string` | | `always`, `missing`, `never` (default `missing`) |
| `--quiet` | `-q` | Suppress pull output |
| `--platform string` | | Platform if server is multi-platform capable |
| `--entrypoint string` | | Overwrite the image's default ENTRYPOINT |
| `--workdir string` | `-w` | Working directory inside the container |
| `--user string` | `-u` | `<name|uid>[:<group|gid>]` |
| `--group-add list` | | Additional groups |

### Environment and metadata

| Option | Short | Description |
|--------|-------|-------------|
| `--env list` | `-e` | Set environment variables (`KEY=VALUE`) |
| `--env-file list` | | Read env vars from a file |
| `--label list` | `-l` | Set metadata |
| `--label-file list` | | Line-delimited label file |
| `--annotation map` | | Annotation passed to the OCI runtime |

### Networking

| Option | Short | Description |
|--------|-------|-------------|
| `--publish list` | `-p` | Publish container port(s) to the host (e.g. `8080:80`) |
| `--publish-all` | `-P` | Publish all exposed ports to random host ports |
| `--expose list` | | Expose a port or range (does NOT publish to host) |
| `--network network` | | Connect to a network |
| `--network-alias list` | | Network-scoped alias |
| `--hostname string` | `-h` | Container host name |
| `--domainname string` | | NIS domain name |
| `--add-host list` | | Custom host-to-IP mapping (`host:ip`) |
| `--dns list` | | Custom DNS servers |
| `--dns-option list` | | DNS options |
| `--dns-search list` | | DNS search domains |
| `--ip ip` / `--ip6 ip` | | Static IPv4 / IPv6 address |
| `--mac-address string` | | MAC address |
| `--link list` | | Link to another container (legacy) |
| `--link-local-ip list` | | Link-local addresses |

### Storage

| Option | Short | Description |
|--------|-------|-------------|
| `--volume list` | `-v` | Bind mount a volume (`/host:/container`, `name:/container`) |
| `--mount mount` | | Attach a filesystem mount (`type=bind,source=...,target=...`) |
| `--tmpfs list` | | Mount a tmpfs directory |
| `--volumes-from list` | | Mount volumes from other container(s) |
| `--volume-driver string` | | Volume driver |
| `--read-only` | | Read-only root filesystem |
| `--storage-opt list` | | Storage driver options |
| `--shm-size bytes` | | Size of `/dev/shm` |

### Resources

| Option | Short | Description |
|--------|-------|-------------|
| `--memory bytes` | `-m` | Memory limit (e.g. `512m`, `2g`) |
| `--memory-reservation bytes` | | Memory soft limit |
| `--memory-swap bytes` | | Memory plus swap; `-1` for unlimited swap |
| `--memory-swappiness int` | | 0 to 100 (default -1) |
| `--cpus decimal` | | Number of CPUs |
| `--cpu-shares int` | `-c` | Relative CPU weight |
| `--cpu-period int` / `--cpu-quota int` | | CFS period / quota |
| `--cpu-rt-period int` / `--cpu-rt-runtime int` | | Real-time period / runtime (microseconds) |
| `--cpuset-cpus string` / `--cpuset-mems string` | | Allowed CPUs / MEMs (`0-3`, `0,1`) |
| `--pids-limit int` | | PIDs limit (`-1` unlimited) |
| `--ulimit ulimit` | | Ulimit options |
| `--blkio-weight uint16` | | Block IO weight 10-1000, 0 disables |
| `--blkio-weight-device list` | | Per-device block IO weight |
| `--device-read-bps` / `--device-write-bps list` | | Device read/write bytes per second |
| `--device-read-iops` / `--device-write-iops list` | | Device read/write IO per second |
| `--oom-kill-disable` | | Disable OOM killer |
| `--oom-score-adj int` | | Host OOM preference (-1000 to 1000) |
| `--gpus gpu-request` | | GPU devices (`all` for all GPUs) |
| `--cgroup-parent string` | | Parent cgroup |
| `--cgroupns string` | | `host`, `private`, or empty (daemon default) |

### Health checks

| Option | Description |
|--------|-------------|
| `--health-cmd string` | Command to check health |
| `--health-interval duration` | Time between checks (ms/s/m/h) |
| `--health-retries int` | Consecutive failures to report unhealthy |
| `--health-start-period duration` | Initialization period before retries count |
| `--health-start-interval duration` | Interval during start period |
| `--health-timeout duration` | Max time for one check |
| `--no-healthcheck` | Disable image HEALTHCHECK |

### Security and namespaces

| Option | Description |
|--------|-------------|
| `--cap-add list` / `--cap-drop list` | Add / drop Linux capabilities |
| `--security-opt list` | Security options |
| `--privileged` | Extended privileges (near host-level access; avoid) |
| `--use-api-socket` | Bind mount Docker API socket and auth (grants control of the daemon; avoid) |
| `--device list` | Add a host device |
| `--device-cgroup-rule list` | Add cgroup device rule |
| `--userns string` | User namespace |
| `--pid string` / `--ipc string` / `--uts string` | PID / IPC / UTS namespace |
| `--isolation string` | Isolation technology |
| `--runtime string` | Runtime for this container |
| `--sysctl map` | Sysctl options |
| `--log-driver string` / `--log-opt list` | Logging driver and options |

### Examples

```bash
# Health-checked service
docker run -d --name api -p 3000:3000 \
  --health-cmd 'wget -qO- http://localhost:3000/health || exit 1' \
  --health-interval 30s --health-retries 3 --health-timeout 5s \
  myapi:1.0

# Locked-down batch job
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL \
  -m 256m --cpus 0.5 --pids-limit 100 -u 1000:1000 myjob:1.0

# GPU workload
docker run --rm --gpus all myml:latest

# Container on a user network with alias
docker run -d --name db --network appnet --network-alias database postgres:17
```

## docker exec

```bash
docker exec [OPTIONS] CONTAINER COMMAND [ARG...]
```

Container must be running.

| Option | Short | Description |
|--------|-------|-------------|
| `--detach` | `-d` | Run command in background |
| `--detach-keys string` | | Override detach key sequence |
| `--env list` | `-e` | Set environment variables |
| `--env-file list` | | Read env vars from a file |
| `--interactive` | `-i` | Keep STDIN open |
| `--privileged` | | Extended privileges for the command |
| `--tty` | `-t` | Allocate a pseudo-TTY |
| `--user string` | `-u` | `<name|uid>[:<group|gid>]` |
| `--workdir string` | `-w` | Working directory |

```bash
docker exec -it web sh
docker exec web sh -c 'echo $PATH'        # single quotes: expand inside the container
echo "SELECT 1;" | docker exec -i db psql -U postgres   # pipe stdin: -i without -t
```
