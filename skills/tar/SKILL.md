---
name: tar
description: |
  GNU tar archiving utility for bundling files and directories into a single archive
  (.tar, .tar.gz/.tgz, .tar.bz2, .tar.xz, .tar.zst) and listing, extracting, comparing,
  appending to or deleting from archives. Use when asked to create a tarball, compress a
  directory, unpack or extract a .tar.gz/.tgz/.tar.xz/.tar.bz2/.tar.zst file, list or
  inspect what is inside an archive, extract a single file, strip the top-level folder,
  exclude files (node_modules, .git) from a backup, make incremental or reproducible
  archives, stream a directory over ssh, or interpret tar exit codes and errors.
  Triggers on: tar, tarball, tar.gz, tgz, untar, unpack archive, extract archive,
  compress folder, tar -xzf, tar -czf, tar -tvf, --strip-components, --exclude,
  incremental backup, listed-incremental.
metadata:
  version: "1.0.0"
  tool-version: "1.35"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "{-c|-x|-t|-r|-u|-d|-A|--delete} [-f ARCHIVE] [OPTIONS] [FILE|MEMBER...]"
  tags:
    - archiving
    - compression
    - backup
    - filesystem
---

# tar (GNU tar 1.35)

GNU tar stores many files in a single archive file (or tape device) and restores
them, preserving directory structure, permissions, ownership and timestamps.
Compression (gzip, bzip2, xz, zstd, lzip, lzma, lzop, compress) is applied by
piping through an external program.

## Overview

- **Exactly one operation mode** is required per invocation: `-c` create, `-x`
  extract, `-t` list, `-r` append, `-u` update, `-d` compare, `-A` concatenate,
  `--delete`, `--test-label`.
- **`-f ARCHIVE` names the archive.** Without `-f`, tar uses `$TAPE`, then its
  compiled-in default. On this build the default is `-f-` (stdout/stdin), so
  `tar -c dir` writes binary data to your terminal. Always pass `-f`.
- **Non-option arguments** are files to add (create/append/update/compare) or
  member names to act on (extract/list/delete).
- Directories are archived **recursively** unless `--no-recursion`.
- Leading `/` is **stripped** from member names on create (unless `-P`), so
  archives extract relative to the current directory (or `-C DIR`).

Check what this build defaults to: `tar --show-defaults`.

## Option Syntax (the #1 source of mistakes)

Three styles, all equivalent:

```bash
tar cfv etc.tar /etc                       # traditional: letters, then args in letter order
tar -cvf etc.tar /etc                      # short options, clustered
tar -c -v -f etc.tar /etc                  # short options, separate
tar --create --verbose --file=etc.tar /etc # long options
```

Rules:
- In a short-option cluster, an option that takes an argument must be **last**:
  `-cvf archive.tar` is correct; `-cfv archive.tar` makes `v` the archive name.
- Optional arguments must be attached with no space: `-g/tmp/snar.db`,
  `--occurrence=2`, `--one-top-level=out`, `--checkpoint=1000`.
- Long options may be abbreviated if unambiguous (`--cre`), but write them in
  full in scripts.
- `-C DIR` is **order-sensitive**: it affects everything after it on the
  command line. Put selection options (`--exclude`, `-C`, `--transform`)
  **before** the file names they should apply to.

## Common Operations

### Create archives

```bash
# Plain tar of a directory
tar -cf project.tar project/

# gzip (.tar.gz / .tgz)
tar -czf project.tar.gz project/

# bzip2 / xz / zstd
tar -cjf project.tar.bz2 project/
tar -cJf project.tar.xz project/
tar --zstd -cf project.tar.zst project/

# Let the suffix pick the compressor (-a / --auto-compress)
tar -caf project.tar.xz project/

# Custom compressor with options (program must accept -d for decompression)
tar -I 'zstd -19 -T0' -cf project.tar.zst project/

# Verbose: print each file as it is added
tar -cvzf project.tar.gz project/
```

### Create from another directory (avoid absolute/long paths in archive)

```bash
# Archive /var/www/site as "site/..." rather than "var/www/site/..."
tar -czf site.tar.gz -C /var/www site

# Archive the *contents* of a dir with no top-level folder
tar -czf site.tar.gz -C /var/www/site .
```

### List contents (do this before extracting anything)

```bash
tar -tf archive.tar            # names only
tar -tvf archive.tar.gz        # ls -l style listing
tar -tvf archive.tar.gz --utc --full-time   # exact UTC timestamps
tar -tf archive.tar.gz | head -20           # see the top-level layout
```

### Extract

```bash
# Extract everything into the current directory
tar -xf archive.tar
tar -xzf archive.tar.gz        # explicit gzip
tar -xJf archive.tar.xz        # explicit xz

# Extract into a specific (existing) directory
mkdir -p /tmp/out && tar -xf archive.tar.gz -C /tmp/out

# Extract into a subdirectory named after the archive (archive.tar.gz -> archive/)
tar -xf archive.tar.gz --one-top-level
tar -xf archive.tar.gz --one-top-level=mydir

# Drop the leading "project-1.2/" component from every path
tar -xzf project-1.2.tar.gz --strip-components=1 -C /opt/project
```

