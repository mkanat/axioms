"""Match two utterances, give the first and a different beginning of the second."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import digest
from ai.training.linked.questions import OUT as LINKED
from ai.training.linked.questions import labels, read, utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Pair, Table, Words

OUT = LINKED / "continuation"


class Prompt(NamedTuple):
    """Only the complete first utterance and the visible beginning of the next."""

    source: Words
    prefix: Words


class Reference(NamedTuple):
    """One question with potentially several source-attested endings."""

    prompt: Prompt
    group: int
    source_id: int
    options: tuple[int, ...]


def previous(part: str, rows: Table) -> set[int]:
    """Remove all components used in the earlier matching study, including foils."""
    return {
        g
        for seed in range(5 if part == "test" else 1)
        for t in read(part, seed)
        for g in t.groups(rows)
    }


def eligible(a: Words, b: Words, k: int) -> bool:
    """Require a changed beginning and at least one further word."""
    return (
        len(a) >= k
        and len(b) > k
        and a[:k] != b[:k]
        and all(w[0].isalnum() for w in a[:k] + b[:k])
        and any(w[0].isalnum() for w in b[k:])
    )


def choose(
    rows: Table, edges: list[Pair], seen: set[int], k: int
) -> Iterator[Reference]:
    """Pick a directed question per fresh component, retaining all matching targets."""
    options: dict[tuple[int, Words], set[int]] = defaultdict(set)
    for edge in edges:
        for a, b in (edge, edge[::-1]):
            x, y = rows[a].words, rows[b].words
            if rows[a].group not in seen and eligible(x, y, k):
                options[(a, y[:k])].add(b)
    used = set(seen)
    for a, prefix in sorted(options, key=lambda x: number("prefix_1 " + repr(x))):
        group = rows[a].group
        if group in used:
            continue
        used.add(group)
        ids = tuple(sorted(options[(a, prefix)]))
        yield Reference(Prompt(rows[a].words, prefix), group, a, ids)


def build(part: str, widths: list[int]) -> None:
    """Write visible text and withheld IDs separately."""
    rows = utterances(part)
    seen = previous(part, rows)
    links = labels(part)
    OUT.mkdir(parents=True, exist_ok=True)
    print("Removed", len(seen), "previous components")
    for k in widths:
        visible = OUT / f"{part}-{k}.txt"
        reference = OUT / f"{part}-{k}.ids"
        counts: Counter[str] = Counter()
        with (
            visible.open("w", encoding="utf-8") as text,
            reference.open("w", encoding="utf-8") as key,
        ):
            for name, pairs in links.items():
                for t in choose(rows, pairs, seen, k):
                    print(
                        " ".join(t.prompt.source),
                        " ".join(t.prompt.prefix),
                        sep="\t",
                        file=text,
                    )
                    print(name, t.group, t.source_id, *t.options, sep="\t", file=key)
                    counts[name] += 1
        print(visible, dict(counts), digest(visible), flush=True)


def prompts(part: str, k: int) -> Iterator[Prompt]:
    """Read text only. Reference IDs never reach the completion function."""
    with (OUT / f"{part}-{k}.txt").open(encoding="utf-8") as source:
        for line in source:
            a, b = line.rstrip("\n").split("\t")
            yield Prompt(tuple(a.split()), tuple(b.split()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("widths", type=int, nargs="*", default=[1, 2, 3])
    args = parser.parse_args()
    build(args.part, args.widths)
