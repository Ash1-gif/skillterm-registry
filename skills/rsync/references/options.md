# rsync Options Reference (3.2.7)

Taken from `rsync --help` and `man rsync`.

**Parameter syntax.** An option parameter can be written as `--option=param`, `--option param`, `-o=param`, `-o param` or `-oparam` (the last three only for options with a short form).

**Negation.** Most options can be turned off with `--no-OPTION`, using either the long or short name, e.g. `--no-perms`, `--no-D`, `--no-R`. Position matters: options are applied left to right.

## Verbosity and Output

| Option | Short | Description |
|--------|-------|-------------|
| `--verbose` | `-v` | Increase verbosity. `-v` lists transferred files plus a summary. `-vv` adds skipped files. More is for debugging |
| `--info=FLAGS` | | Fine-grained info output, e.g. `--info=progress2`, `--info=stats2,misc1,flist0`. `--info=help` lists the flags |
| `--debug=FLAGS` | | Fine-grained debug output, e.g. `--debug=del2,acl`. `--debug=help` lists the flags. Not forwarded to the server since 3.2.0: use `{-M,}--debug=del2` to apply it to both sides |
| `--stderr=e\|a\|c` | | stderr mode: `errors` (default), `all`, `client` |
| `--quiet` | `-q` | Suppress non-error messages (good for cron) |
| `--no-motd` | | Suppress the daemon MOTD. Also suppresses the `host::` module list |
| `--stats` | | File-transfer statistics |
| `--8-bit-output` | `-8` | Leave high-bit characters unescaped |
| `--human-readable` | `-h` | Human-readable numbers (`-h` alone = `--help`) |
| `--progress` | | Show progress during the transfer |
| `-P` | | Same as `--partial --progress` |
| `--itemize-changes` | `-i` | Change summary for every update |
| `--out-format=FORMAT` | | Output updates using FORMAT |
| `--log-file=FILE` | | Log to FILE |
| `--log-file-format=FMT` | | Format for the log file |
| `--list-only` | | List files instead of copying |
| `--outbuf=N\|L\|B` | | Output buffering: None, Line, Block |
| `--version` | `-V` | Version and capabilities. `-VV` gives JSON |
| `--help` | `-h` | Help (only when `-h` is used alone) |

## File Selection: Quick Check

| Option | Short | Description |
|--------|-------|-------------|
| `--checksum` | `-c` | Skip based on checksum, not mod-time and size. Reads all data on both sides (slow) |
| `--ignore-times` | `-I` | Don't skip files that match size and time (transfers more) |
| `--size-only` | | Skip files that match in size |
| `--modify-window=NUM` | `-@` | Timestamp tolerance in seconds. Use `1` for FAT. A negative value compares nanoseconds (receiver 3.1.3+) |
| `--update` | `-u` | Skip files that are newer on the receiver |
| `--existing` | | Skip creating new files on the receiver |
| `--ignore-existing` | | Skip updating files that exist on the receiver |
| `--max-size=SIZE` | | Don't transfer files larger than SIZE |
| `--min-size=SIZE` | | Don't transfer files smaller than SIZE |

## Recursion and Paths

| Option | Short | Description |
|--------|-------|-------------|
| `--archive` | `-a` | `-rlptgoD`. No `-A`, `-X`, `-U`, `-N`, `-H`. Does not imply `-r` with `--files-from` |
| `--recursive` | `-r` | Recurse into directories |
| `--inc-recursive` | `--i-r` | Incremental recursion (default with `-r` when both sides are 3.0.0+) |
| `--no-inc-recursive` | `--no-i-r` | Scan the full file list before transferring |
| `--dirs` | `-d` | Transfer directories without recursing |
| `--old-dirs` | `--old-d` | Like `--dirs` when talking to an old rsync |
| `--relative` | `-R` | Use relative path names (send full paths; `/./` marks where the path starts) |
| `--no-implied-dirs` | | Don't send implied dirs with `--relative` |
| `--mkpath` | | Create the destination's missing path components |
| `--one-file-system` | `-x` | Don't cross filesystem boundaries |
| `--prune-empty-dirs` | `-m` | Prune empty directory chains from the file list |

## Links

