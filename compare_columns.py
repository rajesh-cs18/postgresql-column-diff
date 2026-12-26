import json
import subprocess
import sys

SQL = """
SELECT json_build_array(
    c.relname, a.attname,
    format_type(a.atttypid, a.atttypmod),
    a.attnotnull, pg_get_expr(d.adbin, d.adrelid)
)
FROM pg_attribute a
JOIN pg_class c ON c.oid = a.attrelid
LEFT JOIN pg_attrdef d
  ON d.adrelid = c.oid AND d.adnum = a.attnum
WHERE c.relnamespace = 'public'::regnamespace
  AND c.relkind IN ('r', 'p')
  AND a.attnum > 0 AND NOT a.attisdropped
"""

def columns(db):
    rows = subprocess.check_output(
        ["psql", "-XAt", "-d", db, "-c", SQL], text=True
    )
    return {(t, c): spec for t, c, *spec in
            map(json.loads, rows.splitlines())}

dev, prod = map(columns, sys.argv[1:])
for key in sorted(dev.keys() | prod.keys()):
    if key not in prod:
        print(key, "dev only")
    elif key not in dev:
        print(key, "prod only")
    elif dev[key] != prod[key]:
        print(key, "dev:", dev[key], "prod:", prod[key])