GNU tar recognizes common compressed archives when reading a file, but passing
`-z`/`-j`/`-J`/`--zstd` explicitly is always safe and is needed when reading
from a pipe (`-f -`).

### Extract specific members

```bash
# Exact member names (as shown by -t)
tar -xf archive.tar project/README.md project/src/main.c

# Glob patterns: --wildcards is required for member selection on extract/list
tar -xf archive.tar.gz --wildcards '*.conf'
tar -tf archive.tar.gz --wildcards 'project/docs/*'

# Print a single file to stdout without writing to disk
tar -xOf archive.tar.gz project/config.yaml
tar -xzf archive.tar.gz -O project/config.yaml | grep key

# Take a member list from a file
tar -xf archive.tar -T members.txt
```

Quote patterns so the shell does not expand them.

### Exclude files

```bash
tar -czf src.tar.gz --exclude='*.log' --exclude='node_modules' project/
tar -czf src.tar.gz --exclude-vcs project/          # skips .git, .svn, etc.
tar -czf src.tar.gz --exclude-vcs-ignores project/  # honor .gitignore etc.
tar -czf src.tar.gz -X exclude-patterns.txt project/
tar -czf home.tar.gz --exclude-caches ~/            # skip dirs with CACHEDIR.TAG
```

Exclusion patterns are wildcards by default and match after any `/`
(`--no-anchored`), so `--exclude=build` excludes every `build` anywhere.
Use `--anchored` to match from the start of the name.

### Archive a list of files (from find)

```bash
# NUL-separated list: safe for spaces, newlines and names starting with "-"
find project -name '*.py' -print0 | tar -czf py.tar.gz --null -T -

# Newline-separated list file
tar -czf files.tar.gz -T filelist.txt
```

Without `--null`/`--verbatim-files-from`, names in a `-T` file starting with `-`
are treated as **options**. Use `--add-file=-weird-name` for a single such file.

### Compare archive vs. disk

```bash
tar -df backup.tar            # report differences; exit 1 if any differ
tar -dzf backup.tar.gz -C /restore/root
```

### Append / update / concatenate / delete (uncompressed archives only)

```bash
tar -rf archive.tar newfile.txt        # append files
tar -uf archive.tar project/           # append only files newer than archived copy
tar -Af base.tar extra.tar             # append another archive's members
tar --delete -f archive.tar project/secret.txt
```

- `-u` does **not** replace old copies; it appends new versions. Extraction
  then writes each version in turn, so the last one wins.
  Use `--occurrence=N` to pick a specific copy.
- `--delete` and `-A` do not work on compressed archives. Decompress, modify,
  recompress.
- After `-A` with multiple archives, members of later archives may need
  `-i` (`--ignore-zeros`) to be read.

### Stream over ssh / pipes

```bash
# Copy a directory tree to a remote host (no temp file)
tar -czf - -C /src project | ssh user@host 'tar -xzf - -C /dest'

# Pull a remote directory to local
ssh user@host 'tar -czf - -C /var/log app' | tar -xzf - -C ./logs

# Copy a tree locally preserving everything
tar -cf - -C /src . | tar -xpf - -C /dst
```

## Overwrite Control (extraction safety)

Default behavior overwrites existing files. Choose explicitly:

| Option | Effect on existing files |
|--------|--------------------------|
| `-k`, `--keep-old-files` | Don't replace; treat as **error** (nonzero exit) |
| `--skip-old-files` | Don't replace; silently skip |
| `--keep-newer-files` | Don't replace files newer than archive copy |
| `--overwrite` | Overwrite existing files |
| `-U`, `--unlink-first` | Remove each file before extracting over it |
| `--recursive-unlink` | **Empty whole directory hierarchies** before extracting a dir (destructive) |
| `--keep-directory-symlink` | Keep existing symlinks to directories |
| `--no-overwrite-dir` | Keep metadata of existing directories |
| `-w`, `--interactive` | Ask for confirmation for every action |

tar has no dry-run flag. The "dry-run" for extraction is `tar -tvf` (list) and
for creation is listing the result afterwards.

## Permissions and Ownership

| Option | Meaning |
|--------|---------|
| `-p`, `--preserve-permissions` | Apply archived permissions (default for root) |
| `--no-same-permissions` | Apply umask (default for ordinary users) |
| `--same-owner` | Restore archived ownership (default for root) |
| `--no-same-owner` / `-o` (on extract) | Extract as yourself (default for ordinary users) |
| `--numeric-owner` | Use numeric UID/GID, not names |
| `--owner=NAME[:UID]`, `--group=NAME[:GID]` | Force owner/group of added files |
| `--mode=CHANGES` | Force symbolic mode on added files, e.g. `--mode='go-w'` |
| `-m`, `--touch` | Don't restore mtime; use extraction time |
| `--acls`, `--xattrs`, `--selinux` | Store/restore ACLs, extended attributes, SELinux contexts |

