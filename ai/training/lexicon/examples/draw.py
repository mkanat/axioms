"""Draw four uses of one written word. Keep which definitions match in a separate file."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations, groupby, product, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.prepare import DEST
from ai.training.corpus.pg19 import TOKEN

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

OUT = DEST.parent / "lexicon" / "examples"
MODES = ("mixed", "given", "cited")
RADIUS = 6
SQL = """
SELECT x.entry, e.head, x.sense, x.ordinal, s.glosses, x.kind, x.text,
       x.reference, x.offsets
FROM examples AS x JOIN senses AS s USING(entry, sense)
JOIN entries AS e ON e.id=x.entry
WHERE e.source='' AND s.glosses<>'[]'
  AND ((x.kind='quotation' AND x.reference<>'') OR (x.kind='example' AND x.reference=''))
ORDER BY x.entry,x.sense,x.ordinal
"""
type Key = tuple[int, int, int]


class Source(NamedTuple):
    """One row from the evaluation index."""

    entry: int
    head: str
    sense: int
    ordinal: int
    glosses: str
    kind: str
    text: str
    reference: str
    offsets: str


class Use(NamedTuple):
    """A single occurrence of an alphabetic headword among four or more words."""

    key: Key
    glosses: str
    reference: str
    words: tuple[str, ...]
    index: int

    @property
    def head(self) -> str:
        """Read spelling from the passage, retaining source case."""
        return self.words[self.index]

    @property
    def view(self) -> tuple[str, ...]:
        """Save the visible neighborhood, case folded."""
        return tuple(
            w.casefold()
            for w in self.words[max(0, self.index - RADIUS) : self.index + RADIUS + 1]
        )


class Panel(NamedTuple):
    """Order of rows and columns is independently reversible."""

    mode: str
    uses: tuple[Use, ...]

    def present(self) -> tuple[int, tuple[Use, ...]]:
        """Mix order independently of drawing a spelling, entry, sense or passage."""
        head = self.uses[0].head
        i = digest("row", head)[0] % 2
        j = digest("col", head)[0] % 2
        return i ^ j, tuple(self.uses[k] for k in (i, 1 - i, j + 2, 3 - j))


def digest(*parts: object) -> bytes:
    """Use fixed, separate draw orders without consuming any training data."""
    return hashlib.sha256(
        json.dumps(["uses-0", *parts], separators=(",", ":")).encode("ascii")
    ).digest()


def occurrence(source: Source) -> Use | None:
    """Match one marked token by exact spelling, start and stop in Unicode characters."""
    spans: list[list[int]] = json.loads(source.offsets)
    if (
        len(spans) != 1
        or not source.head.isalpha()
        or not source.head.casefold().isalpha()
    ):
        return None
    start, end = spans[0]
    if (
        not 0 <= start < end <= len(source.text)
        or source.text[start:end] != source.head
    ):
        return None
    text = source.text.translate(str.maketrans("\u2018\u2019", "''"))
    matches = list(TOKEN.finditer(text))
    at = [i for i, m in enumerate(matches) if m.span() == (start, end)]
    words = tuple(m[0] for m in matches)
    if len(at) != 1 or sum(w.casefold().isalpha() for w in words) < 4:
        return None
    if sum(w.casefold() == source.head.casefold() for w in words) != 1:
        return None
    reference = " ".join(source.reference.casefold().split())
    if bool(reference) != (source.kind == "quotation"):
        return None
    return Use(
        (source.entry, source.sense, source.ordinal),
        source.glosses,
        reference,
        words,
        at[0],
    )


def options(uses: list[Use], mode: str) -> Iterator[tuple[Use, Use]]:
    """Take one of each kind, or two different examples or citations."""
    given = [r for r in uses if not r.reference]
    cited = [r for r in uses if r.reference]
    if mode == "mixed":
        yield from product(given, cited)
    elif mode in {"given", "cited"}:
        for a, b in combinations(given if mode == "given" else cited, 2):
            if not a.reference or a.reference != b.reference:
                yield a, b
    else:
        raise ValueError(mode)


def choose(items: list[Use], mode: str) -> Panel | None:
    """Take the first compatible sense pair and passage combination in hash order."""
    groups: dict[int, list[Use]] = defaultdict(list)
    for u in sorted(items, key=lambda x: digest("passage", x.key)):
        groups[u.key[1]].append(u)
    order = sorted(groups.values(), key=lambda a: digest("sense", a[0].key[:2]))
    for p, q in combinations(order, 2):
        if p[0].glosses == q[0].glosses:
            continue
        for a, c in options(p, mode):
            for b, d in options(q, mode):
                panel = (a, b, c, d)
                references = [r.reference for r in panel if r.reference]
                if (
                    len(set(references)) == len(references)
                    and len({r.view for r in panel}) == 4
                ):
                    return Panel(mode, panel)
    return None


def candidates(rows: Iterable[Source]) -> Iterator[Panel]:
    """Prefer the mixed check, then repeated examples, then repeated citations."""
    for _, group in groupby(rows, key=lambda r: r.entry):
        uses = [u for x in group if (u := occurrence(x))]
        if len(uses) < 4 or len({u.key[1] for u in uses}) < 2:
            continue
        for mode in MODES:
            if panel := choose(uses, mode):
                yield panel
                break


def unique(rows: Iterable[Panel]) -> Iterator[Panel]:
    """Use each folded spelling and each tokenized passage at most once."""
    heads: set[str] = set()
    seen: set[str] = set()
    for p in sorted(
        rows,
        key=lambda z: (MODES.index(z.mode), digest("entry", z.uses[0].key[0])),
    ):
        head = p.uses[0].head.casefold()
        texts = {" ".join(r.words).casefold() for r in p.uses}
        if head not in heads and seen.isdisjoint(texts):
            yield p
            heads.add(head)
            seen.update(texts)


def verified() -> set[Key]:
    """Mark examples with a matching plain usage template and highlighted span."""
    result: set[Key] = set()
    with (DEST / "uses.tsv").open(encoding="ascii") as stream:
        for line in stream:
            entry, sense, i, _, _, _, _, _, exact = map(int, line.split())
            if exact:
                result.add((entry, sense, i))
    return result


def draw() -> None:
    """Write text and answers separately. The only stable shared key is row number."""
    OUT.mkdir(parents=True, exist_ok=True)
    checked = verified()
    with connect() as db:
        proposed = list(candidates(starmap(Source, db.execute(SQL))))
    selected = sorted(unique(proposed), key=lambda p: digest("panel", p.uses[0].head))
    print("entry panels", sorted(Counter(p.mode for p in proposed).items()))
    print("unique panels", sorted(Counter(p.mode for p in selected).items()))
    with (
        (OUT / "contexts.tsv").open("w", encoding="utf-8") as queries,
        (OUT / "answers.tsv").open("w", encoding="ascii") as answers,
    ):
        for n, p in enumerate(selected):
            truth, uses = p.present()
            check = all(x.reference or x.key in checked for x in uses)
            print(
                n + 1,
                p.mode,
                truth,
                int(check),
                *(",".join(map(str, x.key)) for x in uses),
                sep="\t",
                file=answers,
            )
            for k, x in enumerate(uses):
                print(4 * n + k + 1, x.index, " ".join(x.words), sep="\t", file=queries)


if __name__ == "__main__":
    draw()