| Option | Short | Description |
|--------|-------|-------------|
| `--links` | `-l` | Copy symlinks as symlinks |
| `--copy-links` | `-L` | Replace symlinks with their referent file or dir |
| `--copy-unsafe-links` | | Transform only "unsafe" symlinks |
| `--safe-links` | | Ignore symlinks that point outside the tree |
| `--munge-links` | | Munge symlinks to make them safe and unusable |
| `--copy-dirlinks` | `-k` | Transform a symlink to a dir into the referent dir |
| `--keep-dirlinks` | `-K` | Treat a symlinked dir on the receiver as a dir |
| `--hard-links` | `-H` | Preserve hard links |

## Attributes

| Option | Short | Description |
|--------|-------|-------------|
| `--perms` | `-p` | Preserve permissions |
| `--executability` | `-E` | Preserve executability |
| `--chmod=CHMOD` | | Affect file and/or directory permissions |
| `--acls` | `-A` | Preserve ACLs (implies `-p`) |
| `--xattrs` | `-X` | Preserve extended attributes |
| `--owner` | `-o` | Preserve owner (super-user only) |
| `--group` | `-g` | Preserve group |
| `--devices` | | Preserve device files (super-user only) |
| `--copy-devices` | | Copy device contents as a regular file |
| `--write-devices` | | Write to devices as files (implies `--inplace`) |
| `--specials` | | Preserve special files |
| `-D` | | Same as `--devices --specials` |
| `--times` | `-t` | Preserve modification times |
| `--atimes` | `-U` | Preserve access times |
| `--open-noatime` | | Avoid changing the atime on opened files |
| `--crtimes` | `-N` | Preserve create times (not supported in this build: "no crtimes") |
| `--omit-dir-times` | `-O` | Omit directories from `--times` |
| `--omit-link-times` | `-J` | Omit symlinks from `--times` |
| `--super` | | Receiver attempts super-user activities |
| `--fake-super` | | Store and recover privileged attributes using xattrs |
| `--numeric-ids` | | Don't map uid/gid values by user or group name |
| `--usermap=STRING` | | Custom username mapping |
| `--groupmap=STRING` | | Custom group name mapping |
| `--chown=USER:GROUP` | | Simple username/group name mapping |
| `--copy-as=USER[:GROUP]` | | Specify the user and optional group for the copy |

## Deletion (destructive: dry-run first)

| Option | Description |
|--------|-------------|
| `--delete` | Delete extraneous files from destination dirs |
| `--del` | Alias for `--delete-during` |
| `--delete-before` | Delete before the transfer (disables incremental recursion) |
| `--delete-during` | Delete during the transfer (the default mode for `--delete` since 3.0.0) |
| `--delete-delay` | Find deletions during the transfer, delete after it |
| `--delete-after` | Delete after the transfer (disables incremental recursion) |
| `--delete-excluded` | Also delete excluded files from destination dirs |
| `--delete-missing-args` | Delete missing source args from the destination |
| `--ignore-missing-args` | Ignore missing source args without error |
| `--ignore-errors` | Delete even if there are I/O errors |
| `--force` | Force deletion of dirs even if not empty |
| `--max-delete=NUM` | Don't delete more than NUM files |
| `--remove-source-files` | Sender removes synchronized files (not dirs) |

## Backups

| Option | Short | Description |
|--------|-------|-------------|
| `--backup` | `-b` | Rename existing destination files before they are replaced or deleted |
| `--backup-dir=DIR` | | Store backups under DIR (implies `-b`). A relative path is relative to the destination |
| `--suffix=SUFFIX` | | Backup suffix (default `~` without `--backup-dir`, empty with it) |

Without `--backup-dir`, `-b` forces `--omit-dir-times`. With `--delete`, it also auto-adds the filter `-f "P *~"` at the end of your rules. Your own trailing `*` rules can make that auto-added rule unreachable.

## Transfer Behaviour

| Option | Short | Description |
|--------|-------|-------------|
| `--inplace` | | Update destination files in place (implies `--partial`; conflicts with `--partial-dir` and `--delay-updates`) |
| `--append` | | Append data onto shorter files (only for growing files with identical existing content) |
| `--append-verify` | | Like `--append`, but includes the old data in the checksum |
| `--partial` | | Keep partially transferred files |
| `--partial-dir=DIR` | | Put partial files into DIR |
| `--delay-updates` | | Put all updated files into place at the end |
| `--whole-file` | `-W` | Copy whole files without the delta algorithm |
| `--sparse` | `-S` | Turn sequences of nulls into sparse blocks |
| `--preallocate` | | Allocate destination files before writing |
| `--fsync` | | fsync every written file |
| `--temp-dir=DIR` | `-T` | Create temporary files in DIR |
| `--fuzzy` | `-y` | Find a similar file to use as basis if there is no destination file |
| `--compare-dest=DIR` | | Also compare destination files relative to DIR |
| `--copy-dest=DIR` | | Same, and include copies of unchanged files |
| `--link-dest=DIR` | | Hard-link to files in DIR when unchanged |
| `--block-size=SIZE` | `-B` | Force a fixed checksum block size |
| `--checksum-choice=STR` | `--cc` | Checksum algorithm. This build has xxh128, xxh3, xxh64, md5, md4, sha1, none |
| `--checksum-seed=NUM` | | Block/file checksum seed (advanced) |
| `--max-alloc=SIZE` | | Change a memory allocation limit |
| `--trust-sender` | | Trust the remote sender's file list |

