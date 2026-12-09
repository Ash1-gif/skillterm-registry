# curl Examples and Workflows

All URLs are quoted to protect `?`, `&`, `[]` and `{}` from the shell.

## REST API Calls

```bash
# GET JSON, fail on HTTP errors, quiet with errors shown
curl -sS -f -H "Accept: application/json" "https://api.example.com/v1/items?limit=10"

# POST JSON from a file
curl -sS --fail-with-body \
  -H "Content-Type: application/json" \
  --data-binary @new-item.json \
  "https://api.example.com/v1/items"

# POST JSON built from a variable with safe JSON quoting (curl >= 8.3.0)
curl -sS --variable name="O'Brien \"quoted\"" \
  --expand-data '{"name": {{name:json}}}' \
  -H "Content-Type: application/json" \
  "https://api.example.com/v1/users"

# Search with a URL-encoded query, sent as POST form data
curl -sS --data-urlencode "q=café & crème" "https://example.com/search"

# Save the response headers and body separately for inspection
curl -sS -D resp-headers.txt -o resp-body.json "https://api.example.com/v1/items"
```

## Token Auth Without Leaking the Token into argv

```bash
export API_TOKEN=...   # set by your secret manager or CI, never echoed
curl -sS -f --variable %API_TOKEN \
  --expand-header "Authorization: Bearer {{API_TOKEN}}" \
  "https://api.example.com/v1/me"
```

The same approach works with a token stored in a file. Trim whitespace so a trailing newline is not sent:

```bash
curl -sS -f --variable %HOME \
  --expand-variable tok@{{HOME}}/.config/myapp/token \
  --expand-header "Authorization: Bearer {{tok:trim}}" \
  "https://api.example.com/v1/me"
```

## Login Session with Cookies

```bash
# 1. Log in and store the session cookie
curl -sS -c jar.txt -d "user=alice" -d "pass=secret" "https://example.com/login"

# 2. Use the session and keep the jar updated
curl -sS -b jar.txt -c jar.txt "https://example.com/account"

# Follow a redirect after login while recording the cookies set along the way
curl -sS -L -b jar.txt -c jar.txt "https://example.com/dashboard"
```

Add `-v` the first time to confirm the jar file was written. Write failures are silent otherwise.

## File Uploads

```bash
# Multipart: a file plus metadata fields
curl -sS -f \
  -F "file=@report.pdf;type=application/pdf" \
  -F "title=Q3 Report" \
  "https://example.com/upload"

# Filenames containing comma or semicolon need inner double quotes
curl -F "file=@\"local,file\";filename=\"name;in;post\"" "https://example.com/upload"

# Raw body upload
curl -sS -f -T artifact.tar.gz "https://example.com/artifacts/"

# Raw binary POST with the correct type
curl -sS -f -H "Content-Type: application/octet-stream" --data-binary @blob.bin "https://example.com/ingest"
```

## Downloads

```bash
# Robust download: follow redirects, fail on errors, resume if partial
curl -fL -C - -o tool.tar.gz "https://example.com/releases/tool.tar.gz"

# Batch download with globbing into a directory, 4 at a time... in parallel
curl -Z --output-dir imgs --create-dirs -O "https://example.com/img[001-050].jpg"

# Stop on the first failed file instead of masking it
curl --fail-early -f -O "https://example.com/a.txt" -O "https://example.com/b.txt"

# Only re-download when changed (ETag cache)
curl -sS --etag-compare etag.txt --etag-save etag.txt -o data.json "https://example.com/data.json"
```

## Health Checks / CI

```bash
#!/usr/bin/env bash
set -euo pipefail
# Fails the job on connect errors, timeouts, or HTTP >= 400 (exit 22)
curl -q -sS -f --connect-timeout 5 -m 20 "https://service.example.com/healthz" > /dev/null
echo "healthy"
```

```yaml
# GitHub Actions step
- name: Smoke test
  run: curl -q -sS --fail-with-body --connect-timeout 5 -m 30 "https://staging.example.com/healthz"
```

## Testing a Specific Backend / Pre-DNS Cutover

```bash
# Send example.com:443 traffic to 203.0.113.10:443. SNI, cert check and Host stay "example.com".
curl -v --connect-to example.com:443:203.0.113.10:443 "https://example.com/"

# Resolve through DNS-over-HTTPS
curl --doh-url "https://doh.example/dns-query" "https://example.com/"
```

## TLS and mTLS

```bash
# Private CA
curl --cacert ./corp-ca.pem "https://internal.corp.example/"

# Client cert and key (PEM)
curl --cert ./client.crt --key ./client.key "https://mtls.example/"

# PKCS#12 bundle with password
curl --cert-type P12 --cert ./client.p12:changeit "https://mtls.example/"

# Path containing a colon must be escaped
curl --cert 'C\:/certs/client.pem' "https://mtls.example/"
```

## FTP / SFTP

```bash
curl -u user -O "ftp://ftp.example.com/pub/file.zip"           # prompts for the password
curl -u user -T backup.tar "sftp://example.com/home/user/"     # SFTP upload
curl -u user -T line.log --append "ftp://example.com/logs/app.log"
curl --compressed-ssh -u user -O "sftp://example.com/big.csv"
```

## AWS SigV4 Signed Request

```bash
curl -sS --variable %AWS_ACCESS_KEY_ID --variable %AWS_SECRET_ACCESS_KEY \
  --aws-sigv4 "aws:amz:us-east-2:es" \
  --expand-user "{{AWS_ACCESS_KEY_ID}}:{{AWS_SECRET_ACCESS_KEY}}" \
  "https://search-domain.us-east-2.es.amazonaws.com/_cluster/health"
```

## Several Requests with Different Options in One Run (`--next`)

```bash
# GET the first URL, then POST to the second. -v (global) applies to both.
curl -v "https://example.com/a" --next -d "x=1" "https://example.com/b"
```
