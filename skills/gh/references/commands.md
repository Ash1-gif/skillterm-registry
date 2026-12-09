# gh Command Catalogue

All top-level commands in gh 2.96.0 with their common subcommands. Always confirm exact
flags with `gh <command> <subcommand> --help`; `gh help reference` prints the full
reference for every command.

Global conventions:
- `-R, --repo OWNER/REPO` selects the repository for most repo-scoped commands.
- `--help` works on every command and subcommand.
- `--json FIELDS`, `-q/--jq EXPR`, `-t/--template TMPL` on most list/view commands.
- `-w/--web` on many view/create commands opens the browser instead.

## Core Commands

| Command | Purpose | Subcommands |
|---------|---------|-------------|
| `auth` | Authenticate gh and git with GitHub | `login`, `logout`, `refresh`, `setup-git`, `status`, `switch`, `token` |
| `browse` | Open repo, issues, PRs, files in browser | (none; takes number, path, `path:line`, or commit) |
| `codespace` | Connect to and manage codespaces | `code`, `cp`, `create`, `delete`, `edit`, `jupyter`, `list`, `logs`, `ports`, `rebuild`, `ssh`, `stop`, `view` |
| `discussion` | GitHub Discussions (preview) | see `gh discussion --help` |
| `gist` | Manage gists | `clone`, `create`, `delete`, `edit`, `list`, `rename`, `view` |
| `issue` | Manage issues | `create`, `list`, `status`, `close`, `comment`, `delete`, `develop`, `edit`, `lock`, `pin`, `reopen`, `transfer`, `unlock`, `unpin`, `view` |
| `org` | Manage organizations | `list` |
| `pr` | Manage pull requests | `create`, `list`, `status`, `checkout`, `checks`, `close`, `comment`, `diff`, `edit`, `lock`, `merge`, `ready`, `reopen`, `revert`, `review`, `unlock`, `update-branch`, `view` |
| `project` | GitHub Projects | `close`, `copy`, `create`, `delete`, `edit`, `field-create`, `field-delete`, `field-list`, `item-add`, `item-archive`, `item-create`, `item-delete`, `item-edit`, `item-list`, `link`, `list`, `mark-template`, `unlink`, `view` |
| `release` | Manage releases | `create`, `list`, `delete`, `delete-asset`, `download`, `edit`, `upload`, `view`, `verify`, `verify-asset` |
| `repo` | Manage repositories | `create`, `list`, `archive`, `autolink`, `clone`, `delete`, `deploy-key`, `edit`, `fork`, `gitignore`, `license`, `rename`, `set-default`, `sync`, `unarchive`, `view` |
| `skill` | Install and manage agent skills (preview) | see `gh skill --help` |

## GitHub Actions Commands

| Command | Purpose | Subcommands |
|---------|---------|-------------|
| `cache` | Manage Actions caches | `delete`, `list` |
| `run` | Workflow runs | `cancel`, `delete`, `download`, `list`, `rerun`, `view`, `watch` |
| `workflow` | Workflows | `disable`, `enable`, `list`, `run`, `view` |

`gh help actions` gives an overview of Actions-related commands.

## Alias Commands

| Alias | Expands to |
|-------|-----------|
| `co` | `pr checkout` |

## Additional Commands