## Compression

| Option | Short | Description |
|--------|-------|-------------|
| `--compress` | `-z` | Compress file data during the transfer |
| `--compress-choice=STR` | `--zc` | Compression algorithm. This build has zstd, lz4, zlibx, zlib, none |
| `--compress-level=NUM` | `--zl` | Compression level |
| `--skip-compress=LIST` | | Skip compressing files with a suffix in LIST |

## Filtering

| Option | Short | Description |
|--------|-------|-------------|
| `--filter=RULE` | `-f` | Add a file-filtering rule |
| `-F` | | `--filter='dir-merge /.rsync-filter'`. Given twice, it also adds `--filter='- .rsync-filter'` |
| `--exclude=PATTERN` | | Exclude files matching PATTERN |
| `--exclude-from=FILE` | | Read exclude patterns from FILE |
| `--include=PATTERN` | | Don't exclude files matching PATTERN |
| `--include-from=FILE` | | Read include patterns from FILE |
| `--cvs-exclude` | `-C` | Auto-ignore files the way CVS does |
| `--files-from=FILE` | | Read the list of source file names from FILE (implies `-d`; `-a` no longer implies `-r`) |
| `--from0` | `-0` | `*-from` and filter files are NUL-delimited |

## Remote Shell and Connection

| Option | Short | Description |
|--------|-------|-------------|
| `--rsh=COMMAND` | `-e` | Remote shell to use (e.g. `-e "ssh -p 2222"`) |
| `--rsync-path=PROGRAM` | | rsync program to run on the remote machine |
| `--remote-option=OPT` | `-M` | Send an option to the remote side only |
| `--old-args` | | Disable the modern arg-protection idiom |
| `--secluded-args` | `-s` | Send args safely via the protocol |
| `--timeout=SECONDS` | | I/O timeout |
| `--contimeout=SECONDS` | | Daemon connection timeout |
| `--address=ADDRESS` | | Bind address for the outgoing socket to a daemon |
| `--port=PORT` | | Alternate port for `::` connections |
| `--sockopts=OPTIONS` | | Custom TCP options |
| `--blocking-io` | | Use blocking I/O for the remote shell |
| `--password-file=FILE` | | Read the daemon-access password from FILE |
| `--early-input=FILE` | | Use FILE for the daemon's early exec input |
| `--bwlimit=RATE` | | Limit socket I/O bandwidth |
| `--ipv4` / `--ipv6` | `-4` / `-6` | Prefer IPv4 / IPv6 |
| `--protocol=NUM` | | Force an older protocol version |
| `--iconv=CONVERT_SPEC` | | Charset conversion of filenames |

## Scheduling and Batch

| Option | Description |
|--------|-------------|
| `--stop-after=MINS` | Stop after MINS minutes |
| `--stop-at=y-m-dTh:m` | Stop at the given time |
| `--write-batch=FILE` | Write a batched update to FILE |
| `--only-write-batch=FILE` | Like `--write-batch`, but without updating the destination |
| `--read-batch=FILE` | Read a batched update from FILE |

## Daemon-Mode Options (`rsync --daemon ...`)

| Option | Description |
|--------|-------------|
| `--daemon` | Run as an rsync daemon |
| `--config=FILE` | Alternate rsyncd.conf |
| `--dparam=OVERRIDE`, `-M` | Override a global daemon config parameter |
| `--no-detach` | Don't detach from the parent |
| `--port=PORT` | Listen on an alternate port |
| `--address=ADDRESS` | Bind to an address |
| `--bwlimit=RATE`, `--log-file=FILE`, `--log-file-format=FMT`, `--sockopts=OPTIONS`, `-v`, `-4`, `-6`, `-h` | As above |
