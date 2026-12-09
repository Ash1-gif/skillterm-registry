---
name: curl
description: |
  curl (v8.5) transfers data to or from a server using URLs over HTTP(S), FTP(S), SFTP, SCP, SMTP, IMAP, MQTT, WebSocket and more. Use it to call REST APIs, download or upload files, send form, JSON or multipart data, debug HTTP requests and headers, handle cookies, authenticate (Basic, Digest, client certs, AWS SigV4), resume downloads, and script HTTP checks with reliable exit codes. Triggers on: curl, make an HTTP request, call an API endpoint, POST JSON, download a file from a URL, upload a file, fetch a URL, check response headers, test an endpoint, debug TLS or a certificate error, send cookies, multipart form upload, HTTP status in a script, curlrc.
metadata:
  version: "1.0.0"
  tool-version: "8.5.0"
  generated: "2026-12-09"
  generator: "skillterm 0.1.0"
  argument-hint: "[options...] <url>"
  tags:
    - networking
    - http
    - cli
---

# curl

curl transfers data from or to a server using URLs. It is powered by libcurl and supports DICT, FILE, FTP(S), GOPHER(S), HTTP(S), IMAP(S), LDAP(S), MQTT, POP3(S), RTMP(S), RTSP, SCP, SFTP, SMB(S), SMTP(S), TELNET, TFTP, WS and WSS. Your build may not support every protocol.

## Key Concepts

- **Syntax:** `curl [options / URLs]`. Options and URLs can be mixed in any order. Anything that is not an option or an option argument is treated as a URL.
- **No scheme:** curl guesses the protocol. It defaults to HTTP, but a host starting with `ftp.` becomes FTP. **Always write `https://`** explicitly.
- **Output:** the response body goes to **stdout** unless you use `-o`/`-O`. curl does not parse or decode content unless you ask it to, for example with `--compressed`.
- **Multiple URLs** are fetched sequentially, or in parallel with `-Z`/`--parallel`. Connections are reused only within one invocation.
- **Short flags combine:** `-OLv` is the same as `-O -L -v`. Long flags need a space before their value: `--data value`.
- **Boolean flags** can be turned off with `--no-<option>`, for example `--no-fail`.
- **`.curlrc` is read automatically.** Pass `-q` as the very first argument to ignore it in reproducible scripts.

## Quick Start

```bash
curl --version                                     # version, protocols, features
curl https://example.com                           # GET, body to stdout
curl -sS -f -o page.html https://example.com       # script-safe download
curl -h category                                   # help categories (curl --help all for every option)
```

## Common Operations

### Downloading

```bash
# Save to a chosen filename
curl -o out.html https://example.com/

# Save using the remote file name
curl -O https://example.com/file.tar.gz

# Save into a directory, creating it if needed
curl --create-dirs -o downloads/sub/file.bin https://example.com/file.bin
curl --output-dir downloads --create-dirs -O https://example.com/file.bin

# Follow redirects (-L) and save with the remote name
curl -L -O https://example.com/latest.zip

# Resume an interrupted download (auto-detect the offset)
curl -C - -O https://example.com/big.iso

# Progress bar instead of the meter
curl -# -O https://example.com/big.iso
```

With multiple URLs you need one `-o`/`-O` **per URL**:

```bash
curl -o a.html https://example.com/a -o b.html https://example.com/b
```

### Inspecting Responses and Debugging

```bash
curl -i https://example.com                 # response headers + body
curl -I https://example.com                 # headers only (HEAD request)
curl -D headers.txt -o body.html https://example.com   # headers to a file, body to another
curl -v https://example.com                 # full request/response conversation (stderr)
curl --trace-ascii trace.txt --trace-time https://example.com   # wire-level trace
```

### Sending Data (POST)

