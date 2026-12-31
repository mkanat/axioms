"""Look up the paper's example and check every matching position by raw scan."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.articles.jumped import CANDIDATES, ORIGINS
from ai.training.corpus.articles.openings import groups, simultaneous
from ai.training.corpus.articles.scopes import LATER, TWO, observe, spans, survivors
from ai.training.corpus.links.fetch import DEST
from ai.training.corpus.links.index.build import open_index
from ai.training.corpus.links.index.matrix import Matrix

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.completion.index import Index
    from ai.training.corpus.articles.scopes import Columns

PHRASE = ["jumped", "over", "the"]


def raw(path: Path) -> Iterator[tuple[int, list[str]]]:
    """Keep only paragraphs containing the exact Mass at zero."""
    with path.open(encoding="utf-8") as rows:
        for i, line in enumerate(rows):
            folded = line.casefold()
            if PHRASE[0] in folded:
                words = folded.split()
                if PHRASE[0] in words:
                    yield i, words


def lookup(t: Index, width: int) -> list[tuple[int, int]]:
    """Report the row and last token of every matching Collection."""
    all_sites = t.witnesses(t.encode(PHRASE[:width]), width)
    result = []
    for p in sorted(all_sites):
        row = t.row(p)
        result.append((row, p - t.starts[row]))
    return result


def contexts(t: Index) -> None:
    """Repeat the earlier prefix-only probes in the current paragraphs."""
    next_words: dict[str, Counter[str]] = defaultdict(Counter)
    for p in t.witnesses(t.encode(PHRASE), len(PHRASE)):
        start = t.starts[t.row(p)]
        before = [t.words[w] for w in t.text[start : p - 2]]
        # Supply no whole-page text. Each probe can use only the prefix.
        for name in groups(before, []):
            next_words[name][t.words[t.text[p + 1]] or "[End]"] += 1
    for word in ("horse", "cow"):
        for rule in ("earlier", "adjacent", "with the"):
            probe = next_words[word + " " + rule]
            print(word, rule, probe.total(), probe.most_common())


def jointly(words: list[str], together: Columns) -> None:
    """Compare all required positions against a single occurrence in this row."""
    for j, word in enumerate(words):
        if word == "jumped" and j + 3 < len(words):
            i = j + 3
            candidate = words[i]
            if candidate.isalpha():
                for k, (delta, origin) in enumerate(ORIGINS):
                    at = i + delta
                    if not 0 <= at < len(words) or words[at] != origin:
                        break
                    together[k][candidate] += 1


def counts(name: str, size: int, columns: Columns, together: Columns) -> None:
    """Report cumulative survivors under the earlier signed position questions."""
    kept = list(survivors(columns, 1))
    if columns[0] != together[0] or any(
        not set(joint) <= separate
        for joint, separate in zip(together, kept, strict=True)
    ):
        raise ValueError("Inconsistent separate and joint counts")
    print(name, size)
    print("Separate", *(len(c) for c in kept))
    for rule, col in (("Later the", LATER), ("At +2", TWO)):
        print(rule, *(len(c) for c in survivors(columns, col)))
    print("Together", *(len(c) for c in together))
    print("After four together", sorted(together[3].items()))
    print("After seven separately", sorted(kept[-1]))
    for w in CANDIDATES:
        print(w, *(col[w] for col in columns[:4]))


def observe_prefix(
    i: int,
    words: list[str],
    matches: list[list[tuple[int, int]]],
    following: Counter[str],
    extensions: Counter[str],
) -> None:
    """Count prefixes and the Masses in the two open columns."""
    for j, word in enumerate(words):
        if word != PHRASE[0]:
            continue
        for k, w in enumerate(PHRASE):
            if j + k >= len(words) or words[j + k] != w:
                break
            matches[k].append((i, j + k))
        else:
            after = words[j + 3] if j + 3 < len(words) else "[End]"
            following[after] += 1
            if words[j + 4 : j + 6] == ["fence", "."]:
                extensions[after] += 1


def report(source: Path, t: Index | None = None) -> None:
    """Check the one-, two- and three-position lists and every relevant row."""
    paragraph: Columns = [Counter() for _ in range(TWO + 1)]
    period: Columns = [Counter() for _ in range(TWO + 1)]
    joint_paragraph: Columns = [Counter() for _ in ORIGINS]
    joint_period: Columns = [Counter() for _ in ORIGINS]
    all_rows = Matrix()
    pieces_only = Matrix()
    matches: list[list[tuple[int, int]]] = [[], [], []]
    following: Counter[str] = Counter()
    extensions: Counter[str] = Counter()
    paragraphs = pieces = 0
    for i, words in raw(source):
        if t is not None:
            start, stop = t.starts[i : i + 2]
            if [t.words[w] for w in t.text[start : stop - 1]] != words:
                raise ValueError("Encoded row differs from the source")
        paragraphs += 1
        observe(paragraph, words)
        jointly(words, joint_paragraph)
        all_rows.observe(words)
        for part in spans(words):
            if PHRASE[0] in part:
                pieces += 1
                observe(period, part)
                jointly(part, joint_period)
                pieces_only.observe(part)
        observe_prefix(i, words, matches, following, extensions)
    for width, expected in enumerate(matches, 1):
        if t is not None and lookup(t, width) != expected:
            raise ValueError("Posting list differs from the raw text")
        print(" ".join(PHRASE[:width]), len(expected))
    if t is not None:
        indexed = simultaneous(t)
        for k, column in enumerate(joint_paragraph, start=1):
            if indexed[k] != column:
                raise ValueError("Shared positions differ from the raw text")
    print("Next", len(following), "distinct", following.most_common(5))
    print("Next from the paper", *(following[w] for w in CANDIDATES))
    print("Before fence and a period", extensions.most_common())
    counts("Paragraphs", paragraphs, paragraph, joint_paragraph)
    all_rows.report()
    counts("At periods", pieces, period, joint_period)
    pieces_only.report()


if __name__ == "__main__":
    table = open_index(DEST / "index")
    uses = Counter(table.frequency(i) for i in range(1, len(table.words)))
    print("Spellings", uses.total(), "once", uses[1], "twice", uses[2])
    report(DEST / "train.txt", table)
    contexts(table)
