# Git Global Options and Environment Variables

Global options must appear **between `git` and the subcommand**.

## Global Options

| Option | Description |
|--------|-------------|
| `-v`, `--version` | Print the Git version (converted to `git version`). |
| `-h`, `--help` | Synopsis and common commands; with `-a`/`--all` lists all. With a command name, opens its man page. |
| `-C <path>` | Run as if started in `<path>`. Multiple non-absolute `-C` are relative to the previous one. `-C ""` leaves cwd unchanged. Affects how `--git-dir`/`--work-tree` paths are resolved. |
| `-c <name>=<value>` | Override a config value. `-c foo.bar` (no `=`) sets true; `-c foo.bar=` sets empty string (false as bool). |
| `--config-env=<name>=<envvar>` | Set config `<name>` from environment variable `<envvar>`. Error if the variable does not exist. Keeps sensitive values (e.g. `http.extraHeader`) out of the process command line. Does not hide secrets in config *keys* (e.g. `url.<base>.insteadOf`). |
| `--exec-path[=<path>]` | Core programs location; prints it if no path. Also `GIT_EXEC_PATH`. |
| `--html-path` | Print HTML docs path and exit. |
| `--man-path` | Print manpath and exit. |
| `--info-path` | Print Info files path and exit. |
| `-p`, `--paginate` | Pipe output into `less` (or `$PAGER`) when stdout is a terminal. |
| `-P`, `--no-pager` | Do not use a pager. |
| `--git-dir=<path>` | Path to the repository (`.git`). Turns off repository discovery and assumes cwd is the worktree top; set `--work-tree` if not. |
| `--work-tree=<path>` | Path to the working tree. |
| `--namespace=<path>` | Git namespace (`GIT_NAMESPACE`). |
| `--bare` | Treat repository as bare; sets `GIT_DIR` to cwd if unset. |
| `--no-replace-objects` | Ignore replacement refs. |
| `--literal-pathspecs` | Treat pathspecs literally. |
| `--glob-pathspecs` | Add glob magic to all pathspecs. |
| `--noglob-pathspecs` | Add literal magic to all pathspecs (enable per-path with `:(glob)`). |
| `--icase-pathspecs` | Case-insensitive pathspecs. |
| `--no-optional-locks` | Skip optional operations that require locks. |
| `--list-cmds=group[,group...]` | Internal/experimental: list commands by group (`builtins`, `main`, `others`, `alias`, ...). |
| `--attr-source=<tree-ish>` | Read gitattributes from a tree-ish instead of the worktree. |

Equivalence example:

```bash
git --git-dir=a.git --work-tree=b -C c status
git --git-dir=c/a.git --work-tree=c/b status
```

Boolean environment variables accept `true`/`yes`/`on`/positive numbers as true.

## Repository Location

| Variable | Description |
|----------|-------------|
| `GIT_DIR` | Repository path instead of `.git` (same as `--git-dir`). |
| `GIT_WORK_TREE` | Working tree root (same as `--work-tree`). |
| `GIT_INDEX_FILE` | Alternate index file (default `$GIT_DIR/index`). |
| `GIT_INDEX_VERSION` | Index version when writing a new index file. |
| `GIT_OBJECT_DIRECTORY` | Object storage directory (default `$GIT_DIR/objects`). |
| `GIT_ALTERNATE_OBJECT_DIRECTORIES` | `:`-separated (`;` on Windows) read-only object dirs. |
| `GIT_NAMESPACE` | Git namespace. |
| `GIT_CEILING_DIRECTORIES` | Colon-separated absolute paths Git will not walk up into when discovering a repo. |
| `GIT_DISCOVERY_ACROSS_FILESYSTEM` | Boolean: allow discovery to cross filesystem boundaries. |
| `GIT_COMMON_DIR` | Location of non-worktree-specific files (used by worktrees). |
| `GIT_DEFAULT_HASH` | Hash algorithm for new repos (default `sha1`); ignored when cloning. |

## Commit Identity

| Variable | Description |
|----------|-------------|
| `GIT_AUTHOR_NAME` | Author name; overrides `user.name` / `author.name`. |
| `GIT_AUTHOR_EMAIL` | Author email; overrides `user.email` / `author.email`. |
| `GIT_AUTHOR_DATE` | Author date. |
| `GIT_COMMITTER_NAME` | Committer name; overrides `user.name` / `committer.name`. |
| `GIT_COMMITTER_EMAIL` | Committer email; overrides `user.email` / `committer.email`. |
| `GIT_COMMITTER_DATE` | Committer date. |
| `EMAIL` | Fallback email if nothing else is set. |

```bash
GIT_AUTHOR_NAME="CI Bot" GIT_AUTHOR_EMAIL="ci@example.com" \
GIT_COMMITTER_NAME="CI Bot" GIT_COMMITTER_EMAIL="ci@example.com" \
git commit -m "Automated update"
```

## Diffs

| Variable | Description |
|----------|-------------|
| `GIT_DIFF_OPTS` | Only `--unified=N` / `-uN`; overrides `-U` on the command line. |
| `GIT_EXTERNAL_DIFF` | Program called instead of the builtin diff, with args `path old-file old-hex old-mode new-file new-hex new-mode` (or just `path` for unmerged). |
| `GIT_DIFF_PATH_COUNTER` | Set for external diff: 1-based path counter. |
| `GIT_DIFF_PATH_TOTAL` | Set for external diff: total paths. |

## Interaction (important for non-interactive use)

