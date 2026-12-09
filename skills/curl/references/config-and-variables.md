# curl Config Files and Variables

## Config Files (`-K` / `.curlrc`)

`-K <file>` reads arguments from a file as if they were typed on the command line. `-K -` reads the file from stdin. `-K` can be used several times.

### Syntax Rules

- Write one option per line, with the option and its parameter on the same line.
- Long names may omit the leading `--`. In that form, `=` or `:` may separate the name and value.
- With `-x` or `--xx` dashes, use **no** `=` or `:`. Separate the value with whitespace.
- Parameters containing whitespace, or starting with `:` or `=`, must be **double-quoted**. Escapes `\\ \" \t \n \r \v` work inside quotes.
- A line whose first non-blank character is `#` is a comment.
- URLs must be given with `url = "..."`. A bare URL on its own line does not work.
- A single line may be at most 10 MB (8.2.0+).

```
# --- example.curlrc ---
url = "https://example.com"
output = "curlhere.html"
user-agent = "superagent/1.0"

# a second URL
url = "https://example.com/docs/manpage.html"
-O
referer = "http://nowhereatall.example.com/"
```

### Default Config Search Order

The default config is read **even when `-K` is used**, unless `-q` is the very first argument:

1. `$CURL_HOME/.curlrc`
2. `$XDG_CONFIG_HOME/curlrc` (7.73.0+)
3. `$HOME/.curlrc`
4. Windows: `%USERPROFILE%\.curlrc`
5. Windows: `%APPDATA%\.curlrc`
6. Windows: `%USERPROFILE%\Application Data\.curlrc`
7. Non-Windows: the home directory found via getpwuid
8. Windows: the directory of curl.exe

On Windows both `.curlrc` and `_curlrc` are checked, and `.curlrc` is preferred.

### Keeping Credentials Out of argv with `-K -`

```bash
# The secret goes through stdin and never appears in ps output or shell history
printf 'user = "%s:%s"\n' "$USERNAME" "$PASSWORD" | curl -K - -sS -f "https://example.com/api"
```

Use `printf` (a shell builtin) for this. An external command would show the secret in its own argv.

## Variables (curl 8.3.0+)

### Setting Variables

| Form | Meaning |
|------|---------|
| `--variable name=content` | Literal value |
| `--variable name@file` | Value read from a file (`@-` reads stdin) |
| `--variable %NAME` | Import the env var `NAME`. Errors if it is unset. |
| `--variable %NAME=default` | Import the env var, with a default if it is unset |
| `--variable %NAME@default` | Same as above, using the `@` form |

### Expanding Variables

Prefix any option with `--expand-` to expand `{{name}}` in its argument: `--expand-url`, `--expand-header`, `--expand-data`, `--expand-user`, `--expand-variable`, and so on.

- An unknown variable expands to an empty string.
- Write a literal `{{` as `\{{`.

### Functions

Functions are chained with colons: `{{name:trim:url}}`.

| Function | Effect |
|----------|--------|
| `trim` | Strip leading and trailing whitespace |
| `json` | Output the value as a JSON quoted string |
| `url` | URL-encode the value |
| `b64` | Base64-encode the value |

Content containing null bytes causes an error unless it is encoded.

### Examples

```bash
# Put an env var in the URL; fail if USER is unset
curl --variable '%USER' --expand-url "https://example.com/api/{{USER}}/method"

# Read a secret file, trim it, URL-encode it, and send it as POST data
curl --variable %HOME \
     --expand-variable fix@{{HOME}}/.secret \
     --expand-data "{{fix:trim:url}}" \
     https://example.com/

# Safe JSON construction
curl --variable msg@message.txt \
     --expand-data '{"text": {{msg:trim:json}}}' \
     -H "Content-Type: application/json" https://example.com/api
```
