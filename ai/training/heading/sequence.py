"""Use each proposed line as the next origin and inspect repetition of full orders."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import (
    DIRECT,
    END,
    LATER,
    LINE,
    ORDINAL,
    Opening,
    Writer,
    best,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.writer import Words


def chain(w: Writer, q: Opening, method: str) -> Words:
    """Write up to three headings without receiving any words from the body."""
    previous = q
    guesses = []
    for j in range(3):
        x = w.direct(previous)
        if method == "linked":
            answer = x.choose(LINE).code
        elif method == "prior":
            answer = best(x.base, LINE).code
        elif method == "ordinal":
            pos = w.align(ORDINAL, j) if j else x
            answer = best(pos.base, LINE).code
        elif method == "lead":
            pool = w.align(DIRECT, LATER, q.cues) if j else x
            answer = pool.choose(LINE).code
        elif method == "end":
            action = x.compete()
            if action.code == END:
                break
            answer = action.code
        else:
            raise ValueError("Unknown approach")
        guesses.append(w.heads[answer])
        previous = Opening(q.lead, q.cues, answer, j + 1)
    return tuple(guesses)


def training() -> Iterator[tuple[list[str], list[str]]]:
    """Return ordered short lines and first three tokens after each, by page."""
    with (WORK / "pairs.tsv").open(encoding="utf-8") as f:
        for row in f:
            fields = row.rstrip("\n").split("\t")
            yield fields[3::3], [" ".join(x.split()[:3]) for x in fields[4::3]]


def score(positions: Counter[str], guesses: dict[str, Words], actual: Words) -> None:
    """Count every whole order and then the final position alone."""
    positions["pages"] += 1
    for n in (1, 2, 3):
        if len(actual) < n:
            continue
        positions[f"at{n}"] += 1
        for k, seq in guesses.items():
            positions[k + str(n)] += seq[:n] == actual[:n]
            positions[k + "_last_" + str(n)] += seq[n - 1 : n] == actual[n - 1 : n]


def study(w: Writer, split: str) -> None:
    """Require exact recovery of every line in an order, including repeated ones."""
    positions: Counter[str] = Counter()
    successful: Counter[Words] = Counter()
    proposals: Counter[Words] = Counter()
    openings: Counter[tuple[str, str]] = Counter()
    full_pairs: Counter[tuple[str, str]] = Counter()
    methods = ("ordinal", "lead", "prior", "linked", "end")
    for _, group in groupby(records(w, split), key=lambda r: r[0].page):
        page = list(group)
        given = page[0][0].prompt
        if given.depth:
            raise ValueError("Missing lead")
        guesses = {m: chain(w, given, m) for m in methods}
        guesses["known"] = tuple(record["linked"] for _, record in page[:3])
        if guesses["linked"][0] != guesses["known"][0]:
            raise ValueError("Opening mismatch")
        actual = tuple(t.outcome.line for t, _ in page[:-1])
        score(positions, guesses, actual)
        seq = guesses["linked"]
        proposals[seq] += 1
        if seq == actual[:3]:
            successful[seq] += 1
        for t, g in page[:-1]:
            h, b = t.outcome.line, " ".join(t.outcome.after[:3])
            if (g["linked"], g["new_triple"]) == (h, b):
                openings[(h, b)] += 1
            if (g["moved_head"], g["moved_rest"]) == (h, b):
                full_pairs[(h, b)] += 1
    print("sequences", dict(positions), flush=True)
    candidate = set(proposals)
    pairs = set(openings) | set(full_pairs)
    words = {b.casefold() for _, b in pairs}
    for pattern, contents in training():
        for i, (h, b) in enumerate(zip(pattern, contents, strict=True)):
            words.discard(b.casefold())
            pairs.discard((h, b))
            if i >= 2:
                candidate.discard(tuple(pattern[i - 2 : i + 1]))
    print("unseen three", sum(proposals[z] for z in candidate), len(candidate))
    print(
        "exact three",
        successful.total(),
        len(successful),
        sum(successful[z] for z in candidate),
    )
    print("common three", successful.most_common(6))
    for name, counts in (("new origin", openings), ("joint", full_pairs)):
        print(
            name,
            counts.total(),
            len(counts),
            "pair unseen",
            sum(counts[p] for p in pairs),
            "body unseen",
            sum(n for (_, b), n in counts.items() if b.casefold() in words),
        )
    (WORK / f"{split}.unseen").write_text(
        "".join(v + "\n" for v in sorted(words)), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    study(Writer(), parser.parse_args().split)
