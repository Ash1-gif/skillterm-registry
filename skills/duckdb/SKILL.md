---
name: duckdb
description: >-
  DuckDB CLI for local analytical SQL. Use when a user wants to inspect CSV,
  JSON or Parquet, combine file shards, convert formats, export machine-readable
  query results, or reuse a local analytical database. Triggers on: duckdb,
  query a CSV with SQL, query Parquet, JSON to SQL, CSV to Parquet.
metadata:
  version: "1.0.0"
  tool-version: "2.0.1"
  argument-hint: "[database-file] [-c SQL]"
  tags: [sql, data, cli]
---

# DuckDB CLI

The examples use the standalone `duckdb` executable, checked with DuckDB 2.0.1.
Run them from a working directory containing the input files; use fresh output
paths so a conversion or export does not replace an existing file.

## Pick a reader and inspect the shape

```sql
DESCRIBE SELECT * FROM read_csv('sales.csv', header = true);
SELECT * FROM read_csv('sales.csv', header = true) LIMIT 5;
SELECT * FROM read_json('events.json') LIMIT 5;
SELECT * FROM read_parquet('sales.parquet') LIMIT 5;
```

For compatible CSV shards, put the glob inside the SQL string; DuckDB expands
it. Reserve `union_by_name = true` for compatible data whose column order or
presence varies across files. If a glob includes an output file from a prior
run, narrow it before importing.

```sql
SELECT count(*) FROM read_csv('incoming/*.csv', header = true, union_by_name = true);
```

DuckDB is not a PostgreSQL server; use its readers and `COPY` rather than
psql commands such as `\copy`.

## Convert formats

```sql
COPY (SELECT * FROM read_csv('incoming/*.csv', header = true))
TO 'combined.parquet' (FORMAT PARQUET);

COPY (SELECT * FROM read_parquet('combined.parquet'))
TO 'combined.csv' (FORMAT CSV, HEADER true);
```

Use `COPY` for durable data exports. Choose the needed columns and filter early
when reading large files, especially Parquet; use a small `LIMIT` for inspecting
rows, not as a promise that an aggregation only reads that many rows.

## Script or keep a database

With no database path, a CLI invocation is in-memory. A database filename
makes tables and views persist across invocations. A persistent view over JSON
still reads the input file; use an absolute path if callers start the CLI from
different directories, or create a table to snapshot the data.

```sh
duckdb -no-agent -csv -header -c "SELECT count(*) AS rows FROM read_csv('sales.csv', header = true)"
duckdb -no-agent -json -c "SELECT customer, sum(amount) AS revenue FROM read_parquet('combined.parquet') GROUP BY customer ORDER BY revenue DESC, customer LIMIT 10"
duckdb -no-agent reports.duckdb -c "CREATE OR REPLACE VIEW events AS SELECT * FROM read_json('events.json')"
duckdb -no-agent reports.duckdb -c "SELECT * FROM events LIMIT 5"
```

In the interactive CLI or a file run by `.read`, dot commands go on their own
lines without a semicolon. For example, enter these in the CLI after putting
a SQL query in `report.sql`:

```text
.mode csv
.timer off
.read report.sql
```

The `-no-agent` flag keeps CLI agent mode from changing scripted output.
In JSON mode, a sum of integer input may appear as a quoted string because it
uses DuckDB's wider integer type. Do not assume all numeric SQL types serialize
the same way.
Use `.timer on` for interactive profiling; keep timing off during machine-readable
output and check the process exit code.

## Fix common problems

- **Wrong CSV type or lost leading zeroes:** inspect with `DESCRIBE`, then pin
  only the affected column rather than trusting a sample. For messy imports,
  stage columns as text and cast explicitly. Inspect rows that fail conversion;
  do not silently drop them.

  ```sql
  SELECT customer_id FROM read_csv('sales.csv', header = true, types = {'customer_id': 'VARCHAR'});
  ```
- **Quoting:** SQL strings and file paths use single quotes; double a literal
  apostrophe inside a SQL string. Double quotes delimit SQL identifiers such as
  `"Order Total"`. The shell must pass the whole argument after `-c` intact.
  For complex shell quoting, move the query into a SQL file.
- **Large scans:** select only the columns you need, filter before ordering or
  joining, and ensure there's free space for temporary files. Avoid sending
  large data sets to the terminal just to inspect them.
