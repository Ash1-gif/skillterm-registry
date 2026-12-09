# curl Troubleshooting

## Quick Diagnostics

```bash
curl --version                                   # version, TLS backend, protocols, features
curl -v "https://example.com" -o /dev/null       # DNS, connect, TLS and headers on stderr
curl --trace-ascii - --trace-time "https://example.com" -o /dev/null   # full wire dump
curl -q -v "https://example.com"                 # same request, ignoring ~/.curlrc
```

## Common Issues

### Script reports success but the server returned 404/500
**Cause:** curl exits 0 whenever the transfer completes, whatever the HTTP status.
**Fix:** Add `-f` (exit 22, no body) or `--fail-with-body` (exit 22, body kept). With several URLs, also add `--fail-early`. Note that `-f` may not catch 401/407 during authentication negotiation.

### JSON body arrives mangled or as one line
**Cause:** `-d @file.json` strips CR/LF characters, and `-d` sends a form Content-Type.
**Fix:** Use `--data-binary @file.json -H "Content-Type: application/json"`.

### Data beginning with `@` tried to read a file
**Fix:** Use `--data-raw` instead of `-d`, or `--form-string` instead of `-F`.

### Two `-d` values got joined with `&`
**Cause:** This is the defined behaviour for multiple `-d`, `--data-binary` or `--data-urlencode` options.
**Fix:** Send a single body, preferably from a file.

### "mutually exclusive" option errors
`-d` cannot be combined with `-F`, `-I` or `-T`. `-f` cannot be combined with `--fail-with-body`. `--digest` cannot be combined with `--basic`, `--ntlm` or `--negotiate`.

### URL with `?`, `&`, `[`, `{` behaves strangely
**Cause:** The shell interprets the characters, or curl globbing does.
**Fix:** Quote the URL in double or single quotes. Add `-g` when brackets must be sent literally, as in IPv6 literals. Give an IPv6 zone id as `%25`, for example `"http://[fe80::3%25eth0]/"`.

### No progress meter shown
curl hides the meter when the body goes to the terminal, and for POST/PUT unless output is redirected. Use `-o file` or `>`. Use `-#` for a progress bar.

### `-s` hides why it failed
Use `-sS`.

### Certificate verification errors
- Private or internal CA: `--cacert ca.pem` or `--capath dir`, or set `CURL_CA_BUNDLE`.
- Check whether an environment variable or `.curlrc` points at a wrong bundle. Run with `-q -v`.
- With `--connect-to`, the certificate is checked against the **URL host**, not the target host.
- Do not "fix" errors with `-k`. It removes all protection against man-in-the-middle attacks.

### Client certificate not accepted / password prompt appears
- `-E file` expects the certificate and key concatenated. Otherwise pass the key separately with `--key`.
- Give the password as `-E file:password`, and escape `:` in paths as `\:`.
- For PKCS#12 use `--cert-type P12`. Secure Transport and Schannel default to P12.

### Cookies not persisted
`-c` write failures are silent. Run with `-v` to see the warning, and check the directory permissions. Remember that `-b` only reads and `-c` only writes, so use both. A Set-Cookie-style file without a domain never matches; use Netscape format.

### Unexpected options applied
A `.curlrc` in `$CURL_HOME`, `$XDG_CONFIG_HOME` or `$HOME` is read automatically, even with `-K`. Start the command with `-q`.

### Hangs forever
Add `--connect-timeout <s>` for the connect phase and `-m <s>` for the total time. Decimal values use `.` as the separator.

### Unsupported protocol / option not recognized
Your build may lack the protocol or feature: check `curl --version`. DNS options such as `--dns-servers` need c-ares. `--variable` and `--expand-*` need curl 8.3.0 or later.

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Transfer completed. The HTTP status may still be an error unless `-f` is used. |
| `22` | HTTP status >= 400 with `-f` or `--fail-with-body`. |

For the full list of exit codes, see `man curl` ("EXIT CODES") on the target machine.

## Getting Help

- `curl --help category` and `curl --help all`
- Online manual: https://curl.se/docs/manpage.html
- Latest version info: `curl https://curl.se/info`
