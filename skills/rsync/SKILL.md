---
name: rsync
description: |
  rsync is a fast file-copying tool for local copies, remote copies over SSH, and rsync daemons. Its delta-transfer algorithm sends only the parts of files that changed. Use it to copy, sync, mirror or back up directories, push and pull files to and from servers over ssh, and make incremental hard-link snapshots with --link-dest. It can also resume interrupted large transfers, preview changes with a dry run, delete extraneous destination files safely, and filter files with include and exclude rules. Triggers on: rsync, sync folders, mirror directory, copy to server, backup over ssh, incremental backup, resume transfer, rsync --delete, trailing slash, rsync exclude, rsync daemon, rsync://, host::module, scp alternative.
metadata:
  version: "1.0.0"
  tool-version: "3.2.7"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[OPTION...] SRC... [USER@]HOST:DEST"
  tags:
    - file-transfer
    - backup
    - sync
    - ssh
---

# rsync

rsync is a fast, versatile file-copying tool. It copies locally, to or from another host over any remote shell (usually ssh), or to or from an rsync daemon. Its delta-transfer algorithm sends only the differences between source files and existing destination files. People use it for backups and mirroring, and as a better `cp`/`scp`.

## Key Concepts (read before running anything)

- **Syntax**: `rsync [OPTION...] SRC... DEST`. One side may be remote. rsync cannot copy between two remote hosts.
- **`:` vs `::`**:
  - A single colon (`host:path`) uses a remote shell (ssh).
  - A double colon (`host::module/path`) or an `rsync://host[:port]/module/path` URL connects directly to an rsync daemon on TCP port 873. The first path element is then a **module name**, not a directory.
- **Trailing slash on SOURCE matters**:
  - `rsync -a src/foo /dest` creates `/dest/foo/...`. This copies the directory by name.
  - `rsync -a src/foo/ /dest` puts foo's *contents* into `/dest/...`.
  - These two are equivalent: `rsync -av /src/foo /dest` and `rsync -av /src/foo/ /dest/foo`.
- **Quick check**: by default rsync skips a file when its size and modification time match. `-c` compares checksums instead. `-I` transfers everything. `--size-only` compares size only.
- **No DEST = listing**: with one SRC and no DEST, rsync lists files in `ls -l` style and copies nothing.
- **rsync must be installed on both machines** for remote transfers. If it is not on the remote `PATH`, use `--rsync-path=PROGRAM`.
- **`-a` (archive) = `-rlptgoD`**. It does **not** include hard links (`-H`), ACLs (`-A`), xattrs (`-X`), atimes (`-U`) or crtimes (`-N`).

## Installation

rsync is usually preinstalled on Linux and macOS, or available from the system package manager. Check the version and compiled-in capabilities:

```bash
rsync --version        # or -V; repeat (-VV) for JSON output
```

## Common Operations

### Copy a directory locally (like an improved cp)
```bash
rsync -a src/ dest/            # contents of src into dest
rsync -ai src/ dest/           # also itemize each change
```

### Copy a directory to a different name
```bash
rsync -ai foo/ bar/            # trailing slash on source: contents of foo into bar
```

### Copy a single file to a new name
```bash
rsync -ai src/foo.c save/bar.c # creates save/bar.c (if bar.c is not a directory)
```

### Push to a remote host over ssh
```bash
rsync -avz ./site/ user@host:/var/www/site/
```

### Pull from a remote host
```bash
rsync -avz user@host:/var/log/app/ ./app-logs/
```

### Use a custom ssh command (port, key, options)
```bash
rsync -av -e "ssh -p 2222 -i ~/.ssh/deploy_key" ./dist/ user@host:/srv/app/
# or set the default for the session:
export RSYNC_RSH="ssh -p 2222"
```

### Preview changes first (dry run)
```bash
rsync -ain src/ dest/          # -n = --dry-run, -i = --itemize-changes
```

### Mirror exactly (delete extraneous files at dest). DESTRUCTIVE
```bash
# 1. Always preview:
rsync -ain --delete src/ dest/
# 2. Then run, with a safety cap on deletions:
rsync -ai --delete --max-delete=100 src/ dest/
```

