# Scripting with Git

Porcelain output (status, log, branch) is designed for humans and may change.
Use plumbing commands and porcelain formats (`--porcelain`, `--format`) in
scripts.

## Non-Interactive Baseline

```bash
export GIT_PAGER=cat            # no pager
export GIT_EDITOR=true          # never open an editor
export GIT_TERMINAL_PROMPT=0    # fail instead of prompting for credentials
git -C "$repo" --no-pager ...   # explicit repo, no pager
```

For a hermetic environment that ignores user/system config:

```bash
export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_NOSYSTEM=1
```

## Exit Codes Worth Knowing

General rule: `0` success, non-zero failure (`128` for fatal errors such as
"not a git repository"). Several commands use exit status as an answer:

| Command | Exit 0 | Exit 1 |
|---------|--------|--------|
| `git diff --quiet` | no unstaged changes | unstaged changes exist |
| `git diff --cached --quiet` | nothing staged | staged changes exist |
| `git diff --exit-code` | no differences (still prints diff) | differences |
| `git merge-base --is-ancestor A B` | A is an ancestor of B | not an ancestor |
| `git rev-parse --verify --quiet <ref>` | ref resolves | does not resolve |
| `git show-ref --verify --quiet refs/heads/X` | branch exists | missing |
| `git check-ignore -q <path>` | path is ignored | not ignored |
| `git grep -q <pattern>` | match found | no match |
| `git ls-remote --exit-code origin <ref>` | ref exists on remote | (exit 2) no matching refs |
| `git bisect run <script>` script | script 0 = good | 1-127 (except 125) = bad, 125 = skip |

## Recipes

### Repository detection
```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  root=$(git rev-parse --show-toplevel)
fi
```

### Current branch / commit
```bash
branch=$(git rev-parse --abbrev-ref HEAD)     # "HEAD" when detached
sha=$(git rev-parse HEAD)
short=$(git rev-parse --short HEAD)
git symbolic-ref --short -q HEAD || echo "detached"
```

### Is the worktree clean?
```bash
if [ -z "$(git status --porcelain)" ]; then echo clean; fi
# tracked files only:
git diff --quiet && git diff --cached --quiet && echo "no tracked changes"
```

### Parse status
`git status --porcelain` prints `XY path` per line: X = index status,
Y = worktree status (`M` modified, `A` added, `D` deleted, `R` renamed,
`??` untracked, `UU` both modified/conflict). Use `-z` for NUL-separated
output when paths may contain spaces or newlines:

```bash
git status --porcelain -z
```

### List branches / tags
```bash
git for-each-ref --format='%(refname:short)' refs/heads/
git for-each-ref --sort=-committerdate --format='%(committerdate:short) %(refname:short)' refs/heads/
git for-each-ref --format='%(refname:short)' refs/tags/
git branch --show-current
```

### Default branch of a remote
```bash
git symbolic-ref --short refs/remotes/origin/HEAD     # e.g. origin/main
git ls-remote --symref origin HEAD                    # ask the remote
```

### Ahead/behind counts
```bash
git rev-list --left-right --count main...origin/main   # "<ahead>\t<behind>"
git rev-list --count HEAD                              # total commits
```

### Files
```bash
git ls-files                                    # tracked files
git ls-files --others --exclude-standard        # untracked, not ignored
git ls-files -m                                 # modified
git diff --name-only --diff-filter=U            # conflicted
git diff --name-only HEAD~1 HEAD                # changed in last commit
git ls-tree -r --name-only HEAD                 # files at a commit
```

### Objects
```bash
git cat-file -t <object>          # type
git cat-file -p <object>          # pretty-print content
git cat-file -e <object>          # exit 0 if object exists
git show HEAD:path/to/file > /tmp/file.old
```

### Log formats
```bash
git log --format='%H%x09%an%x09%ad%x09%s' --date=iso-strict -n 50
git log --format='%H' main..feature      # one hash per line
git rev-list main..feature               # same, plumbing
```
Placeholders: `%H` hash, `%h` short hash, `%an`/`%ae` author name/email,
`%ad` author date, `%cn`/`%cd` committer, `%s` subject, `%b` body, `%d` refs,
`%x09` tab, `%x00` NUL.

### Remote checks
```bash
git ls-remote --heads origin                   # remote branches
git ls-remote --tags origin                    # remote tags
git ls-remote --exit-code --heads origin feature >/dev/null && echo exists
```

### Validate a ref name
```bash
git check-ref-format --branch "feature/my-thing"
```

### Commits with fixed identity in CI
```bash
git -c user.name="ci-bot" -c user.email="ci-bot@example.com" \
    commit -m "chore: automated update"
```

### Run a command across many repos
```bash
for d in */; do
  [ -d "$d/.git" ] && git -C "$d" --no-pager log --oneline -n 1
done
```

## Safety Rules for Automation

- Check cleanliness before switching branches or resetting.
- Prefer `--ff-only` merges/pulls in automation; fail loudly instead of creating merges.
- Never `push --force` from automation to shared branches; use `--force-with-lease` only on bot-owned branches.
- Use `--no-optional-locks` for read-only background polling (status) to avoid lock contention.
- Pass secrets via `--config-env` or credential helpers, never embedded in URLs or `-c` (visible in process listings and possibly saved in config/remote URLs).
