# Git Workflows

End-to-end sequences for common tasks. All commands are non-interactive.

## Feature Branch to Pull Request

```bash
git switch main
git pull --ff-only
git switch -c feature/login-form
# ... edit files ...
git status
git add -A
git commit -m "Add login form" -m "Validates email and password client-side."
git push -u origin feature/login-form
# open PR in the hosting service
```

### Update the branch with latest main (rebase)
```bash
git fetch origin
git rebase origin/main
# on conflict: fix files, git add <file>, git rebase --continue
git push --force-with-lease
```

### Update the branch with latest main (merge, no history rewrite)
```bash
git fetch origin
git merge --no-edit origin/main
git push
```

### After the PR is merged
```bash
git switch main
git pull --ff-only
git branch -d feature/login-form
git push origin --delete feature/login-form   # if the host did not delete it
git fetch --prune
```

## Squash Local Commits Without `rebase -i`

```bash
git reset --soft $(git merge-base HEAD origin/main)
git commit -m "Feature X (squashed)"
git push --force-with-lease          # only for your own branch
```

## Split Uncommitted Work into Separate Commits

```bash
git add src/parser.py
git commit -m "Refactor parser"
git add tests/
git commit -m "Add parser tests"
```

## Hotfix on a Release

```bash
git switch -c hotfix/1.2.1 v1.2.0
# fix
git commit -am "Fix crash on empty input"
git tag -a v1.2.1 -m "Release 1.2.1"
git push -u origin hotfix/1.2.1
git push origin v1.2.1
git switch main
git cherry-pick -x <fix-commit>      # bring the fix forward
```

## Release Tagging

```bash
git switch main && git pull --ff-only
git --no-pager log --oneline $(git describe --tags --abbrev=0)..HEAD   # changes since last tag
git shortlog -sn $(git describe --tags --abbrev=0)..HEAD               # contributors
git tag -a v2.0.0 -m "Release 2.0.0"
git push origin v2.0.0
git archive --format=tar.gz --prefix=project-2.0.0/ -o project-2.0.0.tar.gz v2.0.0
```

## Sync a Fork with Upstream

```bash
git remote add upstream https://github.com/original/repo.git
git fetch upstream
git switch main
git merge --ff-only upstream/main
git push origin main
```

## Review What Changed

```bash
git --no-pager diff --stat origin/main...HEAD           # files changed on this branch
git --no-pager log --oneline origin/main..HEAD          # commits on this branch
git --no-pager diff origin/main...HEAD -- src/          # restricted to a path
git range-diff origin/main old-feature new-feature      # compare two versions of a branch
```

## Investigate a Line of Code

```bash
git blame -L 40,60 src/app.py
git show <commit-from-blame>
git --no-pager log -S "suspicious_call" --oneline -- src/
git --no-pager log --follow --oneline -- src/app.py
```

## Bisect an Automated Test

```bash
git bisect start
git bisect bad HEAD
git bisect good v1.4.0
git bisect run sh -c 'make && ./run-tests.sh'
git --no-pager bisect log
git bisect reset
```

## Work on Two Branches at Once (worktree)

```bash
git worktree add ../app-review origin/feature-x   # detached at a remote branch
git worktree add -b urgent-fix ../app-fix main
git -C ../app-fix commit -am "Urgent fix"
git worktree remove ../app-review
git worktree prune
```

## Email-Style Patches

```bash
git format-patch -3                       # last 3 commits -> 000N-*.patch
git format-patch origin/main -o patches/  # all commits not on origin/main
git apply --check 0001-fix.patch          # dry run
git apply 0001-fix.patch                  # apply to worktree only
git am patches/*.patch                    # apply as commits (keeps author)
git am --abort                            # if it fails
```

Plain diff as a patch:
```bash
git diff > change.patch
git apply --check change.patch && git apply change.patch
```

## Large Repositories

```bash
git clone --depth 1 <url>                 # shallow clone
git fetch --unshallow                     # later, get full history
git clone --filter=blob:none <url>        # partial clone: blobs fetched on demand
git sparse-checkout set src/service-a docs
git sparse-checkout list
git sparse-checkout disable
scalar clone <url>                        # preconfigured for large repos
```

## Submodules

```bash
git clone --recurse-submodules <url>
git submodule update --init --recursive        # in an existing clone
git submodule update --remote vendor/lib       # move submodule to its remote branch tip
git add vendor/lib && git commit -m "Bump lib"
```

## New Repository Pushed to a Remote

```bash
git init -b main
git add -A
git commit -m "Initial commit"
git remote add origin git@github.com:org/new-repo.git
git push -u origin main
```

## Move a Repository to a New Remote (all branches and tags)

```bash
git clone --mirror https://old.example.com/org/repo.git
cd repo.git
git push --mirror https://new.example.com/org/repo.git
```
`--mirror` push overwrites and deletes refs on the destination to match: only
use against an empty or disposable target.
