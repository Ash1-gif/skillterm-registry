# GNU tar 1.35 Options Reference

Every option, grouped as in `tar --help`. Long options may be abbreviated when
unambiguous. Optional arguments (`[=X]`) must be attached with `=` (long) or no
space (short).

Built-in defaults on this system (`tar --show-defaults`):
`--format=gnu -f- -b20 --quoting-style=escape --rmt-command=/usr/sbin/rmt --rsh-command=/usr/bin/rsh`

## Operation Modes (exactly one required)

| Option | Short | Description |
|--------|-------|-------------|
| `--create` | `-c` | Create a new archive; directories recurse |
| `--extract`, `--get` | `-x` | Extract (all, or named members) |
| `--list` | `-t` | List contents (all, or named members) |
| `--append` | `-r` | Append files to end of archive |
| `--update` | `-u` | Append files newer than archived copy (old copies remain) |
| `--diff`, `--compare` | `-d` | Compare archive with file system |
| `--catenate`, `--concatenate` | `-A` | Append other tar archives; not for compressed archives |
| `--delete` | | Delete members; not on tapes or compressed archives |
| `--test-label` | | Print volume label, or exit 0/1 if label matches args |
| `--show-defaults` | | Show built-in defaults and exit |
| `--help` | `-?` | Option summary |
| `--usage` | | Short usage message |
| `--version` | | Print version |

## Operation Modifiers

| Option | Short | Description |
|--------|-------|-------------|
| `--listed-incremental=FILE` | `-g` | New GNU incremental format using snapshot FILE |
| `--incremental` | `-G` | Old GNU incremental format |
| `--level=NUMBER` | | Only `0` meaningful: truncate snapshot, force full dump |
| `--check-device` / `--no-check-device` | | Check device numbers in incremental dumps (default: check) |
| `--hole-detection=TYPE` | | `seek` (default, falls back to `raw`) or `raw`; implies `--sparse` |
| `--sparse` | `-S` | Handle sparse files efficiently |
| `--sparse-version=MAJOR[.MINOR]` | | `0.0`, `0.1`, `1.0`; implies `--sparse` |
| `--ignore-failed-read` | | Don't exit nonzero on unreadable files |
| `--seek` / `--no-seek` | `-n` | Archive is / is not seekable (reading only) |
| `--occurrence[=N]` | | Process only Nth occurrence of each named file (with `--delete`, `--diff`, `--extract`, `--list`; requires a file list) |
| `--restrict` | | Disable some potentially harmful options |

## Local File Name Selection

| Option | Short | Description |
|--------|-------|-------------|
| `--directory=DIR` | `-C` | Change to DIR; order-sensitive, affects following args |
| `--files-from=FILE` | `-T` | Read names from FILE (`-` = stdin), one per line |
| `--exclude-from=FILE` | `-X` | Read exclude patterns from FILE |
| `--add-file=FILE` | | Add FILE even if its name starts with `-` |
| `--exclude=PATTERN` | | Exclude glob PATTERN |
| `--exclude-backups` | | Exclude backup and lock files |
| `--exclude-caches` | | Exclude contents of dirs with `CACHEDIR.TAG` (keep tag) |
| `--exclude-caches-all` | | Exclude dirs with `CACHEDIR.TAG` entirely |
| `--exclude-caches-under` | | Exclude everything under such dirs |
| `--exclude-ignore=FILE` | | Read per-directory exclude patterns from FILE (that dir only) |
| `--exclude-ignore-recursive=FILE` | | Same, applies to subdirectories too |
| `--exclude-tag=FILE` | | Exclude contents of dirs containing FILE (keep FILE) |
| `--exclude-tag-all=FILE` | | Exclude dirs containing FILE |
| `--exclude-tag-under=FILE` | | Exclude everything under dirs containing FILE |
| `--exclude-vcs` | | Exclude VCS directories |
| `--exclude-vcs-ignores` | | Use `.gitignore`, `.cvsignore`, `.bzrignore`, `.hgignore` |
| `--null` / `--no-null` | | `-T` lists are NUL-separated (implies verbatim) / undo |
| `--verbatim-files-from` | | `-T` names read literally (leading `-` not an option); positional |
| `--no-verbatim-files-from` | | `-T` names treated like command-line args (default) |
| `--recursion` / `--no-recursion` | | Recurse into directories (default) / don't |
| `--unquote` / `--no-unquote` | | Unquote input names (default) / don't |

## File Name Matching (affects exclude and include patterns)

| Option | Description |
|--------|-------------|
| `--anchored` / `--no-anchored` | Match from name start / after any `/` (default for exclusion) |
| `--ignore-case` / `--no-ignore-case` | Case-insensitive / sensitive (default) |
| `--wildcards` / `--no-wildcards` | Glob matching (default for exclusion) / literal strings |
| `--wildcards-match-slash` / `--no-wildcards-match-slash` | `*` matches `/` (default for exclusion) / doesn't |

