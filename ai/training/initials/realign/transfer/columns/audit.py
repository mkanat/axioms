"""Verify a separate all-articles replay against the existing complete inventory."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import observed
from ai.training.initials.controls import marked
from ai.training.initials.discover import WORK as PARENT
from ai.training.initials.inventory import LITERAL, omissions
from ai.training.initials.realign.inverse import prefix
from ai.training.initials.realign.paths import Uses
from ai.training.initials.realign.transfer.columns.prepare import HERE, marks
from ai.training.initials.realign.transfer.columns.write import Columns, counts
from ai.training.initials.realign.writing import winners
from ai.training.initials.write import Choice, Lookup, Reading

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.write import Table


def prepare() -> None:
    """Rebuild all-page signs and counts solely for the audit."""
    end = Articles("train").rows[-1]
    (HERE / "audit.ends").write_text(f"{end}\t1\n", encoding="ascii")
    usage = Uses()
    for row in observed():
        if row.mask:
            usage.add(row.prior, row.mask)
    names = usage.markers()
    if names != omissions():
        raise ValueError("Changed all-page marking rule")
    (HERE / "audit.marks").write_text(
        "".join(w + "\n" for w in sorted(names)), encoding="utf-8"
    )
    entries: Rows = Counter()
    for row in observed():
        if row.mask:
            entries[("R" + marked(row.prior, names), row.mask)] += 1
            if prefix(row.prior[-1]):
                entries[("1" + row.prior[-1], row.mask)] += 1
    with (HERE / "audit.masks").open("w", encoding="utf-8") as out:
        for key, c in sorted(winners(entries).items()):
            out.write(f"{key}\t{c.total}\t{c.support}\t{c.text}\n")


def original(tag: str, field: str) -> Table:
    """Use only literal columns that can be queried by these visible spellings."""
    table = {}
    with (PARENT / f"{tag}.{field}").open(encoding="utf-8") as stream:
        for line in stream:
            key, data = line.split("\t", 1)
            if tag == "revised" or prefix(key.rsplit(" ", 1)[-1]):
                total, n, value = data.removesuffix("\n").split("\t")
                table[key] = Choice(int(total), int(n), value)
    return table


def verify_tables() -> Columns:
    """Check every applicable column, including support counts and winning text."""
    full = Columns(marks("audit"))
    for i, key, z, pair in counts("audit.tsv"):
        if i != 0:
            raise ValueError("Unexpected separate sources in pooled replay")
        full.add(key, z, pair)
    full.masks("audit")
    total = 0
    for (tag, field), table in full.lookup.tables.items():
        if tag in LITERAL or tag == "revised":
            if table != original(tag, field):
                raise ValueError(f"Changed {tag}.{field}")
            total += len(table)
            print(tag, field, len(table), "verified")
    print("all applicable columns", total)
    return full


def sampled() -> list[Words]:
    """Draw a fixed sample of actual prompts without touching their continuations."""
    answers = []
    with (HERE / "prompts.tsv").open(encoding="utf-8") as prompts:
        for i, line in enumerate(prompts):
            if i % 97 == 0:
                answers.append(tuple(line.split("\t")[3].split()))
    return answers


def compare(full: Columns) -> None:
    """Test the exact original Reading.open code against the independent writer."""
    prefixes = sampled()
    archive = Lookup.prepare(prefixes)
    for prior in prefixes:
        r = Reading(prior, archive)
        z = r.open("z")
        pair = r.open("pair")
        expected = (z["literal"], pair["literal"], z["prefer"], pair["prefer"])
        if expected != full.answer(prior)[:4]:
            raise ValueError("Changed original response")
    print("prompts", len(prefixes), "four outputs each verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    if parser.parse_args().prepare:
        prepare()
    else:
        compare(verify_tables())
