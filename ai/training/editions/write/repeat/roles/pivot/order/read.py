"""Check a balanced subset of the composed orders with masked readings."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import groupby

from ai.training.editions.write.repeat.roles.pivot.inputs import AUTHORS, all_blocks
from ai.training.editions.write.repeat.roles.pivot.order.requests import (
    DATA,
    HERE,
    MODES,
    group,
)
from ai.training.editions.write.repeat.roles.twins.read import Packet, parse, salt

ROOT = DATA / "blind"
SAVED = HERE / "ballots.tsv"


def entries() -> list[Packet]:
    """Give both lengths and changed first words to readers in separate sessions."""
    cases = []
    for b in all_blocks():
        i = AUTHORS.index(b.key[:-2])
        n = int(b.key[-2:]) - 1
        if n // 4 == (i + n % 4) % 3:
            cases.append([item.p for m in MODES for item in group(b, m)[:2]])
    result = []
    for turn in "ab":
        ordered = sorted(cases, key=lambda c: salt("arrange" + turn + c[0].key))
        for i, values in enumerate(ordered):
            for j, p in enumerate(
                sorted(values, key=lambda t: salt("role" + turn + t.key))
            ):
                packet = turn + str((i + j) % 6)
                token = salt("prompt" + turn + p.key)[:12]
                result.append(Packet(packet, token, p.key, " ".join(p.source)))
    if len(result) != 288 or len({p.token for p in result}) != 288:
        raise ValueError("Wrong number of readings")
    result.sort()
    for _, lines in groupby(result, lambda p: p.file):
        if len({p.key[:-2] for p in lines}) != 24:
            raise ValueError("Repeated set in a session")
    return result


def prepare() -> None:
    """Write one masked modern sentence per line."""
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, items in groupby(entries(), lambda p: p.file):
        with (ROOT / f"{name}.txt").open("w", encoding="utf-8") as f:
            for p in items:
                print(p.token, p.source, sep="\t", file=f)


def gather() -> None:
    """Reassemble the masked ballots in order."""
    answers = {}
    for name, lines in groupby(entries(), lambda p: p.file):
        answers.update(parse(ROOT / f"{name}.votes", list(lines)))
    with SAVED.open("w", encoding="utf-8") as f:
        for token, v in answers.items():
            print(token, v, sep="\t", file=f)


def judgments() -> dict[str, list[str]]:
    """Keep two judgments for each chosen statement."""
    votes = {}
    rows = entries()
    parsed = parse(SAVED, rows)
    for p in rows:
        votes.setdefault(p.key, []).append(parsed[p.token])
    return votes


def report() -> None:
    """Summarize all three arrangements separately."""
    labels = judgments()
    print("mode", "role", "S", "O", "U", sep="\t")
    for m in MODES:
        for k, role in (("a", "S"), ("b", "O")):
            totals = Counter(
                v
                for w, ballots in labels.items()
                if w.endswith(m[0] + k)
                for v in ballots
            )
            print(m, role, *(totals[t] for t in "SOU"), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "gather", "report"])
    {"prepare": prepare, "gather": gather, "report": report}[
        parser.parse_args().action
    ]()