## Overwrite Control

| Option | Short | Description |
|--------|-------|-------------|
| `--keep-old-files` | `-k` | Don't replace existing files; report as errors |
| `--skip-old-files` | | Don't replace existing files; silently skip |
| `--keep-newer-files` | | Don't replace files newer than archive copy |
| `--keep-directory-symlink` | | Preserve existing symlinks to directories |
| `--overwrite` | | Overwrite existing files |
| `--overwrite-dir` | | Overwrite metadata of existing dirs (default) |
| `--no-overwrite-dir` | | Preserve metadata of existing dirs |
| `--one-top-level[=DIR]` | | Extract into DIR, or a dir named after the archive (minus compression suffix) |
| `--recursive-unlink` | | Empty directory hierarchies before extracting a directory |
| `--unlink-first` | `-U` | Remove each file before extracting over it |
| `--remove-files` | | Delete source files after adding them (create) |
| `--verify` | `-W` | Verify archive after writing |

## Output Stream

| Option | Short | Description |
|--------|-------|-------------|
| `--to-stdout` | `-O` | Extract file contents to stdout |
| `--to-command=COMMAND` | | Pipe each extracted file to COMMAND (gets `TAR_*` env vars) |
| `--ignore-command-error` | | Ignore child exit codes |
| `--no-ignore-command-error` | | Treat nonzero child exit as error (default) |

`--to-command` environment: `TAR_FILETYPE` (f d l h b c; only regular files
supported), `TAR_MODE`, `TAR_FILENAME`, `TAR_REALNAME`, `TAR_UNAME`, `TAR_GNAME`,
`TAR_ATIME`, `TAR_MTIME`, `TAR_CTIME`, `TAR_SIZE`, `TAR_UID`, `TAR_GID`,
`TAR_VERSION`, `TAR_ARCHIVE`, `TAR_BLOCKING_FACTOR`, `TAR_VOLUME`, `TAR_FORMAT`,
`TAR_SUBCOMMAND`.

## File Attributes

| Option | Short | Description |
|--------|-------|-------------|
| `--atime-preserve[=METHOD]` | | Preserve access times: `replace` (default) or `system` |
| `--delay-directory-restore` / `--no-delay-directory-restore` | | Set dir mtimes/perms at end (for unusual member order) / cancel |
| `--mtime=DATE-OR-FILE` | | Set mtime of added files (date string or reference file) |
| `--clamp-mtime` | | With `--mtime`, only lower times that are newer than DATE |
| `--touch` | `-m` | Don't extract modification time |
| `--owner=NAME[:UID]` | | Force owner of added files |
| `--group=NAME[:GID]` | | Force group of added files |
| `--owner-map=FILE` | | Map owners; lines `OLDUSR NEWUSR[:NEWUID]`, `+UID` for numeric |
| `--group-map=FILE` | | Map groups; lines `OLDGRP NEWGRP[:NEWGID]` |
| `--mode=CHANGES` | | Force symbolic mode on added files |
| `--numeric-owner` | | Use numeric IDs |
| `--same-owner` / `--no-same-owner` | | Restore archived ownership (root default) / extract as self (user default) |
| `--preserve-permissions`, `--same-permissions` | `-p` | Restore archived permissions (root default) |
| `--no-same-permissions` | | Apply umask (user default) |
| `--preserve-order`, `--same-order` | `-s` | Member arguments are in archive order |
| `--sort=ORDER` | | `none` (default), `name` (reproducible), `inode` (faster) |

## Extended Attributes

| Option | Description |
|--------|-------------|
| `--acls` / `--no-acls` | POSIX ACLs |
| `--selinux` / `--no-selinux` | SELinux contexts |
| `--xattrs` / `--no-xattrs` | Extended attributes |
| `--xattrs-include=MASK` | Glob of xattr keys to include |
| `--xattrs-exclude=MASK` | Glob of xattr keys to exclude, e.g. `'user.*'` |

## Device Selection and Switching

| Option | Short | Description |
|--------|-------|-------------|
| `--file=ARCHIVE` | `-f` | Archive file/device; `-` = stdin/stdout; `[user@]host:path` = remote |
| `--force-local` | | Treat name with colon as local |
| `--rsh-command=COMMAND` | | Remote shell (e.g. `/usr/bin/ssh`) |
| `--rmt-command=COMMAND` | | Remote rmt path |
| `--multi-volume` | `-M` | Multi-volume archive |
| `--tape-length=N` | `-L` | Change volume after N×1024 bytes (size suffix allowed); implies `-M` |
| `--info-script=NAME`, `--new-volume-script=NAME` | `-F` | Run script at end of each volume; implies `-M` |
| `--volno-file=FILE` | | Track volume number in FILE |

