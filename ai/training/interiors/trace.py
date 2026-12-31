"""Show both locations and four-word witnesses from a fixed prompt trial."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import key
from ai.training.completion.index import ROOT
from ai.training.interiors.display import full, ratings, trials
from ai.training.interiors.similar import Columns
from ai.training.interiors.study import METHODS

if TYPE_CHECKING:
    from ai.training.completion.index import Index


def witness(table: Index, words: list[int]) -> int | None:
    """Find a whole supplied Collection in one row."""
    for end in table.witnesses(words, 3):
        begin = end + 1 - len(words)
        if begin >= 0 and list(table.text[begin : end + 1]) == words:
            return begin
    return None


def inspect(i: int, method: str) -> None:
    """Trace an ending back to the unedited continuation and replacement."""
    w = Writer.open()
    t = w.table
    p, rows = trials()[i]
    if method not in rows:
        print(p, "no answer")
        return
    o = rows[method]
    books = (ROOT / "pg19" / "books.tsv").read_text(encoding="utf-8")
    ids = [s.split()[1] for s in books.splitlines() if s.startswith("train\t")]

    def view(a: int, b: int) -> str:
        start, stop = t.starts[t.row(a) : t.row(a) + 2]
        words = " ".join(
            t.words[x] for x in t.text[max(start, a - 5) : min(stop - 1, b + 5)]
        )
        return f"{ids[w.book(a)]} at {a}  {words}"

    text = full(p, o)
    tail = t.encode(o.body.split()[:-1])
    print(text, ratings("fluency")[key(text)])
    print("source", view(o.first, o.first + 1 + len(tail)))
    if o.swap < 0:
        return
    print("cue", view(o.cue, o.cue + 1))
    print("change", view(o.swap, o.swap + o.length))
    cols = Columns()
    for j in range(o.start, o.start + o.length):
        x, y = t.text[o.first + 1 + j], tail[j]
        print(t.words[x], t.words[y], cols.agree(x, y))
    for j in range(len(tail) - 3):
        seq = tail[j : j + 4]
        at = witness(t, seq)
        print(
            " ".join(t.words[x] for x in seq),
            ids[w.book(at)] if at is not None else "absent",
            at,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=int, choices=range(80))
    parser.add_argument("--method", choices=METHODS, default="both")
    args = parser.parse_args()
    inspect(args.index, args.method)
