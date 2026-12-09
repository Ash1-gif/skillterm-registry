---
name: gh
description: |
  GitHub CLI (gh) for working with GitHub from the terminal: pull requests, issues,
  repositories, releases, GitHub Actions runs and workflows, gists, secrets and
  variables, labels, searches, Projects, codespaces, and raw REST/GraphQL calls via
  `gh api`. Use it to open, review, check or merge a PR, check CI status, view failed
  job logs, rerun a workflow, create an issue, clone or fork a repo, cut a release,
  upload assets, set an Actions secret, or script GitHub with JSON output (--json/--jq).
  Triggers on: gh, github cli, pull request, PR, open a PR, merge PR, review PR,
  gh pr, gh issue, gh repo, gh release, gh run, gh workflow, gh api, github actions,
  CI checks, workflow run, github issue, github release, gist.
metadata:
  version: "1.0.0"
  tool-version: "2.96.0"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "<command> <subcommand> [flags]"
  tags:
    - git
    - github
    - ci
    - devops
---

# gh (GitHub CLI)

`gh` brings GitHub to the command line: pull requests, issues, repositories, releases,
Actions runs and arbitrary API calls, authenticated as you. Syntax is always
`gh <command> <subcommand> [flags]`.

## Overview

- **Repository context**: inside a git checkout, `gh` targets that repo (from its git
  remotes). Anywhere else, or to target a different repo, pass `-R OWNER/REPO`
  (`--repo`). Set `GH_REPO=OWNER/REPO` to apply it to every command.
- **Current-branch defaults**: `gh pr view`, `gh pr checks`, `gh pr merge` etc. with no
  argument act on the PR for the current branch. Arguments can be a number, URL or
  branch name.
- **Interactive vs scripted**: many commands prompt when flags are missing. Agents
  should always pass the flags explicitly (title, body, merge method, `--yes`) and set
  `GH_PROMPT_DISABLED=1` so a missing flag fails instead of hanging.
- **Structured output**: most `list`/`view` commands support `--json <fields>`, `--jq`
  and `--template`. Prefer them over parsing human-readable tables.
- **Help is authoritative**: `gh <command> <subcommand> --help` for any command;
  `gh help environment`, `gh help formatting`, `gh help exit-codes`, `gh help reference`.

Preview commands (`discussion`, `skill`, `agent-task`, `copilot`, `preview`) may change
between releases. Check their `--help` before using them.

## Installation

```bash
brew install gh                 # macOS / Linuxbrew
winget install --id GitHub.cli  # Windows
# Debian/Ubuntu/Fedora: use the official package repo, see https://cli.github.com
gh --version                    # e.g. "gh version 2.96.0 (2026-07-02)"
```

## Authentication

```bash
gh auth status                      # who am I, which hosts, token scopes
gh auth login                       # interactive (browser or token)
gh auth login --with-token < token.txt   # non-interactive, token on stdin
gh auth refresh -s project,read:org # add scopes to the existing token
gh auth setup-git                   # make git use gh as credential helper
gh auth switch                      # switch active account
gh auth token                       # print token (avoid: leaks into logs/context)
```

In CI or headless sessions, export `GH_TOKEN` (takes precedence over stored credentials);
`GITHUB_TOKEN` also works. For GitHub Enterprise Server use `GH_HOST` and
`GH_ENTERPRISE_TOKEN`, or `gh auth login --hostname <host>`.
Exit code **4** means authentication is required.

## Common Operations

### Pull requests

```bash
# Create (non-interactive). --fill uses commit title/body; --draft for draft PRs
gh pr create --title "Fix login race" --body "Closes #123" --base main
gh pr create --fill --draft
gh pr create --title "Docs" --body-file pr-body.md --label docs --reviewer octocat

# List / view / diff
gh pr list                                  # open PRs
gh pr list --state merged --limit 20
gh pr list --author @me
gh pr view 42                               # or URL or branch; no arg = current branch
gh pr view 42 --comments
gh pr diff 42
gh pr status                                # PRs relevant to you / current branch

# Check out a PR locally (alias: gh co 42)
gh pr checkout 42

# CI checks
gh pr checks 42
gh pr checks 42 --watch                     # block until checks finish

# Review
gh pr review 42 --approve
gh pr review 42 --request-changes --body "Please add tests"
gh pr review 42 --comment --body "Looks reasonable"
gh pr comment 42 --body "Rebased on main"

# Edit / state
gh pr edit 42 --add-label bug --add-reviewer octocat
gh pr ready 42                              # mark draft as ready
gh pr close 42
gh pr reopen 42

# Merge: ALWAYS pass a method flag when non-interactive
gh pr merge 42 --squash --delete-branch
gh pr merge 42 --merge
gh pr merge 42 --rebase
gh pr merge 42 --squash --auto              # merge when requirements pass
```

