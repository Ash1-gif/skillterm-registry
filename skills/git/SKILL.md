---
name: git
description: |
  Git distributed version control CLI (git 2.43). Use for any repository task:
  init/clone, status, staging (add/restore/rm/mv), commits and amends, diffs,
  log/show/blame/grep history search, branches (switch/branch), merge, rebase,
  cherry-pick, revert, reset, stash, tags, remotes (fetch/pull/push), worktrees,
  submodules, bisect, reflog recovery, config, and scripting with plumbing
  commands (rev-parse, for-each-ref, ls-files). Also covers running git
  non-interactively from an agent: no pager, no editor, no credential prompts.
  Triggers on: git, commit, branch, merge conflict, rebase, push, pull, PR branch,
  undo commit, revert, reset --hard, stash, cherry-pick, tag release, .gitignore,
  detached HEAD, force push, lost commit, git log, git diff, git blame, bisect,
  worktree, submodule.
metadata:
  version: "1.0.0"
  tool-version: "2.43.0"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[global-options] <command> [<args>] [-- <pathspec>...]"
  tags:
    - vcs
    - version-control
    - developer-tools
---

# Git

Git is a fast, scalable, distributed revision control system. Every clone holds
the full history; commits are made locally and exchanged with remotes via
fetch/pull/push.

## Mental Model

- **Working tree**: the files on disk. **Index** (staging area): what the next
  commit will contain. **HEAD**: the current commit / checked-out branch.
- **Objects**: blobs (file data), trees (directories), commits (tree + parents),
  tags. All named by hash. **Refs** are named pointers: `refs/heads/<branch>`,
  `refs/tags/<tag>`, `refs/remotes/<remote>/<branch>`.
- **Porcelain** commands (status, log, commit...) are for humans and their
  output may change. **Plumbing** commands (rev-parse, for-each-ref, ls-files,
  cat-file...) have stable interfaces: use them in scripts.
- `reset` vs `restore` vs `revert` (from `man git`):
  - `git revert` makes a **new commit** that undoes other commits (safe on shared branches).
  - `git restore` restores **files** from the index or another commit; does not move the branch.
  - `git reset` **moves the branch tip**, adding/removing commits; changes history.

## Running Git as an Agent (read first)

Global options go **before** the subcommand: `git -C repo --no-pager log`, never
`git log --no-pager`.

```bash
# Never get stuck in a pager
git --no-pager log -n 20          # or: git -P log -n 20
export GIT_PAGER=cat              # disables the pager for the session

# Never get stuck in an editor
git commit -m "message"           # supply messages inline
git merge --no-edit feature
export GIT_EDITOR=true            # accept default messages without opening an editor
# Avoid interactive commands: rebase -i, add -p, add -i, commit without -m, mergetool

# Never hang on a credential prompt (fails instead)
export GIT_TERMINAL_PROMPT=0

# Operate on another directory without cd
git -C /path/to/repo status

# One-off config override for a single command
git -c user.name="Bot" -c user.email="bot@example.com" commit -m "msg"

# Pass a sensitive config value from an env var instead of argv (argv is visible in /proc)
git --config-env=http.extraHeader=AUTH_HEADER fetch origin

# Background/read-only checks without taking index locks
git --no-optional-locks status --porcelain
```

Use `--` to separate revisions from paths when a name could be ambiguous:
`git log main -- src/`, `git restore -- file-named-like-a-branch`.

Quote glob pathspecs so **git** expands them (matching in subdirectories too):
`git add '*.py'`. Use `--literal-pathspecs` (or `GIT_LITERAL_PATHSPECS=1`) when
feeding exact filenames that may contain `*` or `?`.

## Common Operations

### Start a Repository

```bash
git init                              # in current directory
git init -b main my-project           # new dir, initial branch "main"
git clone https://github.com/org/repo.git
git clone https://github.com/org/repo.git my-dir
git clone --depth 1 --branch v1.2.0 https://github.com/org/repo.git   # shallow, single ref
git clone --recurse-submodules <url>
```

### Inspect State

```bash
git status                            # human readable
git status --short --branch           # compact
git status --porcelain                # stable, script-friendly
git diff                              # unstaged changes (worktree vs index)
git diff --staged                     # staged changes (index vs HEAD); alias --cached
git diff HEAD                         # all uncommitted changes
git diff main...feature               # changes on feature since it diverged from main
git diff --stat main                  # summary
git diff --name-only HEAD~3           # just filenames
```

### Stage and Commit

