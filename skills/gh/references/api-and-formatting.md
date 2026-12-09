# gh api, JSON and Formatting

## gh api

`gh api <endpoint> [flags]` makes an authenticated request to the GitHub REST API (v3)
or, with endpoint `graphql`, the GraphQL API (v4).

### Endpoint placeholders
`{owner}`, `{repo}` and `{branch}` are replaced from the current repository (or
`GH_REPO`). Quote them in shells that treat braces specially.

```bash
gh api repos/{owner}/{repo}/pulls
gh api 'repos/{owner}/{repo}/branches/{branch}'
```

### Flags

| Flag | Meaning |
|------|---------|
| `-X, --method` | HTTP method (default GET; POST once params are added) |
| `-f, --raw-field key=value` | String parameter |
| `-F, --field key=value` | Typed parameter: `true`/`false`/`null`/integers converted; `@file` reads file (`@-` stdin); `{owner}` etc. expanded |
| `-H, --header 'Name: value'` | Extra request header |
| `--input FILE` | Request body from file (`-` = stdin) |
| `-i, --include` | Print response status and headers |
| `--paginate` | Fetch all pages |
| `--slurp` | With `--paginate`, wrap all pages into one JSON array |
| `-q, --jq EXPR` | Filter response with jq syntax |
| `-t, --template TMPL` | Format response with Go template |
| `--cache DURATION` | Cache response, e.g. `3600s`, `60m`, `1h` |
| `--hostname HOST` | Target a GitHub Enterprise host |
| `--silent` | Do not print the response body |
| `--verbose` | Include full HTTP request/response |
| `-p, --preview NAME` | Opt into API previews |

### Parameter semantics
- For GET requests, fields become query-string parameters.
- For other methods they become a JSON body.
- Nested values: `-f 'labels[]=bug' -f 'labels[]=ui'` builds an array;
  `-F 'settings[enabled]=true'` builds an object.

### REST examples

```bash
# Current user
gh api user --jq .login

# All open issue titles across pages
gh api repos/OWNER/REPO/issues --paginate --jq '.[].title'

# Collect all pages into one array, then post-process
gh api repos/OWNER/REPO/pulls --paginate --slurp | jq 'add | length'

# Create an issue with labels
gh api repos/OWNER/REPO/issues -f title='Bug' -f body='Details' -f 'labels[]=bug'

# Search must be GET; adding -f would otherwise switch to POST
gh api -X GET search/issues -f q='repo:OWNER/REPO is:open label:bug' --jq '.total_count'

# Typed fields
gh api -X PATCH repos/OWNER/REPO -F has_wiki=false -F has_projects=false

# Body from a JSON file
gh api -X PUT repos/OWNER/REPO/topics --input topics.json

# Delete (DESTRUCTIVE)
gh api -X DELETE repos/OWNER/REPO/git/refs/heads/old-branch

# Check rate limit
gh api rate_limit --jq '.resources.core'
```

### GraphQL

```bash
gh api graphql -f query='query { viewer { login } }'

# Variables: -f for strings, -F for typed values
gh api graphql -F owner='{owner}' -F name='{repo}' -f query='
  query($owner: String!, $name: String!) {
    repository(owner: $owner, name: $name) {
      pullRequests(states: OPEN, first: 10) { nodes { number title } }
    }
  }' --jq '.data.repository.pullRequests.nodes[]'

# Pagination with GraphQL requires $endCursor and pageInfo { hasNextPage endCursor }
gh api graphql --paginate -f query='
  query($endCursor: String) {
    viewer {
      repositories(first: 100, after: $endCursor) {
        nodes { nameWithOwner }
        pageInfo { hasNextPage endCursor }
      }
    }
  }' --jq '.data.viewer.repositories.nodes[].nameWithOwner'
```

## --json / --jq / --template on regular commands

```bash
# List available fields (prints them and exits)
gh pr view --json
gh issue list --json

gh pr list --json number,title,headRefName,isDraft
gh pr view 42 --json statusCheckRollup --jq '.statusCheckRollup[] | {name, conclusion}'
gh issue list --json number,labels --jq '.[] | select(any(.labels[]; .name=="bug")) | .number'
gh repo view --json defaultBranchRef --jq .defaultBranchRef.name
gh release list --json tagName,isLatest --jq '.[] | select(.isLatest) | .tagName'
```

`--jq` uses gh's built-in jq implementation; no external `jq` is needed.

## Go templates

`--template` accepts Go `text/template` syntax plus helpers (see `gh help formatting`):

| Helper | Use |
|--------|-----|
| `tablerow` / `tablerender` | Aligned table output |
| `timeago` | Relative time (`3 days ago`) |
| `timefmt` | Format a timestamp |
| `truncate` | Truncate string to width |
| `join` | Join a list with a separator |
| `pluck` | Extract a field from each element |
| `color` / `autocolor` | Colorize text |
| `hyperlink` | Terminal hyperlink |

```bash
gh pr list --json number,title,updatedAt --template \
  '{{range .}}{{tablerow (printf "#%v" .number) .title (timeago .updatedAt)}}{{end}}'

gh issue list --json number,title,labels --template \
  '{{range .}}{{.number}} {{.title}} [{{pluck "name" .labels | join ", "}}]{{"\n"}}{{end}}'
```
