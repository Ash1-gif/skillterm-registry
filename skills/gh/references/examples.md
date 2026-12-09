# gh Workflows and Examples

Set these once at the top of an automated session:

```bash
export GH_PROMPT_DISABLED=1
export GH_PAGER=cat
```

## Workflow: Full PR lifecycle

```bash
# 1. Branch, commit, push
git switch -c fix/login-race
git commit -am "Fix login race"
git push -u origin fix/login-race

# 2. Open the PR (body from file avoids quoting problems)
gh pr create --title "Fix login race" --body-file pr.md --base main --label bug

# 3. Wait for CI
gh pr checks --watch

# 4. Inspect review state
gh pr view --json reviewDecision,mergeable,state

# 5. Merge (after confirming with the user)
gh pr merge --squash --delete-branch
```

## Workflow: Debug a failing CI run

```bash
# Latest runs on the current branch
gh run list --branch "$(git branch --show-current)" --limit 5

# Most recent failed run ID
RUN_ID=$(gh run list --branch main --json databaseId,conclusion \
  --jq '[.[] | select(.conclusion=="failure")][0].databaseId')

# Only failed step logs
gh run view "$RUN_ID" --log-failed

# Job structure
gh run view "$RUN_ID" --verbose

# Rerun failed jobs and wait
gh run rerun "$RUN_ID" --failed
gh run watch "$RUN_ID" --exit-status
```

## Workflow: Review someone else's PR locally

```bash
gh pr checkout 321          # or: gh co 321
gh pr diff 321
# ... run tests ...
gh pr review 321 --approve --body "Tested locally, LGTM"
```

## Workflow: Cut a release

```bash
git tag v1.4.0 && git push origin v1.4.0
gh release create v1.4.0 ./dist/*.tar.gz --title "v1.4.0" --generate-notes
gh release view v1.4.0 --json assets --jq '.assets[].name'

# Fix a broken asset
gh release upload v1.4.0 ./dist/app-linux.tar.gz --clobber
```

## Workflow: Trigger a manual (workflow_dispatch) deploy

```bash
gh workflow run deploy.yml --ref main -f environment=staging -f version=1.4.0
# Find the run that was just created
gh run list --workflow deploy.yml --limit 1 --json databaseId --jq '.[0].databaseId'
```

## Workflow: Triage issues in bulk

```bash
# Label every open issue mentioning "timeout"
gh issue list --search "timeout in:title,body" --state open --json number --jq '.[].number' |
  while read -r n; do gh issue edit "$n" --add-label needs-triage; done

# Close stale issues (confirm with the user first)
gh issue list --search "updated:<2025-01-01" --state open --json number --jq '.[].number' |
  while read -r n; do gh issue close "$n" --comment "Closing as stale"; done
```

## Workflow: Copy labels between repos

```bash
gh label clone SOURCE_OWNER/SOURCE_REPO -R TARGET_OWNER/TARGET_REPO
```

## Workflow: Set Actions secrets without exposing values

```bash
# From a file
gh secret set DEPLOY_KEY < ./deploy_key

# From another command's output (value never appears in argv)
some-command-that-prints-secret | gh secret set API_TOKEN

# Environment-scoped
gh secret set DB_PASSWORD --env production < ./db_password.txt
```

## Workflow: Publish an existing local project

```bash
cd my-project
git init && git add . && git commit -m "Initial commit"
gh repo create my-project --private --source . --remote origin --push
```

## Workflow: Work across many repos

```bash
gh repo list my-org --limit 200 --json nameWithOwner,isArchived \
  --jq '.[] | select(.isArchived | not) | .nameWithOwner' |
  while read -r repo; do
    echo "== $repo"
    gh pr list -R "$repo" --state open --json number,title --jq '.[] | "#\(.number) \(.title)"'
  done
```

## CI usage (GitHub Actions)

```yaml
- name: Comment on PR
  env:
    GH_TOKEN: ${{ github.token }}
  run: gh pr comment ${{ github.event.pull_request.number }} --body "Build passed"
```

`gh` is preinstalled on GitHub-hosted runners; it only needs `GH_TOKEN`.

## Shell completion

```bash
gh completion -s bash > ~/.local/share/bash-completion/completions/gh
gh completion -s zsh  > "${fpath[1]}/_gh"
```
