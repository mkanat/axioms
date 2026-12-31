"""Try to assemble a held-out title given its first Mass and capital initials."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE, UPPER, form, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.letters import EDGE_LIMIT, Graph, Walk, items
from ai.training.name_endings.prompts import MAX_SIZE, title_allowed
from ai.training.name_endings.run import common, observations

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.name_endings.gaps import Span
    from ai.training.name_endings.run import Observation


def prepare(split: str) -> None:
    """Keep all eligible titles with at least three requested capital letters."""
    with (
        (SOURCE / f"{split}.titles").open(encoding="utf-8") as names,
        (SOURCE / f"{split}.ids").open(encoding="utf-8") as pages,
        (OUT / f"{split}.puzzle").open("w", encoding="utf-8") as questions,
        (OUT / f"{split}.reference").open("w", encoding="utf-8") as answers,
    ):
        for page, name in zip(pages, names, strict=True):
            words = name.split()
            code = "".join(w.casefold()[0] for w in words if form(w) == UPPER)
            if title_allowed(words) and len(code) >= 3:
                questions.write(f"{words[0]}\t{code}\n")
                answers.write(f"{page.strip()}\t{name}")


def greedy(graph: Graph, origin: int, letters: str) -> Span:
    """Commit to the most witnessed eligible interval at each step."""
    trail: Span = ()
    for i, letter in enumerate(letters, 1):
        remaining = len(letters) - i
        cap = MAX_SIZE - 1 - len(trail) - remaining
        option = next(
            (e for e in graph.edges(origin, letter) if len(e.trail) <= cap), None
        )
        if not option:
            return ()
        trail += option.trail
        origin = trail[-1]
    return trail


def independent(index: Index, options: list[Observation], letters: str) -> Span:
    """At each signed position align only on the first Mass and letter there."""
    candidate: Span = ()
    for j, letter in enumerate(letters):
        options_at_j = (
            (r.gap[j],)
            for r in options
            if j < len(r.gap) and index.words[r.gap[j]][0] == letter
        )
        word = common(options_at_j)
        if not word:
            return ()
        candidate += word
    return candidate


def columns(forms: Sequence[int], rows: list[Observation]) -> list[Counter[Span]]:
    """Count successive intervals using only the opening Mass as origin."""
    counts: list[Counter[Span]] = [Counter() for _ in range(MAX_SIZE - 1)]
    for row in rows:
        start = j = 0
        for stop in range(1, len(row.gap) + 1):
            if forms[row.at + stop] == UPPER:
                counts[j][row.gap[start:stop]] += 1
                start = stop
                j += 1
    return counts


def intervals(index: Index, counts: list[Counter[Span]], letters: str) -> Span:
    """Give each independent column the same gap opportunities as the walk."""
    result: Span = ()
    for j, letter in enumerate(letters):
        choices = counts[j]
        room = MAX_SIZE - 1 - len(result) - (len(letters) - j - 1)
        eligible = (
            x for x in choices if len(x) <= room and index.words[x[-1]][0] == letter
        )
        winner = max(eligible, key=choices.__getitem__, default=())
        if not winner:
            return ()
        result += winner
    return result


def suffixes(
    graph: Graph, groups: dict[int, list[tuple[int, str]]]
) -> dict[tuple[int, str], Walk]:
    """Require a complete continuation observed under the second capital."""
    requests: dict[int, set[str]] = defaultdict(set)
    for head, queries in groups.items():
        for _, code in queries:
            for edge in graph.edges(head, code[1]):
                requests[edge.trail[-1]].add(code[1:])
    result: dict[tuple[int, str], Walk] = {}
    for second, letters in requests.items():
        options = items(graph.index, graph.forms, second, graph.gaps, EDGE_LIMIT)
        counts = Counter(r for r in options if r.letters in letters)
        for example, n in counts.most_common():
            result.setdefault((second, example.letters), Walk(n, example.words))
    return result


def two_parts(
    graph: Graph, tails: dict[tuple[int, str], Walk], head: int, letters: str
) -> Span:
    """Join a first interval and a literal suffix at their common origin."""
    best = Walk(0, ())
    for edge in graph.edges(head, letters[0]):
        rest = tails.get((edge.trail[-1], letters))
        if not rest or len(edge.trail) + len(rest.trail) >= MAX_SIZE:
            continue
        strength = min(edge.strength, rest.strength)
        if strength > best.strength:
            best = Walk(strength, edge.trail + rest.trail)
    return best.trail


def propose(index: Index, forms: Sequence[int], split: str) -> None:
    """Use only the synthetic clue file, training positions and learned gaps."""
    queries = (OUT / f"{split}.puzzle").read_text(encoding="utf-8").splitlines()
    groups: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for i, question in enumerate(queries):
        word, code = question.split("\t")
        groups[index.encode([word])[0]].append((i, code))
    graph = Graph(index, forms, load(index, OUT, 16))
    tails = suffixes(graph, groups)
    answers = [""] * len(queries)
    for head, questions in groups.items():
        rows = observations(index, forms, head, graph.gaps, EDGE_LIMIT)
        positions = columns(forms, rows)
        for i, code in questions:
            literal = common(r.gap for r in rows if r.initials == code)
            single = independent(index, rows, code[1:])
            first = greedy(graph, head, code[1:])
            transfer = graph.extend(head, code[1:]).trail
            joined = two_parts(graph, tails, head, code[1:])
            proposals = (
                literal,
                single,
                first,
                transfer,
                literal or transfer,
                joined,
                intervals(index, positions, code[1:]),
                literal or joined or transfer,
            )
            answers[i] = "\t".join(
                " ".join(index.words[w] for w in tail) for tail in proposals
            )
    output = (
        "literal\tcolumns\tgreedy\twalk\tcombined\tjoined\tintervals\tfallback\n"
        + "\n".join(answers)
        + "\n"
    )
    (OUT / f"{split}.written").write_text(output, encoding="utf-8")


def availability(
    index: Index, head: str, code: str, words: list[str]
) -> dict[str, bool]:
    """Check the spelling and the full interval between each two capitals."""
    cuts = [i for i, x in enumerate(words) if form(x) == UPPER]
    if words[0] != head or "".join(words[i].casefold()[0] for i in cuts) != code:
        raise ValueError("Wrong clue")
    ids = index.encode(words)
    seen = index.contains(ids)
    adjacent = all(index.contains(ids[a : b + 1]) for a, b in pairwise(cuts))
    return {
        "all": True,
        "old": seen,
        "new": not seen,
        "known": not seen and min(ids) > 0,
        "all_parts": not seen and adjacent,
        "insertions": len(cuts) < len(words),
        "new_insertions": not seen and len(cuts) < len(words),
    }


def score(index: Index, split: str) -> None:
    """Check exact spelling, prior observation and each interior interval."""
    path = OUT / f"{split}.written"
    print("Predictions", sha256(path.read_bytes()).hexdigest())
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        path.open(encoding="utf-8") as predictions,
        (OUT / f"{split}.puzzle").open(encoding="utf-8") as prompts,
        (OUT / f"{split}.reference").open(encoding="utf-8") as answers,
    ):
        methods = next(predictions).split()
        for line, prompt, reference in zip(predictions, prompts, answers, strict=True):
            head, code = prompt.strip().split("\t")
            page, name = reference.strip().split("\t")
            words = name.split()
            target = " ".join(words[1:]).casefold()
            subsets = availability(index, head, code, words)
            for method, tail in zip(
                methods, line.rstrip("\n").split("\t"), strict=True
            ):
                hit = tail == target
                written = bool(tail)
                fresh = written and not index.contains(
                    index.encode([head, *tail.split()])
                )
                if hit and subsets["new"] and method == "walk":
                    print("Constructed", page, code, name)
                for label, include in subsets.items():
                    if include:
                        counts[label]["n"] += method == "literal"
                        counts[label][method] += hit
                        counts[label][method + "_written"] += written
                        counts[label][method + "_fresh"] += fresh
    print("group n", *methods)
    for key, stats in counts.items():
        for affix in ("", "_written", "_fresh"):
            print(key + affix, stats["n"], *(stats[m + affix] for m in methods))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("step", choices=["prepare", "write", "score"])
    args = parser.parse_args()
    if args.step == "prepare":
        prepare(args.split)
    elif args.step == "write":
        with read(OUT / "forms") as table:
            propose(Index(SOURCE / "index"), memoryview(table), args.split)
    else:
        score(Index(SOURCE / "index"), args.split)