| Variable | Description |
|----------|-------------|
| `GIT_PAGER` | Overrides `$PAGER`; empty or `cat` disables the pager. Also `core.pager`. |
| `GIT_EDITOR` | Overrides `$EDITOR`/`$VISUAL`. `GIT_EDITOR=true` accepts defaults without editing. |
| `GIT_SEQUENCE_EDITOR` | Editor for the interactive rebase todo list. |
| `GIT_TERMINAL_PROMPT` | Boolean; `0`/false = never prompt on the terminal (e.g. HTTP auth). |
| `GIT_ASKPASS` | Program that receives a prompt and prints the password on stdout. Also `core.askPass`. |
| `GIT_PROGRESS_DELAY` | Seconds before showing progress indicators (default 2). |
| `GIT_FLUSH` | `1` = flush after each record; `0` = fully buffered. |
| `GIT_MERGE_VERBOSITY` | Output amount from the recursive merge strategy. |

## Network and Transport

| Variable | Description |
|----------|-------------|
| `GIT_SSH_COMMAND` | Shell-interpreted ssh command for fetch/push (takes precedence over `GIT_SSH`). |
| `GIT_SSH` | Path to an ssh program (no arguments; wrap in a script if needed). |
| `GIT_SSH_VARIANT` | Override detection: OpenSSH, plink, tortoiseplink. |
| `GIT_SSL_NO_VERIFY` | Disable TLS certificate verification. **Insecure**; avoid. |
| `GIT_ALLOW_PROTOCOL` | Colon-separated allowlist of protocols. |
| `GIT_PROTOCOL_FROM_USER` | Boolean; false blocks user-state protocols (safer for untrusted submodule URLs). |
| `GIT_PROTOCOL` | Internal wire-protocol handshake. |

```bash
GIT_SSH_COMMAND='ssh -i ~/.ssh/deploy_key -o IdentitiesOnly=yes' git fetch origin
```

## Configuration Isolation

| Variable | Description |
|----------|-------------|
| `GIT_CONFIG_GLOBAL` | Use this file instead of `~/.gitconfig` / `$XDG_CONFIG_HOME/git/config`. `/dev/null` to skip. |
| `GIT_CONFIG_SYSTEM` | Use this file instead of the system config. `/dev/null` to skip. |
| `GIT_CONFIG_NOSYSTEM` | Boolean: skip the system-wide config. |

Predictable script environment:

```bash
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git -c user.name=x -c user.email=x@x status
```

## Pathspecs and Locks

| Variable | Description |
|----------|-------------|
| `GIT_LITERAL_PATHSPECS` | Treat pathspecs literally (`git log -- '*.c'` matches a file literally named `*.c`). |
| `GIT_GLOB_PATHSPECS` | Treat pathspecs as globs. |
| `GIT_NOGLOB_PATHSPECS` | Treat pathspecs as literal. |
| `GIT_ICASE_PATHSPECS` | Case-insensitive pathspecs. |
| `GIT_OPTIONAL_LOCKS` | `0` = skip optional locking work (e.g. status index refresh). Default 1. |
| `GIT_ATTR_SOURCE` | Tree-ish to read gitattributes from. |

## Refs and Integrity

| Variable | Description |
|----------|-------------|
| `GIT_REFLOG_ACTION` | Reason recorded in reflog entries (for scripted porcelains). |
| `GIT_REF_PARANOIA` | Default 1 (abort on broken refs). Set 0 only to salvage a corrupt repo. |
| `GIT_COMMIT_GRAPH_PARANOIA` | Default true; false skips existence checks for speed at the cost of consistency. |

## Tracing / Debugging

Value `1`, `2` or `true` → stderr; integer 3-9 → that file descriptor; absolute
path → append to file; unset/empty/`0`/`false` → off.

| Variable | Traces |
|----------|--------|
| `GIT_TRACE` | General: alias expansion, builtin and external command execution |
| `GIT_TRACE_SETUP` | `.git`, worktree and cwd after setup |
| `GIT_TRACE_PERFORMANCE` | Execution time per command |
| `GIT_TRACE_PACKET` | Protocol packets |
| `GIT_TRACE_PACKFILE` | Raw packfile data (send to a file) |
| `GIT_TRACE_PACK_ACCESS` | Pack file accesses |
| `GIT_TRACE_CURL` | Full curl trace of HTTP transport |
| `GIT_TRACE_CURL_NO_DATA` | With curl trace: headers/info only |
| `GIT_TRACE_REFS` | Ref database operations |
| `GIT_TRACE_SHALLOW` | Shallow fetch/clone |
| `GIT_TRACE_FSMONITOR` | Filesystem monitor |
| `GIT_TRACE2` | Trace2 text format (path may be a directory, or `af_unix:` socket) |
| `GIT_TRACE2_EVENT` | Trace2 JSON format |
| `GIT_TRACE2_PERF` | Trace2 column format with nesting |
| `GIT_TRACE_REDACT` | Default redacts cookies, `Authorization`, `Proxy-Authorization`, packfile URIs. Do not disable when sharing logs. |

```bash
GIT_TRACE=1 GIT_TRACE_CURL=1 GIT_TRACE_CURL_NO_DATA=1 git fetch origin 2> trace.log
```

## Windows Only

`GIT_REDIRECT_STDIN`, `GIT_REDIRECT_STDOUT`, `GIT_REDIRECT_STDERR`: redirect
standard handles to paths (e.g. named pipes); `off` closes the handle;
`GIT_REDIRECT_STDERR=2>&1` merges into stdout.

## Deprecated

`GIT_PRINT_SHA1_ELLIPSIS`: prints an ellipsis after abbreviated hashes; slated for removal.
