"""Confirm literal novelty against the sequential training text without any position lists."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.recurrence.ledger import clean, load, numbers, records
from ai.training.recurrence.reopen.chain import NAMES, OUT
from ai.training.recurrence.reopen.prior import cases, pieces
from ai.training.recurrence.reopen.report import HERE
from ai.training.recurrence.reopen.verify import INDEX
from ai.training.recurrence.structure.absence import compile_check, queries

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq


def search(
    exe: Path, folder: Path, words: list[str], wanted: set[Seq], size: tuple[int, int]
) -> set[Seq]:
    """Require exact agreement and a complete pass through this token stream."""
    file = exe.with_name("requests")
    items = queries(folder, words, {k: set() for k in wanted}, file)
    report = subprocess.check_output(
        [exe, file, folder / "text"], text=True
    ).splitlines()
    if numbers(report.pop()) != (len(items), *size, len(report)):
        raise ValueError("Incomplete training scan")
    found = {items[numbers(s)[0]] for s in report}
    print(folder, len(items), len(found), flush=True)
    return found


def run(split: str) -> None:
    """Compare each absence and the nested totals with the frozen study."""
    v = load(split)
    calls = list(cases(v, split))
    keys = {t.words for t in calls}
    keys.update(piece for t in calls for piece in pieces(t.words))
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        exe = Path(tmp) / "scan"
        compile_check(exe)
        leads = search(exe, INDEX, v.words, keys, (6249159, 310334614))
        full: set[Seq] = set()
        for p in shards():
            full.update(
                search(
                    exe, p.directory, v.words, keys - full, (p.stop - p.first, p.tokens)
                )
            )
    if leads - full:
        raise ValueError("A lead was missing from the article text")
    with (OUT / f"{split}.new_replies").open(encoding="ascii") as log:
        for t in calls:
            if t.words not in full and not t.visible:
                panel, *parts = next(log).split()
                if panel != t.panel or tuple(map(int, parts)) != (
                    t.row,
                    t.cut,
                    len(t.words),
                    int(t.exact),
                    *t.arms,
                ):
                    raise ValueError("Different novel response")
        if next(log, None):
            raise ValueError("A novel response was recovered")
    clear = clean(split)
    for row in records(HERE / f"{split}.prior.tsv"):
        i = NAMES.index(row["writer"])
        k = int(row["k"])
        panel = row["panel"]
        group = [
            t
            for t in calls
            if i in t.arms
            and len(t.words) == k
            and (
                t.panel == panel
                or (panel == "clear" and t.panel == "exact" and t.row in clear)
            )
        ]
        values = (
            sum(t.words in leads for t in group),
            sum(t.words in full for t in group),
            sum(
                all(p in full for p in pieces(t.words))
                for t in group
                if t.words not in full and not t.visible
            ),
        )
        if values != (
            int(row["lead"]),
            int(row["paragraph"]),
            int(row["new_seen_blocks"]),
        ):
            raise ValueError("Disagreement on earlier occurrences")
    print(
        len(keys),
        "distinct sequences",
        len(leads),
        "in leads",
        len(full),
        "in articles",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
