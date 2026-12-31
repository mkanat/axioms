"""Check every published target independently against the raw release."""

from __future__ import annotations

from importlib import import_module

from ai.training.corpus.links.fetch import DEST, RAW, shards
from ai.training.corpus.links.plan import config


def audit() -> None:
    """Independently resolve the title directory and verify article licensing."""
    options = config() | {
        "threads": "2",
        "memory_limit": "3200MB",
        "temp_directory": str(DEST / "audit-titles"),
    }
    paths = [str(RAW / s.name) for s in shards()]
    with import_module("duckdb").connect(config=options) as db:
        licenses = db.execute(
            """SELECT license, count(*) FROM read_parquet(?) GROUP BY license""",
            [paths],
        ).fetchall()
        print("Article licenses", licenses, flush=True)
        if len(licenses) != 1 or licenses[0][0][0]["identifier"] != "CC-BY-SA-4.0":
            raise ValueError("Check per-article licenses")
        db.execute(
            """
            CREATE TEMP TABLE names AS
            WITH current_pages AS (
              SELECT DISTINCT ON (identifier) identifier, name
              FROM read_parquet(?, file_row_number=true, filename=true)
              ORDER BY identifier, version.identifier DESC,
                       regexp_extract(filename, '_([0-9]+)[.]parquet$', 1)::INT,
                       file_row_number
            )
            SELECT name, count(*) AS n, min(identifier) AS page
            FROM current_pages GROUP BY name
            """,
            [paths],
        )
        db.execute(
            """
            CREATE TEMP TABLE labels AS SELECT * FROM read_csv(?, delim='\\t', quote='',
                header=false, columns={'id':'BIGINT','source':'VARCHAR','status':'VARCHAR','title':'VARCHAR'})
            """,
            [str(DEST / "targets.tsv")],
        )
        row = db.execute(
            """
            SELECT count(*), min(id), max(id), count(DISTINCT id), count(DISTINCT title)
            FROM labels
            """
        ).fetchone()
        n, first, last, ids, titles = row
        if first != 1 or not n == last == ids == titles:
            raise ValueError("Nonunique or missing target keys")
        results = db.execute(
            """
            SELECT status, count(*),
                   count(*) FILTER (WHERE status IS DISTINCT FROM
                      CASE WHEN n IS NULL THEN 'unresolved' WHEN n=1 THEN 'exact' ELSE 'ambiguous' END
                    OR source IS DISTINCT FROM
                      CASE WHEN n=1 THEN page::VARCHAR ELSE '-' END
                    OR (coalesce(n,0)<>1 AND contains(title, ':')))
            FROM labels LEFT JOIN names ON title=name
            GROUP BY status ORDER BY status
            """
        ).fetchall()
        print("Target counts and discrepancies", results)
        if any(missing for _, _, missing in results):
            raise ValueError("Target title resolution mismatch")


if __name__ == "__main__":
    audit()