## Device Blocking

| Option | Short | Description |
|--------|-------|-------------|
| `--blocking-factor=BLOCKS` | `-b` | Record size = BLOCKS×512 (default 20) |
| `--record-size=NUMBER` | | Record size in bytes, multiple of 512; suffixes allowed (`10K`) |
| `--read-full-records` | `-B` | Reblock while reading (pipes) |
| `--ignore-zeros` | `-i` | Read past zero blocks (needed after `-A`, damaged archives) |

## Archive Format

| Option | Short | Description |
|--------|-------|-------------|
| `--format=FORMAT` | `-H` | `gnu` (default), `oldgnu`, `pax`/`posix`, `ustar`, `v7` |
| `--posix` | | Same as `--format=posix` |
| `--old-archive`, `--portability` | | Same as `--format=v7` |
| `--pax-option=keyword[[:]=value],...` | | Control pax keywords (like `pax -o`) |
| `--label=TEXT` | `-V` | Volume name on create; glob on list/extract |

## Compression

| Option | Short | Program |
|--------|-------|---------|
| `--gzip`, `--gunzip`, `--ungzip` | `-z` | gzip |
| `--bzip2` | `-j` | bzip2 |
| `--xz` | `-J` | xz |
| `--zstd` | | zstd |
| `--lzip` | | lzip |
| `--lzma` | | lzma |
| `--lzop` | | lzop |
| `--compress`, `--uncompress` | `-Z` | compress |
| `--use-compress-program=PROG` | `-I` | PROG (may include args; must accept `-d`) |
| `--auto-compress` | `-a` | Choose by archive suffix |
| `--no-auto-compress` | | Don't choose by suffix |

## Local File Selection

| Option | Short | Description |
|--------|-------|-------------|
| `--dereference` | `-h` | Archive symlink targets |
| `--hard-dereference` | | Archive hard link targets |
| `--newer=DATE-OR-FILE`, `--after-date=` | `-N` | Only files newer than DATE (or file's mtime if starts with `/` or `.`) |
| `--newer-mtime=DATE` | | Compare data-change time only |
| `--one-file-system` | | Don't cross file system boundaries |
| `--absolute-names` | `-P` | Keep leading `/` |
| `--starting-file=MEMBER` | `-K` | Start at MEMBER when reading |
| `--backup[=CONTROL]` | | Back up files before removal: `none`/`off`, `t`/`numbered`, `nil`/`existing`, `never`/`simple` |
| `--suffix=STRING` | | Backup suffix (default `~`) |

## File Name Transformations

| Option | Description |
|--------|-------------|
| `--strip-components=NUMBER` | Drop NUMBER leading path components on extract |
| `--transform=EXPR`, `--xform=EXPR` | sed replace expression applied to names |

## Informative Output

| Option | Short | Description |
|--------|-------|-------------|
| `--verbose` | `-v` | List files; repeat up to 3× for more detail |
| `--checkpoint[=N]` | | Progress message every N records (default 10) |
| `--checkpoint-action=ACTION` | | Run ACTION at each checkpoint |
| `--totals[=SIGNAL]` | | Print total bytes at end, or on SIGHUP/SIGQUIT/SIGINT/SIGUSR1/SIGUSR2 |
| `--full-time` | | Full-resolution timestamps |
| `--utc` | | Print times in UTC |
| `--index-file=FILE` | | Send verbose output to FILE |
| `--check-links` | `-l` | Warn if not all links dumped |
| `--block-number` | `-R` | Show block number with each message |
| `--show-omitted-dirs` | | List dirs not matching criteria |
| `--show-transformed-names`, `--show-stored-names` | | Show names after `--transform`/strip |
| `--quoting-style=STYLE` | | `literal`, `shell`, `shell-always`, `shell-escape`, `shell-escape-always`, `c`, `c-maybe`, `escape` (default), `locale`, `clocale` |
| `--quote-chars=STRING` / `--no-quote-chars=STRING` | | Add/remove quoted characters |
| `--warning=KEYWORD` | | Enable KEYWORD, or `no-KEYWORD` to disable; accumulates |
| `--interactive`, `--confirmation` | `-w` | Confirm each action |

## Compatibility

| Option | Description |
|--------|-------------|
| `-o` | On create: `--old-archive`. On extract: `--no-same-owner` |

## Size Suffixes (for `-L`, `--record-size`)

| Suffix | Unit | Bytes |
|--------|------|-------|
| `b` | blocks | ×512 |
| `B`, `K`, `k` | kilobytes | ×1024 |
| `c` | bytes | ×1 |
| `w` | words | ×2 |
| `M` | megabytes | ×1024² |
| `G` | gigabytes | ×1024³ |
| `T` | terabytes | ×1024⁴ |
| `P` | petabytes | ×1024⁵ |
