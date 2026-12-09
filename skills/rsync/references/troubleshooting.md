# rsync Troubleshooting

## Quick Diagnostics

```bash
rsync --version                       # version, protocol, capabilities, algorithms
rsync -ain src/ dest/                 # what would change, and why (itemized)
rsync -avv -n src/ dest/              # also show skipped files
rsync -a --stderr=all -vvv src/ dest/ # heavy debugging
rsync user@host:/path/                # verify remote access and path (listing)
```

## Files Ended Up in an Extra Subdirectory (or Not)

**Cause:** the trailing slash on the source. `src` copies the directory itself; `src/` copies its contents.

**Fix:** use `rsync -a src/ dest/` to merge contents, or `rsync -a src dest/` to create `dest/src`. Verify with `-n` first.

## A File Was Created with the Name of My Intended Directory

**Cause:** the single-item rename rule. One source item, a destination that doesn't exist, and no trailing slash.

**Fix:** end the destination with `/` (`save/dir/`), create the directory first, or use `--mkpath`.

## Error About a Missing Destination Directory

**Cause:** only the final destination component may be missing.

**Fix:** add `--mkpath`, or create the path first.

## Every File Is Re-Transferred Each Run

Possible causes:
- **FAT or Windows destination with coarse timestamps.** Use `--modify-window=1`.
- **Times not preserved.** You omitted `-t` (or `-a`). Add `-t`.
- **Source restored by a tool that changed mtimes.** Use `--size-only` once, or `-c` (slow).
- **ext3 vs ext4 with nanosecond comparison configured in `~/.popt`.** Use `-@0`.

## Owner/Group Not Preserved

`-o` and devices need super-user rights on the receiver.
- Run the receiving side as root, e.g. `--rsync-path="sudo rsync"` if sudo is set up non-interactively.
- Or use `--fake-super` to store the attributes in xattrs.
- Use `--numeric-ids` when user names differ between hosts.

## Hard Links, ACLs or Xattrs Lost

`-a` does not include `-H`, `-A` or `-X`. Add them explicitly: `rsync -aHAX ...`.

## "rsync: command not found" on the Remote Side

rsync must be installed on both ends. Install it remotely, or point at it:

```bash
rsync -a --rsync-path=/opt/bin/rsync src/ host:dest/
```

## SSH Port / Key / Options

```bash
rsync -a -e "ssh -p 2222 -i ~/.ssh/key" src/ host:dest/
```

For daemon modules, the `user@` part of `host::module` is the rsync user. Pass the ssh user with `-e "ssh -l user"`.

## Remote Path with Spaces or Special Characters Fails

rsync 3.2.4+ preserves remote args, so quote once for the local shell only: `host:'my file.txt'`.

Legacy scripts that add their own escaping need `--old-args`, or `RSYNC_OLD_ARGS=1` with `RSYNC_PROTECT_ARGS=0`.

## Option Value with `~` Not Expanded

`--backup-dir=~/x` is not tilde-expanded by the shell. Use `--backup-dir ~/x` or `--backup-dir="$HOME/x"`.

## `-h` Printed Help Instead of Running

`-h` alone means `--help`. Combine it with other options (`-avh`) or use `--human-readable`.

## --delete Removed More Than Expected

**Prevention:**
- Always dry-run with `-ain --delete` first.
- Set `--max-delete=NUM`.
- Use `--backup --backup-dir=...` to keep removed files.
- Remember that `--delete-excluded` also removes excluded files from the destination.
- Double-check trailing slashes. Pointing `src/` at the wrong parent destination makes rsync delete everything that isn't in src.

## Transfer Hangs or Stalls

- Set `--timeout=SECONDS`, and `--contimeout=SECONDS` for daemons.
- Try `--stderr=all` to avoid messages clogging the protocol stream.
- Use `-P` or `--partial-dir` so a re-run resumes.

## High Memory or Slow Start on Huge Trees

Incremental recursion is disabled by `--delete-before`, `--delete-after`, `-m` and `--delay-updates`. Prefer `--delete` (`--delete-during`) or `--delete-delay`.

## Interrupted --inplace / --append Files

`--inplace` leaves files inconsistent after an interruption. Combined with `-u`, the partial file's fresh mtime can stop it from being re-sent. Rerun without `-u`, or with `-I`/`-c` for the affected files.

`--append` never verifies existing data; use `--append-verify` or a normal transfer if unsure.

## Case-Insensitive Destination (macOS/Windows)

Copying from a case-sensitive filesystem can collide names. Use `--no-links` or `--munge-links`. Better, build a safe list for `--files-from` and copy conflicting names to separate directories. With case-insensitive to case-insensitive copies, use `--delete-during`/`--delete-before` so case changes are applied.

## Rejected File List from a Remote Sender

rsync 3.2.5+ verifies that the remote file list matches what was requested and obeys your excludes. If you trust the sender and a legitimate transfer is rejected, `--trust-sender` disables those checks. Otherwise, copy into a dedicated directory.

## Old Remote rsync

- `--info` needs 3.1.0+ on the server.
- `--debug` is not forwarded since 3.2.0. Use `-M--debug=...` to send it to the remote side.
- `--stderr` was added in 3.2.3.
- If needed, force an older protocol with `--protocol=NUM`, or use `--old-dirs` for single-directory listings.

## Getting Help

- `man rsync`, `man rsyncd.conf`, `rsync --help`, `rsync --daemon --help`
- https://download.samba.org/pub/rsync/rsync.1
- https://rsync.samba.org/