```bash
# URL-encoded form (Content-Type: application/x-www-form-urlencoded)
curl -d "name=curl" -d "tool=cmdline" https://example.com/form   # sent as name=curl&tool=cmdline

# Let curl URL-encode the values
curl --data-urlencode "q=hello world & more" https://example.com/search

# JSON body inline: set Content-Type yourself and single-quote the body
curl -H "Content-Type: application/json" \
     -d '{"name":"curl","tags":["cli"]}' https://example.com/api/items

# JSON or binary body from a file: preserves newlines exactly
curl -H "Content-Type: application/json" --data-binary @payload.json https://example.com/api

# Body from stdin
echo '{"a":1}' | curl -H "Content-Type: application/json" --data-binary @- https://example.com/api

# Literal data starting with @ (no file read)
curl --data-raw "@handle says hi" https://example.com/
```

### Multipart Form Uploads (`-F`)

```bash
curl -F profile=@portrait.jpg https://example.com/upload          # file upload
curl -F name=John -F shoesize=11 https://example.com/             # text fields
curl -F "story=<essay.txt" https://example.com/                   # text field read from a file
curl -F "web=@index.html;type=text/html" https://example.com/     # set the part's Content-Type
curl -F "file=@localfile;filename=nameinpost" https://example.com/ # override the filename sent
curl --form-string "note=@not-a-file" https://example.com/        # literal value, no @/< magic
```

- `@` attaches the file as a file upload.
- `<` puts the file's contents into a text field.

### Uploading Files (`-T`)

```bash
curl -T localfile https://example.com/dest/               # HTTP upload
curl -T localfile ftp://example.com/dir/                  # FTP upload
curl -T localfile --append ftp://example.com/log.txt      # append instead of overwrite (FTP/SFTP)
curl --create-file-mode 0640 -T localfile sftp://example.com/new
```

### Headers, User-Agent, Compression

```bash
curl -H "Accept: application/json" -H "X-Request-Id: 123" https://example.com/api
curl -A "mytool/1.0" https://example.com
curl --compressed https://example.com     # ask for compression and decompress automatically
```

### Authentication

```bash
curl -u name:password https://example.com              # Basic (the default)
curl -u name:password --digest https://example.com     # Digest
curl --anyauth -u name:password https://example.com    # let curl pick the most secure method
curl -u name https://example.com                       # prompts for the password, so it stays out of history and ps

# Bearer token from an env var, kept out of the argv (curl >= 8.3.0)
curl --variable %API_TOKEN \
     --expand-header "Authorization: Bearer {{API_TOKEN}}" \
     https://example.com/api

# AWS SigV4-signed request
curl --aws-sigv4 "aws:amz:us-east-2:es" --user "key:secret" https://example.com
```

### Cookies / Sessions

```bash
curl -c jar.txt https://example.com/login                    # save cookies (Netscape format)
curl -b jar.txt -c jar.txt https://example.com/account       # send and update the cookie jar
curl -b "session=abc; theme=dark" https://example.com        # send literal cookies (contains '=')
```

### Timeouts, Conditional Requests, Routing

```bash
curl --connect-timeout 5 -m 30 https://example.com          # connect limit + total time limit
curl --etag-save etag.txt -o data.json https://example.com/data.json
curl --etag-compare etag.txt -o data.json https://example.com/data.json   # If-None-Match
curl --connect-to example.com:443:10.0.0.5:443 https://example.com        # hit a specific backend, keep SNI/Host
curl --doh-url https://doh.example https://example.com                    # resolve via DNS-over-HTTPS
```

### TLS

```bash
curl --cacert ca.pem https://internal.example        # trust a private CA (PEM)
curl --capath /etc/ssl/mycerts https://internal.example
curl --cert client.pem --key client.key https://mtls.example   # client certificate (mTLS)
curl --cert-type P12 --cert client.p12:password https://mtls.example
curl --cert-status https://example.com               # require OCSP stapling
```

`-k`/`--insecure` disables verification. Use it only for throwaway local testing and never in scripts. Fix trust with `--cacert` instead.

### Multiple URLs, Globbing, Parallel

```bash
curl -O "https://example.com/file[1-10].txt"               # ranges (quote it!)
curl -O "https://example.com/img[001-100].png"             # zero-padded
curl -O "https://example.com/file[1-100:10].txt"           # step
curl "https://site.{one,two,three}.com"                    # lists
curl -Z -O "https://example.com/part[1-20].bin"            # parallel transfers
curl -g "http://[::1]:8080/"                               # disable globbing (literal [] {})
```