| Command | Purpose | Subcommands |
|---------|---------|-------------|
| `agent-task` | Agent tasks (preview) | see `gh agent-task --help` |
| `alias` | Command shortcuts | `delete`, `import`, `list`, `set` |
| `api` | Authenticated REST/GraphQL request | (none) - see api-and-formatting.md |
| `attestation` | Artifact attestations | `download`, `trusted-root`, `verify` |
| `completion` | Shell completion scripts | `gh completion -s bash|zsh|fish|powershell` |
| `config` | gh configuration | `clear-cache`, `get`, `list`, `set` |
| `copilot` | GitHub Copilot CLI (preview) | see `gh copilot --help` |
| `extension` | gh extensions | `browse`, `create`, `exec`, `install`, `list`, `remove`, `search`, `upgrade` |
| `gpg-key` | GPG keys | `add`, `delete`, `list` |
| `label` | Labels | `clone`, `create`, `delete`, `edit`, `list` |
| `licenses` | Third-party license info | (none) |
| `preview` | Execute previews of gh features | see `gh preview --help` |
| `ruleset` | Repo rulesets | `check`, `list`, `view` |
| `search` | Search GitHub | `code`, `commits`, `issues`, `prs`, `repos` |
| `secret` | Secrets (repo/env/org/user) | `delete`, `list`, `set` |
| `ssh-key` | SSH keys | `add`, `delete`, `list` |
| `status` | Cross-repo summary of issues, PRs, notifications | (none) |
| `variable` | Actions variables | `delete`, `get`, `list`, `set` |

## Help Topics

| Topic | Command |
|-------|---------|
| Accessibility | `gh help accessibility` |
| Actions overview | `gh help actions` |
| Environment variables | `gh help environment` |
| Exit codes | `gh help exit-codes` |
| JSON formatting | `gh help formatting` |
| MinTTY | `gh help mintty` |
| Full reference | `gh help reference` |
| Telemetry | `gh help telemetry` |

## Frequently Used Flags by Command

### `gh pr create`
| Flag | Meaning |
|------|---------|
| `-t, --title` | PR title |
| `-b, --body` / `-F, --body-file` | Body text / file (`-` = stdin) |
| `-B, --base` | Base branch |
| `-H, --head` | Head branch (default: current) |
| `-f, --fill` | Use commit info for title/body |
| `-d, --draft` | Open as draft |
| `-l, --label`, `-r, --reviewer`, `-a, --assignee`, `-m, --milestone` | Metadata (repeatable or comma-separated) |
| `-w, --web` | Open in browser to finish |

### `gh pr merge`
| Flag | Meaning |
|------|---------|
| `-m, --merge` / `-s, --squash` / `-r, --rebase` | Merge method (required when non-interactive) |
| `-d, --delete-branch` | Delete local and remote branch after merge |
| `--auto` | Enable auto-merge once requirements are met |
| `--disable-auto` | Turn auto-merge off |
| `--admin` | Bypass requirements using admin rights (use with care) |
| `-t, --subject`, `-b, --body` | Merge commit message |

### `gh pr list` / `gh issue list`
| Flag | Meaning |
|------|---------|
| `-s, --state` | `open`, `closed`, `merged` (PRs), `all` |
| `-L, --limit` | Max items |
| `-A, --author`, `-a, --assignee`, `-l, --label` | Filters (`@me` supported) |
| `-S, --search` | GitHub search query |
| `--json`, `-q/--jq`, `-t/--template` | Structured output |

### `gh run view`
| Flag | Meaning |
|------|---------|
| `--log` | Full log |
| `--log-failed` | Logs of failed steps only |
| `-j, --job` | Specific job ID |
| `-v, --verbose` | Show job steps |
| `--exit-status` | Exit non-zero if run failed |
| `-w, --web` | Open in browser |

### `gh release create`
| Flag | Meaning |
|------|---------|
| `-t, --title` | Release title |
| `-n, --notes` / `-F, --notes-file` | Notes text / file |
| `--generate-notes` | Auto-generate notes from PRs |
| `-d, --draft`, `-p, --prerelease` | Release state |
| `--target` | Branch or commit SHA for a new tag |
| `--latest` | Mark as latest |
| positional `files...` | Assets to upload (`file#label` sets a display label) |

### `gh repo create`
| Flag | Meaning |
|------|---------|
| `--public` / `--private` / `--internal` | Visibility (one required non-interactively) |
| `-c, --clone` | Clone after creating |
| `-s, --source`, `--push`, `-r, --remote` | Publish an existing local repo |
| `-d, --description`, `-h, --homepage` | Metadata |
| `-p, --template` | Create from template repo |
| `-g, --gitignore`, `-l, --license` | Initial files |
