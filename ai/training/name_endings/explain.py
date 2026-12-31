"""Trace support for one proposed name without any title or right context."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import tokenize
from ai.training.name_endings.after_name import External
from ai.training.name_endings.forms import OUT, SOURCE, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.letters import EDGE_LIMIT, Graph
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.puzzle import suffixes, two_parts
from ai.training.name_endings.renew import Trail, agree
from ai.training.name_endings.run import WIDTH, Table, cues, matches, observations
from ai.training.name_endings.slots import Entry, Proposals, aligned
from ai.training.name_endings.successor import construct, trails

if TYPE_CHECKING:
    from ai.training.name_endings.gaps import Span


def visible(index: Index, ids: Span) -> str:
    """Spell the positions in the training alphabet."""
    return " ".join(index.words[i] if i else "[End]" for i in ids)


def move(
    data: External, left: Span, name: Span, table: Table, result: dict[str, Span]
) -> None:
    """Move to the spelling, final word or same slot as in the three trials."""
    sample = data.rows(name)
    data.excluded = {row.row for row in table.rows}
    other = [r for r in sample if r.row not in data.excluded]
    last = data.rows(name[-1:])
    for label, rows in (("other", other), ("any", sample), ("last", last)):
        if rows:
            evidence = Trail(data.index, rows, MAX_SIZE + 1 - len(name))
            context = left + name[:-1] if label == "last" else left
            result[label] = name[1:] + evidence.extend(context)
    if len(left) < 3:
        return
    vote = Proposals(data.index, left, name)
    for source in sample:
        vote.offer(
            Entry(
                name, source.at + 1 - len(name), source.row, source.left, source.earlier
            )
        )
    for row in aligned(data, left[-3:]):
        vote.offer(row)
    vote.revise(result)


def continue_text(
    graph: Graph, table: Table, ids: list[int], name: Span, cap: int
) -> dict[str, Span]:
    """Produce up to six more Masses with and without changing the origin."""
    index = graph.index
    prior = cues(index, ids[:-1])
    left = tuple(ids[:-1][-WIDTH:][::-1])
    levels = [
        matches(left, row.left)[1] + len(prior.intersection(row.earlier))
        for row in table.rows
    ]
    direct = construct(table, trails(index, table), levels)
    result = {"raw": direct["raw"], "edge": direct["edge"]}
    result.update(dict.fromkeys(("other", "any", "last"), direct["raw"]))
    if agree(name, direct["raw"]):
        data = External(index, graph.forms, graph.gaps, cap)
        move(data, tuple(ids[:-1]), name, table, result)
    return result


def open_prompt(graph: Graph, text: str, cap: int) -> None:
    """Show the first three rows with strongest joint agreement."""
    index = graph.index
    ids = index.encode(tokenize(text).split())
    if not ids:
        raise ValueError("Supply at least one Mass")
    table = Table(observations(index, graph.forms, ids[-1], graph.gaps, cap))
    print("Prefix", text)
    best = table.propose(index, ids[:-1])["joint"]
    print("Joint", visible(index, best), "[END]")
    prior = cues(index, ids[:-1])
    left = tuple(ids[:-1][-WIDTH:][::-1])
    print("Earlier", visible(index, tuple(sorted(prior))))
    for option, count in table.counts.most_common(3):
        print(count, visible(index, option), "[END]")
    useful = []
    for row in table.rows:
        if row.gap == best:
            signed = matches(left, row.left)[1]
            overlap = tuple(sorted(prior.intersection(row.earlier)))
            useful.append((signed + len(overlap), row, overlap))
    for n, item, extra in sorted(useful, key=lambda k: -k[0])[:3]:
        print(
            "Strength",
            n,
            "row",
            item.row,
            visible(index, item.left[::-1]),
            "earlier",
            visible(index, extra),
        )
    next_words = continue_text(graph, table, ids, (ids[-1], *best), cap)
    for method, extra in next_words.items():
        print(method, visible(index, extra) or "[unavailable]")


def puzzle(graph: Graph, text: str, letters: str) -> None:
    """Show witnesses for each proposed join under the first two origins."""
    index = graph.index
    head = index.encode([text])[0]
    code = letters.casefold()
    if len(code) < 3 or code[0] != text.casefold()[0]:
        raise ValueError("Give at least three initials, including the first")
    tails = suffixes(graph, {head: [(0, code)]})
    answer = two_parts(graph, tails, head, code[1:])
    print("Clue", text, code, "addition", visible(index, answer) or "[none]")
    start = observations(index, graph.forms, head, graph.gaps, EDGE_LIMIT)
    for step in graph.edges(head, code[1]):
        end = step.trail[-1]
        rest = tails.get((end, code[1:]))
        if not rest:
            continue
        later = observations(index, graph.forms, end, graph.gaps, EDGE_LIMIT)
        left = [r.row for r in start if r.gap[: len(step.trail)] == step.trail]
        right = [r.row for r in later if r.gap == rest.trail and r.initials == code[1:]]
        print(text, visible(index, step.trail), step.strength, "rows", left[:3])
        print(visible(index, (end, *rest.trail)), rest.strength, "rows", right[:3])


def main() -> None:
    """Explain either an open completion or a separately supplied clue."""
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument("--prompt", nargs="+")
    selector.add_argument("--puzzle", nargs=2, metavar=("FIRST", "INITIALS"))
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    if args.limit < 2:
        parser.error("Use at least two observations")
    index = Index(SOURCE / "index")
    with read(OUT / "forms") as forms, memoryview(forms) as mask:
        graph = Graph(index, mask, load(index, OUT, 16))
        if args.puzzle:
            puzzle(graph, *args.puzzle)
        else:
            for prompt in args.prompt:
                open_prompt(graph, prompt, args.limit)


if __name__ == "__main__":
    main()
