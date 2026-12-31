"""Align identical visible positions before an opening mark and count the responses."""

from __future__ import annotations

import argparse
from importlib import import_module
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.collect import positions, shapes, sign
from ai.training.initials.discover import WORK
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from ai.training.initials.collect import Words

PROJECTIONS = WORK / "observations.tsv"
BACK = 8
LITERAL = ("one", "two", "three")
FAMILIES = ("simple", "revised", "shorter", "merged")
ENDMARK = "<paragraph-end>"


def omissions() -> set[str]:
    """Select spellings omitted more often than retained within a Collection."""
    result = set()
    with (WORK / "changes.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            w, a, b = line.split()
            if int(b) >= 10 and int(b) > int(a):
                result.add(w)
    return result


class Origins(NamedTuple):
    """Project the prior positions by case, by an inferred use, and literally."""

    simple: str
    revised: str
    one: str
    two: str
    three: str

    def columns(self) -> dict[str, str]:
        """Include comparison columns with position or case information removed."""
        return {
            "simple": self.simple,
            "revised": self.revised,
            "shorter": self.simple[-4:],
            "merged": self.simple.replace("U", "l"),
            "one": self.one,
            "two": self.two,
            "three": self.three,
        }


def project(prior: Words, skip: set[str]) -> Origins:
    """Retain the observed distance from the visible mark for every comparison."""
    prev = prior[-BACK:]
    letters = shapes(prev)[-BACK:]
    moved = "".join(
        "s" if x in skip and sign(x) != "." else sign(x) for x in prev
    ).rjust(BACK, "_")
    return Origins(
        letters,
        moved,
        prior[-1] if prior else "",
        " ".join(prior[-2:]),
        " ".join(prior[-3:]),
    )


def following(later: Words, width: int) -> str:
    """Stop at the requested position or after End, whichever comes first."""
    return " ".join((*later, ENDMARK)[:width])


def prepare() -> None:
    """Preserve every opportunity, including End, mixed case and other continuations."""
    skip = omissions()
    print(len(skip), "potentially omitted Masses", flush=True)
    n = 0
    with PROJECTIONS.open("w", encoding="utf-8") as f:
        for n, row in enumerate(examples("train"), 1):
            columns = project(row.prior, skip)
            w = row.answer()
            mask = positions(row.prior, w) if w else ""
            z = following(row.later, 1)
            pair = following(row.later, 2)
            f.write("\t".join((*columns, z, w, mask, pair)) + "\n")
            if n % 5_000_000 == 0:
                print(n, flush=True)
    print(n, "total", flush=True)


def aggregate() -> None:
    """Group identical columns. Choose by count and then lexicographic order."""
    db = import_module("duckdb")
    path = PROJECTIONS.as_posix()
    with db.connect(config={"threads": 4, "memory_limit": "6GiB"}) as cursor:
        cursor.execute("set temp_directory=?", [(WORK / "spill").as_posix()])
        cursor.execute(
            """
          CREATE TEMP TABLE observations AS
          SELECT coalesce(column0,'') AS simple, coalesce(column1,'') AS revised,
                 coalesce(column2,'') AS one, coalesce(column3,'') AS two,
                 coalesce(column4,'') AS three, column5 AS z, column6 AS w, column7 AS mask, column8 AS pair,
                 right(column0,4) AS shorter, replace(column0,'U','l') AS merged
          FROM read_csv(?,delim='\\t',quote='',escape='',header=false,
                        all_varchar=true, auto_detect=false,
                        columns={'column0':'VARCHAR','column1':'VARCHAR',
                                  'column2':'VARCHAR','column3':'VARCHAR',
                                  'column4':'VARCHAR','column5':'VARCHAR',
                                  'column6':'VARCHAR','column7':'VARCHAR','column8':'VARCHAR'})
        """,
            [path],
        )
        print(
            cursor.execute(
                "SELECT count(*),count(w),count(mask) FROM observations"
            ).fetchone(),
            flush=True,
        )
        for name in (*FAMILIES, *LITERAL):
            for response in ("z", "pair", "w", "mask"):
                target = WORK / f"{name}.{response}"
                cursor.execute(
                    """
                    COPY (
                        WITH selected AS (
                          SELECT COLUMNS($key) AS col, COLUMNS($response) AS outcome
                          FROM observations
                        ), terms AS (
                          SELECT col, outcome, count(*) AS n
                          FROM selected WHERE outcome IS NOT NULL GROUP BY 1,2
                        ), best AS (
                          SELECT col, sum(n) AS total, max(n) AS support,
                                 arg_min(outcome,(-n,outcome)) AS winner
                          FROM terms GROUP BY 1
                        )
                        SELECT * FROM best WHERE total>=$minimum
                        ORDER BY col
                    ) TO $target (FORMAT csv, DELIMITER '\\t', QUOTE '', ESCAPE '', HEADER false)
                """,
                    {
                        "key": f"^{name}$",
                        "response": f"^{response}$",
                        "minimum": 2 if name in LITERAL and response != "mask" else 1,
                        "target": target.as_posix(),
                    },
                )
                print(name, response, target.stat().st_size, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aggregate-only", action="store_true")
    if not parser.parse_args().aggregate_only:
        prepare()
    aggregate()