### Issues

```bash
gh issue create --title "Crash on startup" --body "Steps: ..." --label bug
gh issue create --title "Spec" --body-file spec.md --assignee @me
gh issue list --label bug --state open --limit 50
gh issue list --assignee @me
gh issue view 123 --comments
gh issue comment 123 --body "Fixed in #42"
gh issue edit 123 --add-label triaged --remove-label needs-info
gh issue close 123 --comment "Duplicate of #100"
gh issue reopen 123
gh issue develop 123 --checkout             # create + check out a linked branch
```

### Repositories

```bash
gh repo clone cli/cli                       # extra git args after --
gh repo clone cli/cli -- --depth 1
gh repo view                                # current repo README/summary
gh repo view cli/cli --web
gh repo fork cli/cli --clone
gh repo create my-app --private --clone
gh repo create my-app --public --source . --push   # publish existing local repo
gh repo list my-org --limit 100
gh repo edit --description "New desc" --default-branch main
gh repo sync                                # sync fork/branch with upstream
gh repo set-default OWNER/REPO              # pick default when multiple remotes
gh repo archive OWNER/REPO --yes
gh repo delete OWNER/REPO --yes             # DESTRUCTIVE, irreversible
```

### GitHub Actions: runs and workflows

```bash
gh run list --limit 10
gh run list --workflow ci.yml --branch main
gh run view                                 # pick interactively; pass ID in scripts
gh run view 1234567890
gh run view 1234567890 --log-failed         # only logs of failed steps
gh run view 1234567890 --log
gh run watch 1234567890 --exit-status       # wait; non-zero exit if run fails
gh run rerun 1234567890 --failed            # rerun failed jobs only
gh run cancel 1234567890
gh run download 1234567890 -n artifact-name -D ./out

gh workflow list
gh workflow view ci.yml
gh workflow run deploy.yml --ref main -f environment=staging   # workflow_dispatch inputs
gh workflow enable ci.yml
gh workflow disable ci.yml

gh cache list
gh cache delete <cache-id-or-key>
```

### Releases

```bash
gh release list
gh release view v1.2.0
gh release create v1.2.0 --title "v1.2.0" --notes "Bug fixes"
gh release create v1.2.0 --generate-notes ./dist/*.tar.gz      # attach assets
gh release create v1.3.0-rc1 --prerelease --draft --notes-file NOTES.md
gh release upload v1.2.0 ./dist/app.zip --clobber              # overwrite asset
gh release download v1.2.0 -p '*.tar.gz' -D ./downloads
gh release edit v1.2.0 --draft=false
gh release delete v1.2.0 --yes --cleanup-tag                   # DESTRUCTIVE
```

### Secrets and variables

```bash
gh secret list
gh secret set API_KEY < api_key.txt          # read value from stdin/file
gh secret set API_KEY --env production < api_key.txt
gh secret set ORG_KEY --org my-org --visibility all < key.txt
gh secret delete API_KEY

gh variable list
gh variable set REGION --body us-east-1
gh variable get REGION
gh variable delete REGION
```

Never put secret values directly on the command line (`--body "s3cr3t"`); they end up
in shell history and process listings. Pipe from a file or another command instead.

### Search

```bash
gh search repos "language:go stars:>1000" --limit 20
gh search issues "memory leak" --repo cli/cli --state open
gh search prs --author @me --state open
gh search code "TODO" --repo OWNER/REPO
gh search commits "fix typo" --repo OWNER/REPO
# Qualifiers starting with "-" need "--" so they are not parsed as flags
gh search issues -- "crash -label:wontfix"
```

### Other everyday commands

```bash
gh status                         # your assigned issues, PRs, review requests, mentions
gh browse                         # open repo in browser
gh browse 42                      # open issue/PR 42
gh browse src/main.go:120 --no-browser   # print URL instead of opening
gh gist create notes.md --public --desc "notes"
gh gist list
gh label create needs-triage --color FBCA04 --description "New"
gh label list
gh alias set prd 'pr view --web'
gh extension install owner/gh-extension-name
gh config set pager cat           # disable pager
gh config set git_protocol ssh
```

