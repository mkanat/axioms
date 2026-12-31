"""Select external questions from marked examples, keeping senses out of training."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, groupby, starmap
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import QUOTES
from ai.training.corpus.entries.coverage import SQL, Example
from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.pg19 import TOKEN
from ai.training.homographs.panel import ROOT, SIDES, names

if TYPE_CHECKING:
    from collections.abc import Iterable

TEMP = Path("tmp/symbols/allpairs/use_replication")
WIDTH = 8


class Item(NamedTuple):
    """A verified excerpt, its position and normalized reference."""

    text: tuple[str, ...]
    source: str
    pos: int

    def window(self) -> tuple[str, ...]:
        """Limit the visible context."""
        return self.text[max(0, self.pos - SIDES) : self.pos + SIDES + 1]


def read(e: Example) -> Item | None:
    """Validate the exact token, its span and uniqueness."""
    if not e.exact() or (e.kind == "quotation" and not e.source.strip()):
        return None
    tokens = list(TOKEN.finditer(e.text.translate(QUOTES)))
    words = tuple(m[0].casefold() for m in tokens)
    w = e.head.casefold()
    if words.count(w) != 1:
        return None
    pos = words.index(w)
    if list(tokens[pos].span()) != json.loads(e.offsets)[0]:
        return None
    return Item(words, " ".join(e.source.casefold().split()), pos)


type Quad = tuple[Item, Item, Item, Item]


def choose(items: list[tuple[Example, Item]]) -> Quad | None:
    """Keep the first two feasible senses and examples in source order."""
    grouped: dict[int, list[Item]] = defaultdict(list)
    glosses: dict[int, str] = {}
    for e, x in items:
        grouped[e.sense].append(x)
        glosses[e.sense] = e.glosses
    for a, b in combinations([k for k, v in grouped.items() if len(v) >= 2], 2):
        if glosses[a] == glosses[b]:
            continue
        for i, j in combinations(grouped[a], 2):
            if i.text == j.text or (i.source and i.source == j.source):
                continue
            for k, last in combinations(grouped[b], 2):
                q = i, j, k, last
                refs = [x.source for x in q if x.source]
                if len({x.window() for x in q}) == 4 and len(refs) == len(set(refs)):
                    return q
    return None


def candidates(rows: Iterable[Example]) -> dict[str, dict[str, Quad]]:
    """Collect one panel per kind before duplicate and overlap checks."""
    result: dict[str, dict[str, Quad]] = {"example": {}, "quotation": {}}
    excluded = {p.mass.casefold() for p in names()}
    for _, g in groupby(rows, key=lambda e: e.entry):
        entry = list(g)
        if len(entry) < 4:
            continue
        w = entry[0].head.casefold()
        if w in excluded:
            continue
        for kind, panel in result.items():
            if w in panel:
                continue
            matches = [e for e in entry if e.kind == kind]
            if len(matches) < 4:
                continue
            q = choose([(e, x) for e in matches if (x := read(e)) is not None])
            if q:
                panel[w] = q
    return result


def overlaps(index: Index, item: Item) -> bool:
    """Reject visible eight-token matches, or complete shorter excerpts."""
    words = index.encode(item.window())
    return any(
        index.contains(words[i : i + WIDTH])
        for i in range(max(1, len(words) - WIDTH + 1))
    )


def split(w: str) -> str:
    """Set aside one tenth by spelling."""
    return "dev" if int(sha256(w.encode()).hexdigest(), 16) % 10 == 0 else "test"


def main() -> None:
    """Prepare anonymous token IDs for scoring."""
    with connect() as db:
        panels = candidates(starmap(Example, db.execute(SQL)))
    print("eligible", {k: len(v) for k, v in panels.items()}, flush=True)
    example, quotation = panels.values()
    for w in example.keys() & quotation.keys():
        del quotation[w]
    counts = Counter(x.window() for p in panels.values() for q in p.values() for x in q)
    sources = Counter(
        x.source for p in panels.values() for q in p.values() for x in q if x.source
    )
    print(
        "duplicate windows",
        sum(n > 1 for n in counts.values()),
        "shared references",
        sum(n > 1 for n in sources.values()),
        flush=True,
    )
    index = Index(ROOT / "index")
    TEMP.mkdir(exist_ok=True, parents=True)
    with (TEMP / "cases.jsonl").open("w", encoding="utf-8") as out:
        for kind, panel in panels.items():
            audit: Counter[str] = Counter()
            for w, q in panel.items():
                if any(counts[x.window()] > 1 for x in q):
                    audit["duplicate"] += 1
                    continue
                if any(overlaps(index, x) for x in q):
                    audit["overlap"] += 1
                    continue
                same_ref = any(sources[x.source] > 1 for x in q if x.source)
                audit["reference"] += int(same_ref)
                audit[split(w)] += 1
                windows = [index.encode(x.window()) for x in q]
                print(json.dumps([w, kind, split(w), same_ref, windows]), file=out)
            print(kind, len(panel), audit, flush=True)


if __name__ == "__main__":
    main()