### Show progress and allow resume of large files
```bash
rsync -aP bigfile.iso user@host:/data/          # -P = --partial --progress
rsync -a --info=progress2 src/ dest/            # one overall progress line
rsync -a --partial-dir=.rsync-partial src/ host:dest/   # keep partials out of the way
```

### Exclude files and directories
```bash
rsync -a --exclude='.git/' --exclude='*.tmp' --exclude='node_modules/' ./ host:proj/
rsync -a --exclude-from=excludes.txt ./ host:proj/
rsync -aC ./ host:proj/        # -C: ignore files the way CVS does
```

### Copy only specific files from a list
```bash
rsync -a --files-from=list.txt /src/root/ host:/dest/
# Note: with --files-from, -a does NOT imply -r. Add -r if list entries are dirs to recurse into.
```

### Preserve full path structure (-R)
```bash
rsync -avR /foo/bar/baz.c remote:/tmp/      # creates /tmp/foo/bar/baz.c
rsync -avR /foo/./bar/baz.c remote:/tmp/    # "./" trims: creates /tmp/bar/baz.c
```

### Create missing destination directories
```bash
rsync -a --mkpath src/ host:/new/deep/path/   # like mkdir -p for the dest path
```

### Incremental snapshot backups with hard links
```bash
# Unchanged files are hard-linked to the previous snapshot. Use absolute paths.
rsync -a --delete --link-dest=/backups/2026-12-08 /home/joe/ /backups/2026-12-09/
```

### Keep backups of overwritten/deleted files
```bash
rsync -a --delete --backup --backup-dir=/backups/changed-$(date +%F) src/ dest/
rsync -ab --suffix=.bak src/ dest/     # rename old copies in place with .bak suffix
```

### Move files (delete from source after transfer)
```bash
rsync -aiv --remove-source-files rhost:/tmp/{file1,file2}.c ~/src/
# Removes source FILES only (not directories). Destructive for the source side.
```

### List files without copying
```bash
rsync host:/var/log/              # one SRC, no DEST => listing
rsync --list-only -r src/
rsync somehost.example.com::      # list modules on an rsync daemon
```

### Limit bandwidth / time
```bash
rsync -a --bwlimit=5m src/ host:dest/        # limit socket I/O bandwidth
rsync -a --stop-after=60 src/ host:dest/     # stop after 60 minutes
rsync -a --timeout=300 src/ host:dest/       # abort if I/O stalls 300s
```

### Rsync daemon transfers
```bash
rsync -av host::src /dest                    # module "src"
rsync -av rsync://host:8730/module/path/ /dest/
rsync -av --password-file=/etc/rsync.pass user@host::module/ /dest/
```
See [Daemon & Environment](references/daemon.md).

## Quick Options Reference

| Option | Short | Purpose |
|--------|-------|---------|
| `--archive` | `-a` | `-rlptgoD`: recurse, symlinks, perms, times, group, owner, devices/specials |
| `--verbose` | `-v` | More output. `-vv` shows skipped files too |
| `--itemize-changes` | `-i` | Per-file change summary (best with `-n`) |
| `--dry-run` | `-n` | Trial run with no changes made |
| `--compress` | `-z` | Compress data during transfer (useful over slow links) |
| `--human-readable` | `-h` | Human-readable numbers (**`-h` alone = help**) |
| `--progress` / `-P` | | Progress; `-P` = `--partial --progress` |
| `--delete` | | Delete extraneous files from dest dirs |
| `--max-delete=NUM` | | Don't delete more than NUM files |
| `--exclude=PATTERN` | | Exclude matching files |
| `--include=PATTERN` | | Don't exclude matching files |
| `--hard-links` | `-H` | Preserve hard links (not in `-a`) |
| `--acls` / `--xattrs` | `-A` / `-X` | Preserve ACLs / extended attributes (not in `-a`) |
| `--checksum` | `-c` | Compare by checksum, not mtime+size (slow, reads all data) |
| `--update` | `-u` | Skip files newer on receiver |
| `--rsh=COMMAND` | `-e` | Remote shell to use |
| `--mkpath` | | Create missing destination path components |
| `--one-file-system` | `-x` | Don't cross filesystem boundaries |
| `--numeric-ids` | | Don't map uid/gid by name |
| `--stats` | | File-transfer statistics |

