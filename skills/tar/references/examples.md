# GNU tar Examples and Workflows

## Basic Examples

```bash
tar -cf archive.tar foo bar          # create from files foo and bar
tar -tvf archive.tar                 # list verbosely
tar -xf archive.tar                  # extract everything
```

## Workflow: Back Up a Directory and Verify It

```bash
# 1. Create, writing the archive outside the source tree
tar -czf /backups/www-$(date +%F).tar.gz -C /var www

# 2. Check it reads end to end (fails on corruption)
tar -tzf /backups/www-$(date +%F).tar.gz > /dev/null && echo "readable"

# 3. Compare against disk (exit 0 = identical, 1 = differences)
tar -dzf /backups/www-$(date +%F).tar.gz -C /var
```

## Workflow: Inspect Then Extract a Downloaded Release

```bash
tar -tf pkg-2.1.tar.xz | head            # does it have a top-level folder?
mkdir -p /opt/pkg
tar -xJf pkg-2.1.tar.xz -C /opt/pkg --strip-components=1
```

If there is no top-level folder ("tarbomb"), contain it:

```bash
tar -xf pkg.tar.gz --one-top-level        # -> ./pkg/
```

## Workflow: Multi-level Incremental Backups (listed-incremental)

```bash
# Level 0 (full). Snapshot file is created.
tar -czf data-L0.tar.gz -g /backups/data.snar /data
cp /backups/data.snar /backups/data.snar.L0

# Level 1 (changes since L0): start from a copy of the L0 snapshot
cp /backups/data.snar.L0 /backups/data.snar.L1
tar -czf data-L1-mon.tar.gz -g /backups/data.snar.L1 /data

# Force a new full dump while reusing the same snapshot file
tar -czf data-L0-new.tar.gz -g /backups/data.snar --level=0 /data

# Restore: extract full, then each increment in order.
# The snapshot file is not read when extracting; /dev/null is conventional.
tar -xzf data-L0.tar.gz     -g /dev/null -C /
tar -xzf data-L1-mon.tar.gz -g /dev/null -C /

# List an incremental archive
tar -tvzf data-L1-mon.tar.gz -g /dev/null
```

Simple date-based alternative (not deletion-aware):

```bash
tar -czf changed.tar.gz -N '2024-06-01' /data
tar -czf changed.tar.gz -N ./last-backup-marker /data   # mtime of a file
```

## Workflow: Reproducible Build Artifact

```bash
tar --sort=name \
    --mtime='2024-01-01 00:00:00 UTC' \
    --owner=0 --group=0 --numeric-owner \
    --format=gnu \
    -cf - -C build dist | gzip -n > dist.tar.gz
sha256sum dist.tar.gz
```

Use `--clamp-mtime` with `--mtime` to only lower timestamps that are newer.

## Remote and Pipe Examples

```bash
# Push a tree to a remote host
tar -czf - -C /srv app | ssh deploy@host 'tar -xzf - -C /srv'

# Pull and save remote archive locally
ssh admin@host 'tar -czf - -C / etc' > host-etc.tar.gz

# Use tar's remote archive support over ssh (host needs rmt)
tar -cvf backup@nas:/backups/home.tar --rsh-command=/usr/bin/ssh /home

# Copy a tree preserving permissions, using two tars
tar -cf - -C /src . | tar -xpf - -C /dst

# Download and extract in one step
curl -fsSL https://example.com/pkg.tar.gz | tar -xzf - -C /tmp/pkg
```

## Selecting Files

```bash
# Python sources only, NUL-safe
find src -type f -name '*.py' -print0 | tar -czf py.tar.gz --null -T -

# Files modified in the last day
find /data -type f -mtime -1 -print0 | tar -czf recent.tar.gz --null -T -

# Exclude common junk
tar -czf proj.tar.gz \
    --exclude-vcs \
    --exclude='node_modules' --exclude='*.pyc' --exclude='__pycache__' \
    project/

# Respect .gitignore files
tar -czf proj.tar.gz --exclude-vcs --exclude-vcs-ignores project/

# Skip directories marked with a custom tag file
tar -czf home.tar.gz --exclude-tag-all=.nobackup /home/me

# Don't recurse: archive a directory entry only
tar -cf dirs.tar --no-recursion project project/src

# Stay on one file system (skip /proc, /sys, mounted volumes)
tar -czf root.tar.gz --one-file-system -C / .
```

## Extracting Selectively

```bash
tar -xf a.tar.gz --wildcards '*/config/*.yaml'
tar -xf a.tar.gz --wildcards --exclude='*.md' 'project/*'
tar -xf a.tar.gz --ignore-case --wildcards '*readme*'

# Second stored copy of a file that was appended twice (-u / -r)
tar -xf a.tar --occurrence=2 project/file.txt

# Read one file without touching disk
tar -xOzf a.tar.gz project/VERSION
```

## Renaming with --transform

```bash
# Prefix every member with a directory
tar -czf out.tar.gz --transform='s,^,myapp-1.0/,' -C build .

# Rename on extraction
tar -xzf in.tar.gz --transform='s,^old-name,new-name,'

# Preview stored names
tar -tf out.tar.gz --show-transformed-names
```

## Processing Members with --to-command

```bash
# Checksum each file inside an archive without extracting
tar -xf archive.tar --to-command='sh -c "sha256sum | sed \"s|-|$TAR_FILENAME|\""'

# Count bytes per member
tar -xf archive.tar --to-command='sh -c "echo $TAR_FILENAME $TAR_SIZE; cat >/dev/null"'
```

## Splitting Across Volumes

```bash
# Multi-volume archive, 1 GiB per volume (tar prompts for next volume)
tar -cvf vol1.tar -M -L 1G /data
```

Compression cannot be combined with multi-volume archives in practice;
for split compressed archives, pipe through `split` instead:

```bash
tar -czf - /data | split -b 1G - data.tar.gz.part-
cat data.tar.gz.part-* | tar -xzf -
```

## Shell Script Pattern

```bash
#!/usr/bin/env bash
set -u
src=/data; dest=/backups/data-$(date +%F).tar.gz
tar -czf "$dest" --warning=no-file-changed -C "$(dirname "$src")" "$(basename "$src")"
rc=$?
case $rc in
  0) echo "backup ok" ;;
  1) echo "backup ok, but some files changed during read" ;;
  *) echo "backup FAILED (exit $rc)" >&2; rm -f "$dest"; exit "$rc" ;;
esac
```

## CI (GitHub Actions)

```yaml
- name: Package artifact
  run: |
    tar --sort=name --owner=0 --group=0 --numeric-owner \
        -czf artifact.tar.gz -C dist .
    tar -tzf artifact.tar.gz
```
