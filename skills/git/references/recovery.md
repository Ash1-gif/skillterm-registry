# Git Recovery and Troubleshooting

## Quick Diagnostics

```bash
git --version
git status
git rev-parse --show-toplevel           # which repo am I in
git rev-parse --abbrev-ref HEAD         # which branch ("HEAD" = detached)
git --no-pager log --oneline --graph --decorate -n 15
git --no-pager reflog -n 20             # recent HEAD movements
git config --list --show-origin         # effective config and its sources
git remote -v
```

Always take a safety ref before experimenting:

```bash
git branch backup/before-fix
git stash push -u -m "safety"           # if there are uncommitted changes
```

## The Reflog: Undo Almost Anything Committed

Every move of HEAD and branch tips is recorded locally (for a limited time).
Anything that was **committed** can usually be recovered; uncommitted edits
discarded by `reset --hard`, `restore`, or `clean` generally cannot.

```bash
git --no-pager reflog                   # HEAD@{0}, HEAD@{1}, ...
git --no-pager reflog show feature      # reflog for a branch
git show HEAD@{3}                       # inspect an entry
git branch recovered HEAD@{3}           # keep it on a new branch
git reset --hard HEAD@{3}               # or move current branch back (destructive to current state)
```

## Scenarios

### Undo the last commit but keep the changes
```bash
git reset --soft HEAD~1                 # changes stay staged
git reset HEAD~1                        # changes stay in worktree, unstaged
```

### Undo a commit that was already pushed
```bash
git revert <commit> --no-edit
git push
```

### Fix the last commit message or add a forgotten file (not yet pushed)
```bash
git add forgotten.txt
git commit --amend --no-edit
git commit --amend -m "Corrected message"
```

### Committed to the wrong branch
```bash
git branch correct-branch               # keep the commit(s) on a new branch
git reset --hard HEAD~1                 # remove from current branch (only if not pushed)
git switch correct-branch
```
Or move one commit onto an existing branch:
```bash
git switch target && git cherry-pick <commit>
git switch - && git reset --hard HEAD~1
```

### Recover a deleted branch
```bash
git --no-pager reflog | grep -i "feature"   # find last hash
git branch feature <hash>
```

### Abort a merge / rebase / cherry-pick in progress
```bash
git merge --abort
git rebase --abort
git cherry-pick --abort
git revert --abort
```
Rebase gone wrong after it finished: find the pre-rebase hash in `git reflog`
(entry before "rebase (start)") and `git reset --hard <hash>`.

### Restore a deleted or broken file
```bash
git restore path/to/file                       # from index
git restore --source=HEAD path/to/file         # from last commit
git restore --source=<commit> path/to/file     # from any commit
git --no-pager log --oneline -- path/to/file   # find the commit that deleted it
git restore --source=<commit>~1 path/to/file   # version just before deletion
```

### Detached HEAD with new commits
```bash
git switch -c keep-my-work               # attach the commits to a branch
```
If you already switched away, find the commits in `git reflog`.

### Make local branch match the remote exactly
```bash
git fetch origin
git stash push -u -m "local leftovers"   # optional safety
git reset --hard origin/main
```

### Remove a file that should have been ignored
```bash
echo "secrets.env" >> .gitignore
git rm --cached secrets.env
git commit -m "Stop tracking secrets.env"
```
If it contained a secret that was pushed: **rotate the secret**. Removing it
from history requires rewriting all commits (e.g. `git filter-branch`) and
force-pushing; coordinate with collaborators.

### Accidentally staged everything
```bash
git restore --staged .
```

### Discarded a stash by mistake
`git stash drop` prints the dropped hash; recover with
`git stash apply <hash>` or `git branch recovered <hash>`. If you lost it,
`git fsck` can list unreachable/dangling commits to inspect with `git show`.

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `fatal: not a git repository` | Not inside a repo | `cd` into it or `git -C <path>`; `git init` if new |
| `Author identity unknown` / `Please tell me who you are` | No user.name/email | `git config user.name "N"`; `git config user.email "e"` |
| `! [rejected] main -> main (fetch first)` / `non-fast-forward` | Remote has commits you lack | `git pull --rebase` (or `--ff-only`), then `git push` |
| `stale info` on `--force-with-lease` | Remote moved since your last fetch | `git fetch`, review new commits, re-integrate, retry |
| `error: Your local changes ... would be overwritten` | Dirty worktree blocks switch/merge/pull | Commit or `git stash push -u` |
| `CONFLICT (content): Merge conflict in X` | Overlapping edits | Edit markers, `git add X`, then `git commit` / `git rebase --continue` |
| `fatal: refusing to merge unrelated histories` | No common ancestor | Verify intent; `git merge --allow-unrelated-histories <branch>` |
| `Unable to create '.../index.lock': File exists` | Concurrent or crashed git process | Ensure no git running, then `rm .git/index.lock` |
| `fatal: ambiguous argument 'X': both revision and filename` | Name matches a file and a ref | Use `--`: `git log X --` or `git log -- X` |
| `pathspec 'X' did not match any file(s)` | Wrong path or untracked file | Check `git status`, quoting, cwd (pathspecs are relative to cwd) |
| `fatal: Authentication failed` / hangs on prompt | Missing credentials | Set up credential helper / SSH key; `GIT_TERMINAL_PROMPT=0` to fail fast |
| `Permission denied (publickey)` | SSH key not offered/authorized | `GIT_SSH_COMMAND='ssh -v' git fetch` to debug; check key with the host |
| `SSL certificate problem` | Corporate proxy / custom CA | Configure the CA (`http.sslCAInfo`); do **not** set `GIT_SSL_NO_VERIFY` |
| `You are in 'detached HEAD' state` | Checked out a commit/tag | `git switch -c <new>` or `git switch <branch>` |
| `fatal: The current branch X has no upstream branch` | First push | `git push -u origin X` |
| `shallow update not allowed` / missing history | Shallow clone | `git fetch --unshallow` |

## Debugging Network and Performance

```bash
GIT_TRACE=1 git <command>                          # what git executes
GIT_TRACE_CURL=1 GIT_TRACE_CURL_NO_DATA=1 git fetch  # HTTP headers (auth redacted)
GIT_TRACE_PACKET=1 git ls-remote origin            # protocol packets
GIT_SSH_COMMAND='ssh -v' git fetch                 # ssh debugging
GIT_TRACE_PERFORMANCE=1 git status                 # timing
```

## Repository Health

```bash
git fsck                    # verify object connectivity/validity
git count-objects -v        # loose object / pack stats
git gc                      # clean up and optimize
git maintenance run         # run maintenance tasks
git bugreport               # collect info for a bug report
git diagnose                # zip of diagnostic info
```
