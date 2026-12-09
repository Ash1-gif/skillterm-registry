# GNU tar Troubleshooting

## Quick Diagnostics

```bash
tar --version                # confirm GNU tar and version
tar --show-defaults          # default -f, format, blocking factor
tar -tvf archive.tar.gz      # can it be read? what paths are inside?
echo $?                      # 0 ok, 1 differences/changed files, 2 fatal
```

## Exit Codes

| Code | Meaning | Typical action |
|------|---------|----------------|
| 0 | Success | - |
| 1 | `-d`: files differ. `-c`/`-r`/`-u`: files changed while archiving | Usually acceptable for live data; rerun or snapshot the source if exactness matters |
| 2 | Fatal error | Read stderr; archive is likely incomplete |
| other | Child process (gzip, xz, rmt, `--to-command`) exit code | Check compressor installed, disk space, input integrity |

## Common Issues

### tar writes garbage to the terminal / hangs waiting for input
**Cause:** `-f` omitted. This build defaults to `-f-` (stdout/stdin).
**Fix:** always pass `-f ARCHIVE`, e.g. `tar -czf out.tar.gz dir`.

### Archive named `v` or `z` appeared; "Cannot stat: No such file"
**Cause:** `-cfv archive.tar dir` — `f` consumed the next letter.
**Fix:** put `f` last: `tar -cvf archive.tar dir`.

### "Removing leading `/' from member names"
Informational. tar stores relative paths so extraction stays under the current
directory. To avoid it, archive with `-C`: `tar -czf x.tgz -C / etc`.
Only use `-P` if you really need absolute paths.

### "Not found in archive" when extracting one file
**Causes:** name differs from stored name (e.g. `./dir/file` vs `dir/file`), or
a glob was used without `--wildcards`.
**Fix:** copy the exact name from `tar -tf`, or
`tar -xf a.tar --wildcards '*file*'`.

### "file changed as we read it" (exit 1)
The source was modified during archiving. Use a filesystem snapshot or stop
writers. Silence it with `--warning=no-file-changed` (exit code is still 1).

### "File removed before we read it" / "Cannot open: Permission denied"
Use `--ignore-failed-read` to keep going without a nonzero exit for unreadable
files. Add `--warning=no-failed-read` to also suppress those warnings.
Run with sufficient privileges for system backups.

### "archive cannot contain itself; not dumped"
The output archive is inside the tree being archived. Write it elsewhere or
`--exclude` it.

### "This does not look like a tar archive" / "Unexpected EOF in archive"
- Truncated or not a tar (check with `file archive`).
- Compressed data piped through stdin without a compression flag: add
  `-z`/`-j`/`-J`/`--zstd`.
- Wrong compressor flag: try the matching one, or let tar detect from the file.
- See which decompressors tar tries: `tar --warning=decompress-program -xf archive`.

### "A lone zero block" / members missing after `-A`
Concatenated archives contain end-of-archive markers. Read with `-i`
(`--ignore-zeros`).

### `--delete` or `-A` fails on .tar.gz
Not supported on compressed archives. Decompress, operate, recompress:
```bash
gzip -d archive.tar.gz
tar --delete -f archive.tar path/to/member
gzip archive.tar
```

### Extracted files owned by odd UIDs / wrong permissions
Running as root restores archived owners and modes. Use
`--no-same-owner --no-same-permissions` (or `-o` on extract) to extract as
yourself with your umask. Use `--numeric-owner` when user names differ between
systems.

### Existing files were overwritten
Default extraction replaces files. Use `--skip-old-files`, `-k`
(`--keep-old-files`) or `--keep-newer-files`. Use `--backup=numbered` to keep
the replaced copies.

### Directory timestamps/permissions wrong after extract
Archive has unusual member order. Use `--delay-directory-restore`.

### "Cannot connect to host" with a filename containing `:`
`name:with:colons.tar` is parsed as `host:path`. Add `--force-local`.

### Archive is huge for VM disk images or database files
Use `-S` (`--sparse`) to skip unwritten holes.

### Extraction of an updated archive yields older content
After `-u`, several copies of a member exist and they extract in order. Pick
one with `--occurrence=N`, or rebuild the archive with `-c`.

### Option seemed to be ignored (`--exclude`, `-C`, `--transform`)
These are positional. Place them **before** the file names they affect.

## Warning Keywords (`--warning=KEYWORD` / `--warning=no-KEYWORD`)

| Context | Keywords |
|---------|----------|
| General | `all` (default), `none`, `filename-with-nuls`, `alone-zero-block` |
| Create | `cachedir`, `file-shrank`, `xdev`, `file-ignored`, `file-unchanged`, `ignore-archive`, `file-removed`, `file-changed`, `failed-read` (with `--ignore-failed-read`) |
| Extract | `existing-file`, `timestamp`, `contiguous-cast`, `symlink-cast`, `unknown-cast`, `ignore-newer`, `unknown-keyword`, `decompress-program`, `record-size` |
| Incremental extract | `rename-directory`, `new-directory`, `xdev`, `bad-dumpdir` |

## Getting Help

- `info tar` (authoritative manual), https://www.gnu.org/software/tar/manual
- Bug reports: bug-tar@gnu.org
