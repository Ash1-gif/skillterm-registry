# curl Options Reference (8.5.0)

These options come from the curl 8.5.0 man page and `--help`. Run `curl --help all` for the complete list on your build.

Conventions:
- A short option and its value may be separated by a space (recommended) or written together.
- A long option needs a space before its value.
- Booleans can be turned off with `--no-<name>`.
- Unless noted otherwise, giving a value option twice means **the last value wins**.

## Global Options

These keep their values across `-:`/`--next`:

`--fail-early`, `--libcurl`, `--parallel-immediate`, `-Z/--parallel`, `-#/--progress-bar`, `--rate`, `-S/--show-error`, `--stderr`, `--styled-output`, `--trace-ascii`, `--trace-config`, `--trace-ids`, `--trace-time`, `--trace`, `-v/--verbose`.

## General / Help

| Option | Short | Description |
|--------|-------|-------------|
| `--help <category>` | `-h` | Help for a category. Use `--help category` to list categories and `--help all` to show everything. |
| `--version` | `-V` | Show the version and quit. |
| `--verbose` | `-v` | Make the operation more talkative. Global. |
| `--silent` | `-s` | Silent mode: no progress meter and no error messages. |
| `--show-error` | `-S` | Show errors even with `-s`. Global. |
| `--progress-bar` | `-#` | Show a progress bar instead of the meter. Global. |
| `--config <file>` | `-K` | Read arguments from a file. `-` means stdin. Can be repeated. |
| `--disable` | `-q` | Do not read `.curlrc`. Must be the **first** argument. |
| `--next` | `-:` | Reset non-global options for the following URLs. |
| `--globoff` | `-g` | Disable `[]`/`{}` URL globbing. |
| `--parallel` | `-Z` | Do transfers in parallel. Global. |
| `--fail-early` | | Exit on the first transfer error. Global. Does not imply `-f`. |
| `--variable name=content` / `name@file` / `%ENV[=default]` | | Set a variable (8.3.0+). |
| `--expand-<option>` | | Expand `{{var}}` (and `{{var:func}}`) in that option's argument (8.3.0+). |

## Output

| Option | Short | Description |
|--------|-------|-------------|
| `--output <file>` | `-o` | Write to a file instead of stdout. Use one per URL. |
| `--remote-name` | `-O` | Write to a file named after the remote file. |
| `--output-dir <dir>` | | Directory for `-o`/`-O` output. |
| `--create-dirs` | | Create the local directories needed by `-o` (mode 0750). |
| `--include` | `-i` | Include response headers in the output. |
| `--dump-header <file>` | `-D` | Write the received headers to a file. With FTP, server responses are written. Creates an empty file if there are no headers. |
| `--fail` | `-f` | On HTTP >= 400: no output, exit 22. Not fail-safe for 401/407. |
| `--fail-with-body` | | On HTTP >= 400: keep the body, exit 22 (7.76.0+). Mutually exclusive with `-f`. |
| `--compressed` | | Request a compressed response and decompress it. Saved headers are left unchanged. |
| `--etag-save <file>` | | Save the response ETag. Creates an empty file if there is none (7.68.0+). |
| `--etag-compare <file>` | | Send `If-None-Match` with the ETag stored in the file (7.68.0+). |
| `--continue-at <offset>` | `-C` | Resume at a byte offset. `-C -` detects the offset automatically. |

## Request Data (HTTP)

| Option | Short | Description |
|--------|-------|-------------|
| `--data <data>` | `-d` | POST as `application/x-www-form-urlencoded`. `@file` reads a file **with CR/LF stripped**, and `@-` reads stdin. Multiple uses are joined with `&`. Mutually exclusive with `-F`, `-I` and `-T`. |
| `--data-ascii <data>` | | Alias for `-d`. |
| `--data-binary <data>` | | POST exactly as given. `@file` keeps newlines. |
| `--data-raw <data>` | | Like `-d`, but `@` is not special. |
| `--data-urlencode <data>` | | URL-encode the data. Forms: `content`, `=content`, `name=content`, `@file`, `name@file`. |
| `--form <name=content>` | `-F` | multipart/form-data. `@file` sends a file upload and `<file>` fills a text field from a file. Part modifiers `;type=` and `;filename=` are available. `-` means stdin. |
| `--form-string <name=string>` | | Like `-F`, but the value is literal (`@`, `<` and `;type=` are not special). |
| `--form-escape` | | Backslash-escape multipart field and file names instead of percent-encoding (7.81.0+). |
| `--upload-file <file>` | `-T` | Transfer a local file to the destination. |
| `--header <header>` | `-H` | Add a custom request header, for example `-H "Content-Type: application/json"`. |
| `--user-agent <name>` | `-A` | Set the User-Agent. |
| `--expect100-timeout <s>` | | Time to wait for a `100-continue` response (default 1s, decimals allowed). |

## Authentication