```bash
git add path/to/file
git add -A                            # all changes incl. new and deleted files
git add -u                            # only already-tracked files
git restore --staged path/to/file     # unstage, keep edits
git restore path/to/file              # DISCARD unstaged edits (irreversible)
git rm path/to/file                   # delete and stage deletion
git rm --cached path/to/file          # stop tracking, keep file on disk
git mv old/name new/name

git commit -m "Short summary" -m "Longer body paragraph"
git commit -am "msg"                  # stage tracked modifications + commit (not new files)
git commit -F message.txt             # message from file (good for multi-line)
git commit --amend --no-edit          # add staged changes to last commit, keep message
git commit --amend -m "Better msg"    # rewrite last commit message
```

Only amend commits that have **not** been pushed (or that you will force-push
with `--force-with-lease` on your own branch).

### View History

```bash
git --no-pager log --oneline -n 20
git --no-pager log --oneline --graph --decorate --all -n 40
git --no-pager log --author="Name" --since="2 weeks ago"
git --no-pager log --grep="fix" --oneline          # search messages
git --no-pager log -S "functionName" --oneline     # commits adding/removing a string
git --no-pager log --follow -p -- path/to/file     # history of a file across renames
git --no-pager log --format='%h %an %ad %s' --date=short
git --no-pager log main..feature --oneline         # commits on feature not on main
git show <commit>                                  # commit + diff
git show --stat <commit>
git show <commit>:path/to/file                     # file content at a commit
git blame -L 10,30 path/to/file
git grep -n "pattern"                              # search tracked files
git grep -n "pattern" <commit>                     # search a past revision
```

Revision syntax: `HEAD~2` (2 commits back), `HEAD^2` (second parent of a merge),
`A..B` (in B not A), `A...B` (symmetric difference / merge-base diff),
`@{u}` (upstream of current branch). See `git help revisions`.

### Branches

```bash
git branch                            # local branches
git branch -a                         # include remote-tracking
git branch -vv                        # with upstream + ahead/behind
git switch feature                    # change branch
git switch -c new-branch              # create + switch
git switch -c fix origin/fix          # local branch tracking a remote branch
git branch -m old-name new-name       # rename
git branch -d merged-branch           # delete (refuses if unmerged)
git branch -D branch                  # FORCE delete (may lose commits; see reflog)
git branch --merged main              # branches already merged into main
git switch --detach <commit>          # inspect an old commit
```

`git checkout <branch>` / `git checkout -b <new>` are the older equivalents of
`switch`; `git checkout -- <file>` is the older, destructive equivalent of
`git restore <file>`.

### Integrate Changes

```bash
git merge feature                     # merge into current branch
git merge --no-ff feature             # always create a merge commit
git merge --ff-only origin/main       # only fast-forward; fails otherwise
git merge --squash feature && git commit -m "Feature X"
git merge --abort                     # back out of a conflicted merge

git rebase main                       # replay current branch onto main
git rebase --onto main old-base feature
git rebase --continue | --skip | --abort

git cherry-pick <commit>              # apply one commit here
git cherry-pick -x <commit>           # record source commit in message
git cherry-pick --abort

git revert <commit> --no-edit         # new commit undoing <commit>
git revert -m 1 <merge-commit>        # revert a merge, keeping parent 1's side
```

### Resolve Conflicts (non-interactive)

```bash
git status                            # lists "both modified" paths
git diff --name-only --diff-filter=U  # just conflicted files
# edit files to remove <<<<<<< ======= >>>>>>> markers, or pick a side:
git checkout --ours  path/to/file     # keep current branch version
git checkout --theirs path/to/file    # keep incoming version
git add path/to/file                  # mark resolved
git commit --no-edit                  # finish merge   (or: git rebase --continue)
```

During a **rebase**, "ours" is the branch being rebased onto and "theirs" is
your commit being replayed: the reverse of merge.

### Undo Things

```bash
git restore --staged file             # unstage
git restore file                      # discard worktree edits to file
git restore --source=HEAD~2 file      # file as of 2 commits ago
git reset --soft HEAD~1               # undo last commit, keep changes staged
git reset HEAD~1                      # undo last commit, keep changes unstaged (--mixed)
git reset --hard HEAD~1               # undo last commit AND discard changes (destructive)
git reset --hard origin/main          # make branch exactly match remote (destructive)
git revert <commit>                   # undo a pushed commit safely
```

Recover "lost" commits after reset/rebase/branch -D:

```bash
git --no-pager reflog -n 30           # find the hash before the mistake
git branch rescue <hash>              # or: git reset --hard <hash>
```

More scenarios: [references/recovery.md](references/recovery.md).

### Stash