Running as root restores archived owners and permissions by default. For
untrusted archives, add `--no-same-owner --no-same-permissions`.

## Common Patterns

### Safely extract an untrusted archive

```bash
mkdir -p /tmp/untrusted-x && cd /tmp/untrusted-x
tar -tvf /path/to/download.tar.gz        # inspect: look for ../, absolute paths, devices
tar -xzf /path/to/download.tar.gz -C /tmp/untrusted-x \
    --no-same-owner --no-same-permissions --skip-old-files
```

Never add `-P` (`--absolute-names`) when extracting untrusted input: it keeps
leading `/` and can write anywhere.

### Rename paths while archiving or extracting

```bash
# Store project/ as release-1.0/
tar -czf release.tar.gz --transform='s,^project,release-1.0,' project/
tar -tf release.tar.gz --show-transformed-names
```

### Reproducible (byte-identical) archives

```bash
tar --sort=name --mtime='2024-01-01 00:00:00 UTC' \
    --owner=0 --group=0 --numeric-owner \
    -cf - project/ | gzip -n > project.tar.gz
```

### Incremental backups

```bash
tar -czf full.tar.gz -g backup.snar /data           # level 0 (snapshot created)
cp backup.snar backup.snar.l0                       # keep a copy for next level-1
tar -czf incr1.tar.gz -g backup.snar /data          # only changes since last run
# Restore: extract in order; snapshot contents are not needed
tar -xzf full.tar.gz  -g /dev/null -C /
tar -xzf incr1.tar.gz -g /dev/null -C /
```

See [examples](references/examples.md) for multi-level schemes.

### Progress and totals for big archives

```bash
tar -czf big.tar.gz --checkpoint=1000 --totals /data
```

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Some files differ. With `-d`: archive differs from disk. With `-c`/`-r`/`-u`: some files changed while being read, so the archive is not an exact copy |
| `2` | Fatal, unrecoverable error |
| other | A child process failed (e.g. compressor, rmt); tar returns its exit code |

In scripts, treat `1` during backups of live data as a warning, not a failure,
if that is acceptable. Use `--warning=no-file-changed` to silence the message.
Use `--ignore-failed-read` to not fail on unreadable files.

## Destructive Options: Handle With Care

- `--remove-files`: deletes source files after adding them. Verify the archive
  first (`tar -tf`, `tar -df`) or avoid in automation.
- `--delete`: rewrites the archive in place; not for tapes or compressed files.
- `--overwrite`, `-U`, `--recursive-unlink`: replace or wipe existing data on extract.
- `-P`: absolute paths; extraction can overwrite system files.
- `-c` on an existing archive path silently replaces it.
- `--restrict` disables some potentially harmful options. Use it when running
  tar with untrusted arguments.

## Pitfalls

- **Missing `-f`** → tar reads or writes stdin/stdout (this build) or a tape device.
- **`-cfv name`** → archive named `v`. Keep `f` last in clusters.
- **Archive inside its own source**: `tar -czf backup.tgz .` may try to include
  itself (warning `ignore-archive`). Write the archive outside the source tree.
- **Globs on extract need `--wildcards`**; otherwise names must match exactly
  as stored (check with `-t`, including any `./` prefix).
- **`./` prefix**: archives created with `-C dir .` store members as `./file`;
  extract with `./file`, not `file`.
- **Symlinks** are stored as links. Use `-h` to archive their targets,
  `--hard-dereference` for hard links.
- **Mount points**: use `--one-file-system` to avoid crossing into /proc, NFS, etc.
- **Sparse files** (VM images, DB files): add `-S` to avoid bloating the archive.
- **Filename with a colon** (`backup:2024.tar`) is treated as `host:path`
  remote archive. Add `--force-local`.
- **Option order**: `-C` and `--exclude`-style options apply to arguments that
  follow them.

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `TAPE` | Default archive when `-f` is omitted |
| `VERSION_CONTROL` | Default backup policy for `--backup` (`none`/`off`, `t`/`numbered`, `nil`/`existing`, `never`/`simple`) |
| `SIMPLE_BACKUP_SUFFIX` | Backup suffix (default `~`) |
| `TAR_*` | Set by tar for `--to-command` and `-F` scripts (`TAR_FILENAME`, `TAR_SIZE`, `TAR_MODE`, ...) |

## Quick Reference

- Full option catalogue by category: [references/options.md](references/options.md)
- Workflows (backups, remote, reproducible, find pipelines, `--to-command`): [references/examples.md](references/examples.md)
- Errors, warnings and fixes: [references/troubleshooting.md](references/troubleshooting.md)

## See Also

- `info tar` (authoritative full manual), https://www.gnu.org/software/tar/manual
- gzip(1), bzip2(1), xz(1), zstd(1), lzop(1), rmt(8)
