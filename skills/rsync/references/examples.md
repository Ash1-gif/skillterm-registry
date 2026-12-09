# rsync Examples and Workflows

## Basic Examples

```bash
# Transfer *.c from cwd to ~/src on host foo (glob expanded by local shell)
rsync -t *.c foo:src/

# Pull remote dir src/bar into /data/tmp/bar, archive mode + compression
rsync -avz foo:src/bar /data/tmp

# Pull the CONTENTS of src/bar into /data/tmp (trailing slash)
rsync -avz foo:src/bar/ /data/tmp

# Copy the remote user's home dir contents / a daemon module's contents into /dest
rsync -av host: /dest
rsync -av host::module /dest

# Several remote files in one command
rsync -aiv host:file1 :file2 host:file{3,4} /dest/

# Remote filename with spaces (3.2.4+ preserves it)
rsync -aiv host:'a simple file.pdf' /dest/
```

## Workflow: Safe Mirror with --delete

```bash
# Step 1: preview everything, including deletions
rsync -ain --delete /srv/data/ backup:/mirror/data/

# Step 2: review the output, then run for real with a deletion cap
rsync -ai --delete --max-delete=500 /srv/data/ backup:/mirror/data/

# Optional: keep deleted/overwritten files rather than losing them
rsync -ai --delete --backup-dir=/mirror/deleted-$(date +%F) /srv/data/ backup:/mirror/data/
```

Note: a `--backup-dir` given as a relative path is resolved relative to the destination directory. Prefer an absolute path or one starting with `../`.

## Workflow: Daily Home Directory Backup (cron)

```bash
# From the man page: per-user daily backup to bkhost
rsync -aiz . bkhost:backup/joe/

# Quiet version for cron with a log file
rsync -az -q --log-file="$HOME/.rsync-backup.log" "$HOME/" bkhost:backup/joe/
```

## Workflow: Rotating Hard-Link Snapshots

```bash
#!/bin/bash
set -euo pipefail
SRC=/home/joe/
BASE=/backups/joe
TODAY=$(date +%F)
PREV=$(ls -1d "$BASE"/????-??-?? 2>/dev/null | tail -n 1 || true)

if [ -n "$PREV" ]; then
  rsync -a --delete --link-dest="$PREV" "$SRC" "$BASE/$TODAY/"
else
  rsync -a "$SRC" "$BASE/$TODAY/"
fi
```

Unchanged files are hard links into the previous snapshot, so each snapshot looks complete but only changed files use new space.

## Workflow: Full-Fidelity System Copy

```bash
# Add hard links, ACLs, xattrs; stay on one filesystem; keep numeric ids
sudo rsync -aHAXx --numeric-ids /  /mnt/newroot/
```

## Workflow: Deploy a Build to a Server

```bash
rsync -avz --delete --exclude='.git/' --exclude='*.map' \
  -e "ssh -p 2222" ./dist/ deploy@web1:/srv/app/current/
```

## Workflow: Resume a Huge Transfer

```bash
rsync -aP --timeout=120 big.iso user@host:/data/
# Re-run the same command after an interruption; partial data is reused.

# Keep partial files in a hidden dir instead of at the final name:
rsync -a --partial-dir=.rsync-partial --info=progress2 big/ host:/data/big/
```

## Workflow: Move Files (Pull and Delete from Source)

```bash
rsync -aiv --remove-source-files rhost:/tmp/{file1,file2}.c ~/src/
```

## Filtering Examples

```bash
# Exclude VCS dirs and temp files
rsync -a --exclude='.git/' --exclude='*.swp' src/ dest/

# Patterns from a file
rsync -a --exclude-from=.rsync-excludes src/ dest/

# Per-directory .rsync-filter files
rsync -aF src/ dest/

# CVS-style ignores
rsync -aC src/ dest/

# Skip big files, prune dirs that end up empty
rsync -a --max-size=100m -m src/ dest/

# Exact file list (NUL-delimited, e.g. from find -print0)
find . -name '*.pdf' -print0 | rsync -a --from0 --files-from=- ./ host:/pdfs/
```

Filter rules have a priority order: earlier rules take precedence over later ones. Put specific includes before broad excludes. See the FILTER RULES section of `man rsync` for full pattern semantics.

## Relative Paths

```bash
rsync -avR /foo/bar/baz.c remote:/tmp/       # -> /tmp/foo/bar/baz.c
rsync -avR /foo/./bar/baz.c remote:/tmp/     # -> /tmp/bar/baz.c
(cd /foo; rsync -avR bar/baz.c remote:/tmp/) # old-rsync alternative
```

## Copying to Windows/FAT or Between Odd Filesystems

```bash
rsync -rt --modify-window=1 photos/ /media/usb/photos/
# FAT can't hold Unix owners/perms, so use -rt instead of -a.
```

## Untrusted Remote Sources

```bash
# Don't pull into ~ directly; use a dedicated dir
rsync -aiv host1:dir1 ~/host1-files
```

## Fine-Grained Output

```bash
rsync -a --info=progress2 src/ dest/                 # overall progress
rsync -avv --info=stats2,misc1,flist0 src/ dest/
rsync -avA --del --debug=del2,acl src/ dest/
rsync -aiv {-M,}--debug=del2 src/ dest/              # debug on both sides
rsync -a --info=help                                 # list info flags
```

## Batch Mode (apply the same update to many destinations)

```bash
# Record the update while updating dest1
rsync -a --write-batch=update.batch src/ /mnt/dest1/
# Record only, without touching a destination
rsync -a --only-write-batch=update.batch src/ /mnt/dest1/
# Replay onto another copy that was identical to dest1's old state
rsync -a --read-batch=update.batch /mnt/dest2/
```

## Bandwidth and Time Limits

```bash
rsync -a --bwlimit=2m src/ host:dest/
rsync -a --stop-at=2026-12-10T06:00 src/ host:dest/
rsync -a --stop-after=90 src/ host:dest/
```

## Changing Ownership and Permissions on the Fly

```bash
rsync -a --chown=www-data:www-data site/ /var/www/site/
rsync -a --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r site/ host:/var/www/site/
rsync -a --no-o --no-g src/ dest/        # archive but don't preserve owner/group
```