| Option | Short | Description |
|--------|-------|-------------|
| `--user <user:password>` | `-u` | Server credentials. With `-u name` only, curl prompts for the password. |
| `--basic` | | HTTP Basic. This is the default and is only useful to override another method. |
| `--digest` | | HTTP Digest. Mutually exclusive with `--basic`, `--ntlm` and `--negotiate`. |
| `--anyauth` | | Probe and use the most secure method. May need an extra round trip, so avoid it with stdin uploads. |
| `--aws-sigv4 <provider1[:provider2[:region[:service]]]>` | | AWS V4 signing. Use it with `-u key:secret` (7.75.0+). |
| `--delegation <none\|policy\|always>` | | GSS/Kerberos credential delegation. |
| `--disallow-username-in-url` | | Exit if the URL contains a username (7.61.0+). |

## Cookies

| Option | Short | Description |
|--------|-------|-------------|
| `--cookie <data\|filename>` | `-b` | Send cookies `"N1=V1; N2=V2"`. Without `=`, the argument is a file to read (Netscape or Set-Cookie format). `-` means stdin. Enables the cookie engine. |
| `--cookie-jar <file>` | `-c` | Write all cookies at the end of the run. `-` means stdout. A failed write does **not** produce an error. |

## Connection / Network

| Option | Short | Description |
|--------|-------|-------------|
| `--connect-timeout <s>` | | Limit on the connect phase (DNS, TCP, TLS/QUIC). Decimals allowed; use `.` as the separator. |
| `--connect-to <H1:P1:H2:P2>` | | Connect to H2:P2 for requests to H1:P1. SNI, certificate checks and Host are unchanged. Empty fields mean any host/port or the original host/port. |
| `--abstract-unix-socket <path>` | | Connect through an abstract Unix socket. Omit the leading `@` (7.53.0+). |
| `--alt-svc <file>` | | Enable the Alt-Svc cache file. `""` keeps it in memory only (7.64.1+). |
| `--dns-servers <ip[:port],...>` | | Custom DNS servers (requires c-ares). |
| `--dns-interface <if>` | | Interface used for DNS (c-ares). |
| `--dns-ipv4-addr <ip>` / `--dns-ipv6-addr <ip>` | | Source address for DNS (c-ares). |
| `--doh-url <URL>` | | DNS-over-HTTPS resolver. Must be HTTPS (7.62.0+). |
| `--doh-insecure` / `--doh-cert-status` | | DoH equivalents of `-k` and `--cert-status`. |

## TLS

| Option | Short | Description |
|--------|-------|-------------|
| `--cacert <file>` | | CA bundle (PEM) used to verify the peer. Overrides `CURL_CA_BUNDLE`. |
| `--capath <dir>` | | CA directory (PEM; must be c_rehash'ed with OpenSSL). Separate multiple paths with `:`. |
| `--ca-native` | | Use the OS CA store (Windows+OpenSSL, wolfSSL) (8.2.0+). |
| `--cert <cert[:password]>` | `-E` | Client certificate. Escape `:` as `\:` and `\` as `\\`. Accepts a `pkcs11:` URI. |
| `--cert-type <PEM\|DER\|ENG\|P12>` | | Client certificate type. |
| `--cert-status` | | Require a valid stapled OCSP response (OpenSSL and GnuTLS only). |
| `--ciphers <list>` | | Cipher list. See https://curl.se/docs/ssl-ciphers.html |
| `--curves <list>` | | EC curves, for example `X25519:P-521` (7.73.0+). |
| `--crlfile <file>` | | PEM Certificate Revocation List. |
| `--engine <name>` | | OpenSSL engine. `--engine list` shows the available engines. |
| `--false-start` | | TLS false start (Secure Transport only). |
| `--insecure` | `-k` | Skip certificate verification. Unsafe. |

Also referenced, with details in the full manual: `--key`, `--key-type`, `--pinnedpubkey`, `--tlsv1.3`, `--tls13-ciphers`.

## FTP / SFTP / SCP / Other Protocols

| Option | Short | Description |
|--------|-------|-------------|
| `--append` | `-a` | Append when uploading (FTP/SFTP). Ignored by some SFTP servers, including OpenSSH. |
| `--create-file-mode <octal>` | | Mode for files created remotely (SFTP, SCP, FILE). Default 0644. |
| `--compressed-ssh` | | Request SSH compression (SCP/SFTP). |
| `--crlf` | | Convert LF to CRLF on upload (FTP/SMTP). |
| `--disable-epsv` | | Do not use EPSV for passive FTP. |
| `--disable-eprt` | | Do not use EPRT/LPRT for active FTP. |

## Debugging Options (Global)

`-v`, `--trace <file>`, `--trace-ascii <file>`, `--trace-time`, `--trace-ids`, `--trace-config`, `--stderr`. Use `--trace-ascii` for a readable full dump.