## JSON Output and Scripting

```bash
# Discover available fields: pass --json with no field list
gh pr list --json

# Select fields; filter with built-in jq (no jq binary needed)
gh pr list --json number,title,author --jq '.[] | "\(.number)\t\(.title)\t\(.author.login)"'
gh issue list --label bug --json number --jq '.[].number'
gh run list --json databaseId,status,conclusion --jq '.[] | select(.conclusion=="failure") | .databaseId'
gh pr view 42 --json state,mergeable,reviewDecision

# Go templates
gh pr list --json number,title --template '{{range .}}#{{.number}} {{.title}}{{"\n"}}{{end}}'
```

See [references/api-and-formatting.md](references/api-and-formatting.md) for `gh api`,
GraphQL, pagination and template helpers.

## gh api (quick form)

```bash
gh api repos/{owner}/{repo}                          # placeholders filled from current repo
gh api repos/{owner}/{repo}/issues --paginate --jq '.[].title'
gh api repos/OWNER/REPO/issues -f title="Bug" -f body="Details"   # params => POST
gh api -X GET search/issues -f q='repo:cli/cli is:open'           # force GET with params
gh api -X PATCH repos/OWNER/REPO -F has_wiki=false                # -F = typed (bool/int/@file)
gh api graphql -f query='query { viewer { login } }'
```

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success |
| `1` | Error |
| `2` | Command canceled |
| `4` | Authentication required |

Specific commands can define more (check the command's `--help`; for example
`gh pr checks` documents a distinct code for pending checks). `gh run watch` only
reflects the run result when given `--exit-status`.

## Environment Variables (most useful)

| Variable | Purpose |
|----------|---------|
| `GH_TOKEN` / `GITHUB_TOKEN` | Token for github.com; overrides stored credentials |
| `GH_ENTERPRISE_TOKEN` | Token for GitHub Enterprise Server |
| `GH_HOST` | Default host when not inferable from a git remote |
| `GH_REPO` | Default `OWNER/REPO` (same as `-R`) |
| `GH_PROMPT_DISABLED` | Disable interactive prompts (set for automation) |
| `GH_PAGER` / `PAGER` | Pager program; `GH_PAGER=cat` disables paging |
| `GH_EDITOR` | Editor for composing text |
| `GH_BROWSER` | Browser for `--web` / `gh browse` |
| `GH_CONFIG_DIR` | Config directory location |
| `GH_DEBUG` | Verbose logging (`api` also logs HTTP traffic) |
| `NO_COLOR` | Disable color output |

Full list: `gh help environment`.

## Pitfalls for Agents

1. **Hanging on prompts**: `gh pr create` without `--title`/`--body` (or `--fill`),
   `gh pr merge` without `--merge|--squash|--rebase`, `gh run view` without an ID, and
   delete commands without `--yes` will prompt. Pass everything explicitly and set
   `GH_PROMPT_DISABLED=1`.
2. **Pager blocks output**: set `GH_PAGER=cat` (or `gh config set pager cat`).
3. **Wrong repo**: in a fork with multiple remotes, gh may target upstream. Use
   `-R OWNER/REPO` or `gh repo set-default`.
4. **`gh api` method switch**: adding `-f`/`-F` changes the default method from GET to
   POST. Use `-X GET` for query-string searches.
5. **`-f` vs `-F`**: `-f` always sends strings; `-F` converts `true`/`false`/numbers
   and reads `@file` contents.
6. **Pagination**: `list` commands have a default `--limit` (often 30); raise it.
   `gh api` returns one page unless `--paginate`.
7. **Multi-line bodies**: use `--body-file FILE` (or `--body-file -` for stdin) rather
   than fighting shell quoting.
8. **Destructive commands**: `repo delete`, `release delete`, `issue delete`,
   `run delete`, `cache delete`, `secret delete`, `gist delete`. Confirm intent with the
   user before passing `--yes`.
9. **Missing scopes**: errors mentioning scopes (e.g. Projects needs `project`) are
   fixed with `gh auth refresh -s <scope>`.

## References

- [Complete command catalogue](references/commands.md) - every command and subcommand
- [API, JSON and formatting](references/api-and-formatting.md) - `gh api`, GraphQL, `--jq`, templates
- [Workflows and examples](references/examples.md) - PR lifecycle, CI debugging, releases, scripts
- [Troubleshooting](references/troubleshooting.md) - auth, prompts, host/repo resolution
- Official manual: https://cli.github.com/manual
