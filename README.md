# PostgreSQL Column Diff

Compare two PostgreSQL databases before a migration. The script queries PostgreSQL's catalogs and reports columns found on only one side, plus differences in column type (including length or precision), the column-level `NOT NULL` flag, and stored default expressions.

## Run it

Requires Python 3 and the PostgreSQL command-line tools. Run it against isolated local restores. Set `PGHOST`, `PGPORT`, and `PGUSER` as needed, using your usual PostgreSQL authentication.

```sh
python3 compare_columns.py local_dev local_prod
```

The first argument is the development copy. The second is the production copy. Identical columns are omitted. Each changed column shows the development and production values in the order **type, NOT NULL, default expression**.

## Try it with fictional data

Run these commands on a disposable local PostgreSQL instance with unused database names.

```sh
createdb column_diff_demo_dev
createdb column_diff_demo_prod
psql -X -v ON_ERROR_STOP=1 -d column_diff_demo_dev -c \
  'CREATE TABLE reservations (id integer, expires_at timestamptz NOT NULL, state text DEFAULT $$open$$, reminder_at timestamptz);'
psql -X -v ON_ERROR_STOP=1 -d column_diff_demo_prod -c \
  'CREATE TABLE reservations (id integer, expires_at date, state text DEFAULT $$waiting$$);'
python3 compare_columns.py column_diff_demo_dev column_diff_demo_prod
```

The report flags the type and nullability changes to `expires_at`, the different default for `state`, and the development-only `reminder_at`.

## Scope

The script reads only catalog metadata for ordinary and partitioned tables in the `public` schema. It performs no writes and reads no application rows. Default expressions are compared textually. Review indexes, constraints, identities, generated columns, and data backfills separately. Treat the report as input to a migration review.