```bash
git stash push -m "wip: parser"       # save tracked changes
git stash push -u -m "wip"            # include untracked files
git stash list
git stash show -p stash@{0}
git stash pop                         # apply + drop (keeps stash if conflict)
git stash apply stash@{1}             # apply, keep in list
git stash drop stash@{1}
```

### Remotes: Fetch, Pull, Push

```bash
git remote -v
git remote add origin git@github.com:org/repo.git
git remote set-url origin https://github.com/org/repo.git
git fetch origin
git fetch --all --prune               # update all remotes, drop deleted branches
git pull --ff-only                    # safest pull: refuse to create merges
git pull --rebase                     # rebase local commits on top of upstream
git push -u origin feature            # first push, set upstream
git push                              # subsequent pushes
git push --force-with-lease           # safe force push after rebase/amend
git push origin --delete old-branch   # delete remote branch
git push origin v1.2.0                # push one tag
git push --tags                       # push all tags
```

### Tags

```bash
git tag                               # list
git tag -l 'v1.*'
git tag -a v1.2.0 -m "Release 1.2.0"  # annotated (preferred for releases)
git tag v1.2.0 <commit>               # lightweight tag on a commit
git tag -d v1.2.0                     # delete local
git push origin --delete v1.2.0       # delete remote
git describe --tags                   # nearest tag, e.g. v1.2.0-5-gabc1234
```

### Ignore Files

```bash
echo "node_modules/" >> .gitignore
git check-ignore -v path/to/file      # which rule ignores it (exit 0 = ignored)
git rm -r --cached node_modules       # untrack something already committed
git clean -n                          # DRY RUN: list untracked files to delete
git clean -nd                         # include untracked directories
git clean -fd                         # actually delete (irreversible)
git clean -fdx                        # also delete ignored files (build outputs, .env!)
```

### Find a Bug with Bisect

```bash
git bisect start
git bisect bad                        # current commit is broken
git bisect good v1.1.0                # this one worked
git bisect run ./test.sh              # automate: exit 0 good, 1-127 bad, 125 skip
git bisect reset                      # return to original HEAD
```

### Worktrees and Submodules

```bash
git worktree add ../repo-hotfix hotfix        # second checkout of branch "hotfix"
git worktree add -b new-feat ../repo-feat main
git worktree list
git worktree remove ../repo-hotfix

git submodule update --init --recursive       # after clone
git submodule add https://github.com/org/lib.git vendor/lib
git submodule status
```

### Configuration

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config user.email "work@example.com"      # this repo only
git config --get user.email
git config --list --show-origin               # where each setting comes from
git config --global init.defaultBranch main
git config --global pull.ff only
git config --unset core.editor
```

Config files: repo `.git/config`, user `~/.gitconfig` or
`$XDG_CONFIG_HOME/git/config`, system `/etc/gitconfig`. Format:

```ini
[core]
        filemode = false
[user]
        name = "Jane Doe"
        email = "jane@example.com"