Full list: [references/options.md](references/options.md).

## Pitfalls an Agent Must Avoid

1. **Trailing slash confusion.** `src` vs `src/` decides whether an extra directory level is created at the destination. Combined with `--delete`, a mistake here can wipe the wrong tree. Decide deliberately, then dry-run.
2. **`--delete` without a dry run.** Always run `-ain --delete` first, inspect the deletions, then rerun without `-n`. Add `--max-delete=NUM` in scripts.
3. **`--delete-excluded`** also deletes destination files that match your excludes. Use it only when that is intended.
4. **`-h` alone prints help.** It means `--human-readable` only when combined with other options.
5. **Single-item rename trap.** `rsync -ai src/*.c save/dir` creates a *file* named `save/dir` if the glob matches one file and `save/dir` does not exist. Add a trailing slash to the destination (`save/dir/`) or make sure the directory exists.
6. **Missing destination parents.** By default only the last component of the destination path may be missing. Use `--mkpath` otherwise.
7. **Tilde after `=` isn't expanded by the shell.** Write `--backup-dir ~/old` (space-separated) or use `$HOME`, not `--backup-dir=~/old`.
8. **Option order matters with `--no-OPTION`.** `-a --no-o` turns off owner; `--no-o -a` turns it back on.
9. **`-a` isn't everything.** Add `-H -A -X` for a full system-level copy. Preserving owner (`-o`) and devices needs super-user rights on the receiver. `--fake-super` stores privileged attributes in xattrs instead.
10. **Remote filenames with spaces.** Since 3.2.4, args are passed through unchanged, so `host:'a simple file.pdf'` works. Old scripts that add their own escaping need `--old-args` (or `RSYNC_OLD_ARGS=1`).
11. **Don't add `-e`/`--rsh` for `::` daemon transfers.** Doing so switches to daemon-over-remote-shell mode.
12. **Untrusted remote sources.** Pull into a dedicated directory (`~/host1-files`), not into `~` or another important directory.
13. **FAT/Windows destinations.** Use `--modify-window=1` (2-second timestamp resolution), or every file looks changed.
14. **`--inplace` / `--append`.**
    - `--inplace` leaves files inconsistent if interrupted. Avoid it on files others are using, and avoid combining it with `-u`.
    - `--append` assumes existing receiver data is identical. Use it only for growing files such as logs.
15. **`--remove-source-files` deletes from the source.** Never combine it with `-n` expectations: a dry run shows what *would* go, but the real run removes the originals.
16. **Case-insensitive destinations** (macOS/Windows filesystems) can collide filenames. Consider `--munge-links` or `--no-links` and see the troubleshooting guide.
17. **Remote wildcards.**
    - Local globs are expanded by your shell before rsync runs.
    - Quote remote paths so the local shell doesn't expand them.
    - Fetch several remote files with brace expansion (`host:file{3,4}`) or extra `:path` args (`host:file1 :file2`).

## Output & Scripting

- rsync is silent by default. Use `-v`, `-i`, `--stats`, or the fine-grained `--info=FLAGS` / `--debug=FLAGS` options. List the available flags with `--info=help` and `--debug=help`.
- Use `-q` in cron to suppress non-error messages.
- `--log-file=FILE` logs to a file. `--out-format=FORMAT` customizes the per-file output.
- Check the exit status: non-zero means an error occurred.
- `--stderr=all` writes all messages to stderr (useful when debugging).

## Reference Files

- [Complete options reference](references/options.md): all flags, grouped by purpose
- [Examples & workflows](references/examples.md): backups, deploys, mirroring, filtering, batch mode
- [Daemon mode & environment variables](references/daemon.md): `::`, `rsync://`, auth, proxies, RSYNC_* variables
- [Troubleshooting](references/troubleshooting.md): common problems and fixes

## See Also

- `man rsync`, `man rsyncd.conf`, `rsync --daemon --help`
- Online manpage: https://download.samba.org/pub/rsync/rsync.1
- Project site: https://rsync.samba.org/
