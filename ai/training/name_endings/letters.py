"""Constrain a proposed Collection by the letters of a supplied abbreviation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import tokenize
from ai.training.name_endings.forms import OUT, SOURCE, UPPER, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.run import common, draw, following

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.name_endings.gaps import Span

TEXT_LIMIT = 16_384
EDGE_LIMIT = 4096
BRANCH = 4


def rotate(code: str) -> str:
    """Move the second initial to the end, preserving the head."""
    return code[:1] + code[2:] + code[1:2]


def direct(index: Index, forms: Sequence[int], head: int, code: str) -> Span:
    """Look up the first Mass and the parenthesized abbreviation together."""
    obs: list[Span] = []
    seen: set[int] = set()
    for pos in index.witnesses(index.encode(["(", code, ")"]), 3):
        if forms[pos - 1] != UPPER:
            continue
        end = pos - 2
        for k in range(end - 1, max(0, end - MAX_SIZE - 1), -1):
            if not forms[k]:
                break
            if index.text[k] != head or forms[k] != UPPER:
                continue
            letters = "".join(
                index.words[index.text[p]][0]
                for p in range(k, end)
                if forms[p] == UPPER
            )
            if letters == code and (row := index.row(k)) not in seen:
                seen.add(row)
                obs.append(tuple(index.text[k + 1 : end]))
    return common(obs)


class Item(NamedTuple):
    """An observed continuation and the initials of the full interval."""

    letters: str
    words: Span


def items(
    index: Index,
    forms: Sequence[int],
    head: int,
    gaps: frozenset[Span],
    limit: int,
) -> list[Item]:
    """Observe full capitalized runs with learned interior gaps, including End."""
    rows: set[int] = set()
    trace: list[Item] = []
    for at in sorted(draw(index.witnesses([head], 1), limit)):
        if forms[at] != UPPER:
            continue
        row = index.row(at)
        if row in rows:
            continue
        rows.add(row)
        _, span, letters = following(index, forms, at, index.starts[row + 1] - 1, gaps)
        trace.append(Item(letters, span))
    return trace


class Walk(NamedTuple):
    """A proposed series of overlapping Collections, including inserted words."""

    strength: int
    trail: Span


class Graph:
    """Align each next capital at the end of a previously observed interval."""

    def __init__(
        self, index: Index, forms: Sequence[int], gaps: frozenset[Span]
    ) -> None:
        """Build only the rows of the matrix we are asked about."""
        self.index = index
        self.forms = forms
        self.gaps = gaps
        self.rows: dict[int, dict[str, list[Walk]]] = {}

    def edges(self, origin: int, letter: str) -> list[Walk]:
        """Count direct transitions, allowing the same lowercase intervals."""
        if origin not in self.rows:
            text = self.index.text
            counts: Counter[Span] = Counter()
            seen: set[int] = set()
            for at in sorted(draw(self.index.witnesses([origin], 1), EDGE_LIMIT)):
                if self.forms[at] != UPPER:
                    continue
                row = self.index.row(at)
                if row in seen:
                    continue
                seen.add(row)
                stop = min(self.index.starts[row + 1] - 1, at + MAX_SIZE)
                for pos in range(at + 1, stop):
                    if not self.forms[pos]:
                        break
                    if self.forms[pos] == UPPER:
                        span = tuple(text[at + 1 : pos + 1])
                        if len(span) == 1 or span[:-1] in self.gaps:
                            counts[span] += 1
                        break
            row_lists: dict[str, list[Walk]] = defaultdict(list)
            for span, count in counts.most_common():
                char = self.index.words[span[-1]][0]
                if len(row_lists[char]) < BRANCH:
                    row_lists[char].append(Walk(count, span))
            self.rows[origin] = dict(row_lists)
        return self.rows[origin].get(letter, [])

    def extend(self, origin: int, remaining: str, budget: int = MAX_SIZE - 1) -> Walk:
        """Prefer the path with the strongest least-supported interval."""
        if not remaining:
            return Walk(EDGE_LIMIT + 1, ())
        best = Walk(0, ())
        for edge in self.edges(origin, remaining[0]):
            left = budget - len(edge.trail)
            if left < len(remaining) - 1 or edge.strength <= best.strength:
                continue
            rest = self.extend(edge.trail[-1], remaining[1:], left)
            strength = min(edge.strength, rest.strength)
            if strength > best.strength:
                best = Walk(strength, edge.trail + rest.trail)
        return best


def completions(
    graph: Graph, candidates: list[Item], head: int, code: str
) -> dict[str, Span]:
    """Isolate what comes from the letters and what comes from their number."""
    recorded = direct(graph.index, graph.forms, head, code)
    length = common(x.words for x in candidates if len(x.letters) == len(code))
    fitted = common(x.words for x in candidates if x.letters == code)
    pieces = graph.extend(head, code[1:]).trail
    return {
        "ordinary": common(x.words for x in candidates),
        "length": length,
        "direct": recorded,
        "fitted": fitted,
        "pieces": pieces,
        "full": recorded or fitted,
        "joint": recorded or fitted or pieces,
    }


def predict(
    index: Index, forms: Sequence[int], root: Path, prompts: list[tuple[str, str]]
) -> list[dict[str, str]]:
    """Generate using only the last visible word and the supplied initials."""
    graph = Graph(index, forms, load(index, root, 16))
    order = []
    groups: dict[int, set[str]] = defaultdict(set)
    for text, code in prompts:
        head = index.encode(text.split())[-1]
        key = code.casefold()
        order.append((head, key))
        groups[head].update([key, rotate(key)])
    output = {}
    for h, codes in groups.items():
        candidates = items(index, forms, h, graph.gaps, TEXT_LIMIT)
        for code in sorted(codes):
            proposals = completions(graph, candidates, h, code)
            output[(h, code)] = {
                k: " ".join(index.words[i] for i in val) for k, val in proposals.items()
            }
    return [
        {**output[(h, c)], "rotate": output[(h, rotate(c))]["joint"]} for h, c in order
    ]


def main() -> None:
    """Run both real and reordered initials on a saved panel or user prefix."""
    parser = argparse.ArgumentParser(description=__doc__)
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--split", choices=["dev", "test"])
    select.add_argument("--ask", nargs=2, metavar=("PREFIX", "CODE"))
    args = parser.parse_args()
    index = Index(SOURCE / "index")
    with read(OUT / "forms") as forms:
        if args.split:
            lines = (
                (OUT / f"{args.split}.letters").read_text(encoding="utf-8").splitlines()
            )
            queries = [
                (text, code) for text, code in (line.split("\t") for line in lines)
            ]
            results = predict(index, memoryview(forms), OUT, queries)
            panel = OUT / f"{args.split}.proposals"
            panel.write_text(
                "\n".join(
                    [
                        "\t".join(results[0]),
                        *("\t".join(row.values()) for row in results),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
        else:
            prompt, code = args.ask
            visible = tokenize(prompt)
            result = predict(index, memoryview(forms), OUT, [(visible, code)])[0]
            for method, tail in result.items():
                print(method, visible.split()[-1], tail or "[no addition]")


if __name__ == "__main__":
    main()