```

## Global Options (most used)

| Option | Description |
|--------|-------------|
| `-C <path>` | Run as if started in `<path>`. Multiple `-C` chain relatively. |
| `-c <name>=<value>` | Override a config value for this invocation. `-c foo.bar` alone = true. |
| `--config-env=<name>=<envvar>` | Set config from an environment variable (keeps secrets off argv). |
| `-P`, `--no-pager` | Do not pipe output into a pager. |
| `-p`, `--paginate` | Force pager when stdout is a terminal. |
| `--git-dir=<path>` | Path to the `.git` dir; disables repo discovery. Pair with `--work-tree`. |
| `--work-tree=<path>` | Path to the working tree. |
| `--bare` | Treat repository as bare. |
| `--literal-pathspecs` | No globbing / pathspec magic. |
| `--no-optional-locks` | Skip optional lock-taking work (e.g. index refresh in status). |
| `-v`, `--version` | Print version. |
| `-h`, `--help` | Help; `git <cmd> --help` opens the man page. |

All global options and every environment variable:
[references/environment.md](references/environment.md).

## Key Environment Variables

| Variable | Use |
|----------|-----|
| `GIT_PAGER` | `cat` or empty disables the pager |
| `GIT_EDITOR` / `GIT_SEQUENCE_EDITOR` | Editor for messages / rebase todo list |
| `GIT_TERMINAL_PROMPT=0` | Fail instead of prompting for credentials |
| `GIT_SSH_COMMAND` | Custom ssh command, e.g. `ssh -i ~/.ssh/deploy_key -o IdentitiesOnly=yes` |
| `GIT_AUTHOR_NAME/EMAIL/DATE`, `GIT_COMMITTER_NAME/EMAIL/DATE` | Override identity/date for commits |
| `GIT_DIR`, `GIT_WORK_TREE` | Repository and worktree location |
| `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_NOSYSTEM` | Isolate from user/system config (`/dev/null` to skip) |
| `GIT_TRACE`, `GIT_TRACE_CURL`, `GIT_TRACE_PACKET` | Debug output to stderr (`1`) or a file path |

## Destructive Operations: Make Them Safe

| Dangerous | What it destroys | Safer approach |
|-----------|------------------|----------------|
| `git reset --hard` | Uncommitted changes | `git stash push -u` first; commits recoverable via reflog, uncommitted edits are not |
| `git restore <file>` / `git checkout -- <file>` | Unstaged edits to file | `git diff <file>` first, or stash |
| `git clean -f[dx]` | Untracked (and ignored with `-x`) files | Always run `git clean -n[dx]` first |
| `git push --force` | Others' commits on the remote | `git push --force-with-lease`; never force-push shared branches (main) |
| `git branch -D` | Unmerged commits | `git branch -d`; recover via `git reflog` |
| `git stash drop` / `clear` | Stashed work | `git stash show -p` first |
| `git rebase`, `commit --amend` on pushed commits | Shared history | `git revert` on shared branches |
| `git filter-branch` | Entire history rewrite | Work on a fresh clone; back up first |

Before any history-changing operation, create a safety ref:
`git branch backup/$(date +%s)`.

## Scripting Essentials

```bash
git rev-parse --is-inside-work-tree        # "true" + exit 0 inside a repo
git rev-parse --show-toplevel              # repo root
git rev-parse HEAD                         # full hash
git rev-parse --abbrev-ref HEAD            # current branch name ("HEAD" if detached)
git rev-parse --verify --quiet refs/heads/x  # exit 0 if branch exists
git diff --quiet || echo "unstaged changes"     # exit 1 = differences
git diff --cached --quiet || echo "staged changes"
git merge-base --is-ancestor A B && echo "A is in B"
git for-each-ref --format='%(refname:short)' refs/heads/
git ls-files --others --exclude-standard   # untracked, not ignored
```

See [references/scripting.md](references/scripting.md) for exit codes and
plumbing recipes.

## Best Practices

- Run `git status` before and after any state-changing command.
- Commit small, focused changes with descriptive messages; use `-m` (twice for a body).
- Prefer `git pull --ff-only` or `--rebase`; avoid accidental merge commits.
- Prefer `--force-with-lease` over `--force`; never rewrite `main`/shared branches.
- Use `git revert`, not `reset`, to undo commits others may have pulled.
- Use `git clean -n` and `git diff` as dry runs before discarding anything.
- Check `git config user.email` before committing in a new environment.
- Never commit secrets; if one was committed, rotate it (history rewriting is not enough once pushed).
- Use plumbing commands and `--porcelain` output in scripts, not human output.

## Troubleshooting (quick)

| Symptom | Fix |
|---------|-----|
| Command hangs | Pager/editor/credential prompt: use `-P`, `-m`/`--no-edit`, `GIT_TERMINAL_PROMPT=0` |
| `fatal: not a git repository` | Wrong directory: use `git -C <repo>` or check `git rev-parse --show-toplevel` |
| `Please tell me who you are` | `git config user.name ...` / `user.email ...` (or `-c` / `GIT_AUTHOR_*`) |
| `! [rejected] ... (non-fast-forward)` | `git pull --rebase` then push; force only with `--force-with-lease` on your own branch |
| `You are in 'detached HEAD' state` | `git switch -c new-branch` to keep work, or `git switch main` |
| `Your local changes would be overwritten` | Commit or `git stash push -u`, then retry |
| `index.lock: File exists` | Another git process running; if none, remove `.git/index.lock` |
| `refusing to merge unrelated histories` | Confirm repos are meant to join, then `git merge --allow-unrelated-histories` |

Detailed fixes: [references/recovery.md](references/recovery.md).

## Reference Files

- [references/commands.md](references/commands.md): full catalogue of porcelain, ancillary, plumbing commands and guides
- [references/environment.md](references/environment.md): all global options and environment variables
- [references/recovery.md](references/recovery.md): undo, recovery and troubleshooting scenarios
- [references/scripting.md](references/scripting.md): exit codes, plumbing, script-safe patterns
- [references/workflows.md](references/workflows.md): end-to-end workflows (feature branch, release, sync fork, patches)

## See Also

- `git help <command>`, `git help -a` (all commands), `git help -g` (guides)
- `git help revisions`, `git help everyday`, `git help workflows`, `git help glossary`
- https://git-scm.com/docs
