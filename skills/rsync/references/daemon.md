# rsync Daemon Connections and Environment Variables

## Shell vs Daemon Transport

| Syntax | Transport |
|--------|-----------|
| `host:path` | Remote shell (ssh by default) |
| `host::module/path` | rsync daemon over TCP (port 873) |
| `rsync://host[:port]/module/path` | rsync daemon over TCP |

With the daemon transports:
- The first path element is a **module name**.
- Only one module can be accessed per command. Follow-up args like `::extra` are treated as paths inside the first module.
- The daemon may print a message of the day (MOTD). Use `--no-motd` to hide it, but that also hides the module list.

## Common Daemon Commands

```bash
# List available (listable) modules
rsync somehost.example.com::

# List files in a module (no DEST)
rsync host::module/path/

# Pull a whole module
rsync -av host::src /dest

# Push into a module
rsync -av ./data/ host::incoming/

# Alternate port
rsync -av --port=8730 host::module/ /dest/
rsync -av rsync://host:8730/module/ /dest/

# Multiple files from one module
rsync -aiv host::modname/file{1,2} host::modname/extra /dest/
rsync -aiv host::modname/first ::extra-file{1,2} /dest/
```

## Authentication

Modules may require a password. Avoid an interactive prompt in either of two ways:

```bash
# Preferred: password file
rsync -av --password-file=/etc/rsync.pass user@host::module/ /dest/

# Or environment variable
RSYNC_PASSWORD=... rsync -av user@host::module/ /dest/
```

WARNING: on some systems, environment variables are visible to all users. Prefer `--password-file` there, and never echo or log the password.

## Daemon Features over SSH (encrypted, no open port)

rsync can ssh in and spawn a single-use daemon that reads its config from the remote user's home directory. You must pass `--rsh`/`-e` explicitly; setting `RSYNC_RSH` does not enable this mode.

```bash
rsync -av --rsh=ssh host::module /dest

# Different ssh user vs rsync module user:
rsync -av -e "ssh -l ssh-user" rsync-user@host::module /dest
```

The `user@` prefix is the **rsync-user** for module authentication. Use `ssh -l` for the ssh login.

For a normal `::` daemon transfer, do NOT pass `-e`. Doing so changes the connection style.

## Proxies

```bash
# Through an HTTP proxy (must allow CONNECT to port 873)
export RSYNC_PROXY=proxyhost:3128
rsync -av host::module/ /dest/

# Through a program, e.g. ssh + netcat on a jump host (%H = target host, %% = literal %)
export RSYNC_CONNECT_PROG='ssh proxyhost nc %H 873'
rsync -av targethost1::module/src/ /dest/
rsync -av rsync://targethost2/module/src/ /dest/
```

If `RSYNC_SHELL` is set, that program runs the `RSYNC_CONNECT_PROG` command instead of the system() default shell.

## Running a Daemon

The server needs a running daemon (or an inetd entry) configured via `rsyncd.conf(5)`.

```bash
rsync --daemon --help                       # daemon options
rsync --daemon --config=/etc/rsyncd.conf
rsync --daemon --no-detach --port=8730      # foreground, alternate port
rsync --daemon --dparam=OVERRIDE             # override a global config parameter
```

See `man rsyncd.conf` for module definitions, auth users, chroot, etc. No daemon is needed for remote-shell (`host:path`) transfers.

## Environment Variables

| Variable | Description |
|----------|-------------|
| `RSYNC_RSH` | Default remote shell (same as `-e`). Doesn't enable daemon-over-ssh mode |
| `RSYNC_PASSWORD` | Daemon module password (visible to other users on some systems) |
| `RSYNC_PROXY` | `hostname:port` of a web proxy for daemon connections |
| `RSYNC_CONNECT_PROG` | Command used instead of a direct socket for daemon connections (`%H` = host) |
| `RSYNC_SHELL` | Shell used to run `RSYNC_CONNECT_PROG` |
| `RSYNC_OLD_ARGS` | `1` = old arg handling (like `--old-args`) |
| `RSYNC_PROTECT_ARGS` | `0` together with `RSYNC_OLD_ARGS=1` restores old remote-arg splitting |
