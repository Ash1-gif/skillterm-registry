# gh Troubleshooting

## Quick diagnostics

```bash
gh --version
gh auth status                # accounts, hosts, token scopes
gh config list                # effective configuration
gh repo view --json nameWithOwner   # which repo gh thinks you are in
GH_DEBUG=api gh pr list       # log HTTP traffic
```

## Exit codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error |
| 2 | Command canceled (e.g. prompt aborted) |
| 4 | Authentication required |

Individual commands may add codes; see `gh help exit-codes` and the command's `--help`.

## Issue: command hangs

**Cause:** waiting on an interactive prompt or a pager.

**Fix:**
```bash
export GH_PROMPT_DISABLED=1
export GH_PAGER=cat
gh pr create --title "..." --body "..."   # supply all required inputs
gh pr merge 42 --squash                   # supply merge method
gh repo delete OWNER/REPO --yes           # only after user confirmation
```

## Issue: "authentication required" / exit code 4

```bash
gh auth login                                  # interactive
gh auth login --with-token < token.txt         # headless
export GH_TOKEN=...                            # CI; overrides stored login
```

If `GH_TOKEN`/`GITHUB_TOKEN` is set to a stale value it overrides a valid stored login;
unset it to fall back.

## Issue: missing token scope (e.g. Projects, org data)

Error text names the needed scope.
```bash
gh auth refresh -s project
gh auth refresh -s read:org,workflow
```
`refresh` does not apply when using `GH_TOKEN`; generate a token with the scope instead.

## Issue: "none of the git remotes configured for this repository point to a known GitHub host"

You are outside a GitHub checkout or the remote points elsewhere.
```bash
gh pr list -R OWNER/REPO
gh auth login --hostname github.example.com    # for Enterprise hosts
export GH_HOST=github.example.com
```

## Issue: commands target the upstream instead of your fork (or vice versa)

```bash
gh repo set-default              # interactive picker
gh repo set-default OWNER/REPO   # explicit
gh repo set-default --view       # show current default
```

## Issue: "no pull requests found for branch"

The current branch has no PR, or the branch was pushed to a fork with a different name.
Pass the PR number/URL explicitly, or `gh pr list --head BRANCH`.

## Issue: search query treated as flags

Queries with leading `-` (exclusions) must follow `--`:
```bash
gh search issues -- "is:open -label:wontfix"
gh pr list --search "-author:app/dependabot"   # OK when given as flag value
```

## Issue: `gh api` returned 404 for a GET with fields, or created something unexpectedly

Adding `-f/-F` switches the method to POST. Force GET:
```bash
gh api -X GET search/repositories -f q='topic:cli'
```

## Issue: only 30 results returned

Raise `--limit` on list commands, or use `--paginate` with `gh api`.

## Issue: `gh run watch` exits 0 although the run failed

Add `--exit-status`.

## Issue: git push/pull asks for a password

```bash
gh auth setup-git          # configure gh as git credential helper
gh config set git_protocol ssh   # or prefer SSH for clones
```

## Issue: JSON field name not recognized

Run the command with bare `--json` to print valid field names:
```bash
gh run list --json
```

## Getting help

- `gh <command> <subcommand> --help`
- `gh help reference`, `gh help environment`, `gh help formatting`
- Manual: https://cli.github.com/manual
- Issues: https://github.com/cli/cli/issues