## Scripting: Exit Codes and Errors

By default curl **exits 0 on HTTP 404/500** because the transfer itself succeeded. For scripts:

```bash
# Fail on HTTP >= 400 (exit 22) with no body output, quiet but still show errors
curl -sS -f -o out.json https://example.com/api || echo "failed: $?"

# Fail on HTTP >= 400 (exit 22) but KEEP the error body (for logging)
curl -sS --fail-with-body https://example.com/api

# Many URLs: stop at the first failure instead of reporting only the last URL's result
curl --fail-early -f -O https://a.example/x -O https://b.example/y
```

- `-f` and `--fail-with-body` are mutually exclusive.
- `-f` "is not fail-safe". Some failures, especially 401/407 during authentication, can slip through.
- `-s` alone also hides error messages. Pair it with `-S` (`--show-error`).
- Reproducible scripts: `curl -q ...`, where `-q` must be the **first** argument, so a user `.curlrc` cannot change behaviour.

## Key Pitfalls

1. **`-d @file` strips newlines and carriage returns.** Use `--data-binary @file` for JSON, XML or any file content.
2. **`-d` treats a leading `@` as a filename.** Use `--data-raw` for literal values.
3. **Multiple `-d` are joined with `&`.** Use them for forms only, not to split a JSON body.
4. **`-d` sets `Content-Type: application/x-www-form-urlencoded`.** For JSON, add `-H "Content-Type: application/json"`.
5. **`-d` is mutually exclusive with `-F`, `-I` and `-T`.** Pick one body style.
6. **Quote URLs.** Unquoted `?`, `&`, `*`, `[]` and `{}` are mangled by the shell. Use `-g` if the URL contains literal brackets.
7. **`--data-urlencode name=value`:** only the value is encoded. The name must already be URL-encoded.
8. **`-F` value starting with `@` or `<`** reads a file. Use `--form-string` for user-supplied text. Filenames containing `,` or `;` must be double-quoted inside the argument.
9. **Cookie jar write failures are silent.** curl does not fail if `-c` cannot write, and only `-v` shows a warning.
10. **`-b` without `=` is a filename,** not a cookie value.
11. **`-E cert:password`:** escape literal `:` in the path as `\:` and `\` as `\\`.
12. **Credentials in argv** (`-u user:pass`, `-H "Authorization: ..."`) are visible in `ps` and shell history. Prefer a password prompt (`-u name`), a `-K` config file, or `--variable %ENV` with `--expand-*`.
13. **`--connect-to` does not change SNI or certificate checks.** The certificate must still match the URL host.
14. **Progress meter on POST/PUT** only shows when output is redirected (`-o` or `>`).
15. **`-:`/`--next` resets options** except the global ones (`-v`, `-Z`, `--fail-early`, `-S`, `-#`, `--trace*`, `--stderr`, `--rate`, `--libcurl`, `--parallel-immediate`, `--styled-output`).

## Environment Variables and Files

| Item | Purpose |
|------|---------|
| `CURL_CA_BUNDLE` | Path to the CA bundle. Overridden by `--cacert`. |
| `CURL_HOME` | `$CURL_HOME/.curlrc` is checked first for the default config. |
| `XDG_CONFIG_HOME` | `$XDG_CONFIG_HOME/curlrc` is checked second (7.73.0+). |
| `HOME` | `$HOME/.curlrc` is checked third. |
| `.curlrc` | Default config file, read unless `-q` is the first argument. |

## Reference Files

- [Options reference](references/options.md): all documented options grouped by area.
- [Examples and workflows](references/examples.md): API calls, sessions, FTP/SFTP, mTLS, batch downloads and CI checks.
- [Config files and variables](references/config-and-variables.md): `-K`/`.curlrc` syntax, `--variable` and `--expand-*`, and keeping secrets out of argv.
- [Troubleshooting](references/troubleshooting.md): common failures and fixes.

For options not covered here, run `curl --help all` or `man curl` on the target machine; the online manual is at https://curl.se/docs/manpage.html.
