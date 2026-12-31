"""Use a second visible change to recover the alignment of a longer opening."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.measure import cases
from ai.training.utterances.observe import MARKS, MAX_WORDS, workspace
from ai.training.utterances.run import spell, tables
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.observe import Words
    from ai.training.utterances.run import Changes

type Scores = dict[str, tuple[int, int, int, int, int]]
type Totals = dict[str, Counter[str]]


def starts(book: Index, width: int) -> dict[Words, int]:
    """Store the earliest occurrence of each eligible opening."""
    seen: dict[Words, int] = {}
    marks = {book.ids[m] for m in MARKS if m in book.ids}
    letters = [bool(w) and w[0].isalnum() for w in book.words]
    for n, start in enumerate(book.starts[:-1]):
        mark = book.starts[n + 1] - 2
        if (
            width < mark - start <= MAX_WORDS
            and book.text[mark] in marks
            and all(letters[w] for w in book.text[start:mark])
        ):
            seen.setdefault(tuple(book.text[start : start + width]), n)
    return seen


def mask(prefix: Words, i: int, j: int) -> Words:
    """Hold every other opening word at its exact position from Start."""
    return prefix[:i] + prefix[i + 1 : j] + prefix[j + 1 :]


class Pair(NamedTuple):
    """The two differences with a particular earlier row."""

    x: int
    y: int
    u: int
    v: int

    def options(self, changes: Changes, gap: int) -> Iterator[tuple[str, int, int]]:
        """Compare two frequent exchanges to two exchanges witnessed together."""
        x, y, u, v = self
        a, b = changes.strength[(x, y)], changes.strength[(u, v)]
        yield "first", a, 0
        yield "separate", min(a, b), max(a, b)
        vote = changes.after.get((x, y, u, 0))
        if vote and vote.word == v:
            yield "paired", vote.count, a
            yield "joint_first", a, 0
            yield "joint_separate", min(a, b), max(a, b)
            yield "joint_earliest", 0, 0
            if vote.symmetric():
                yield "reciprocal", vote.count, a
        for mode, table, d in (
            ("opposite", changes.before, 0),
            ("distance", changes.distance, gap),
        ):
            answer = table.get((x, y, u, d))
            if answer and answer.word == v:
                yield mode, answer.count, a

    def project(self, changes: Changes, suffix: Words) -> dict[str, Words]:
        """Try either of the visible exchanges and continue from new changes."""
        x, y, u, v = self
        results: dict[str, list[int]] = defaultdict(list)
        recent = u, v
        for word in suffix:
            prior = changes.after.get((x, y, word, 0))
            second = changes.after.get((u, v, word, 0))
            current = changes.after.get((*recent, word, 0))
            vote = current or second or prior
            new = vote.word if vote else word
            results["initial"].append(prior.word if prior else word)
            results["recent"].append(second.word if second else word)
            results["walk"].append(new)
            if word != new:
                recent = word, new
        return {
            "copy": suffix,
            **{mode: tuple(values) for mode, values in results.items()},
        }


def choose(
    changes: Changes, originals: dict[Words, int], prompts: list[Words], width: int
) -> dict[Words, Scores]:
    """Enumerate openings differing at exactly two positions in either direction."""
    chosen: dict[Words, Scores] = {p: {} for p in prompts if min(p) > 0}
    for i, j in combinations(range(width), 2):
        cells: dict[Words, list[tuple[int, int, int]]] = {
            mask(p, i, j): [] for p in chosen
        }
        for old, n in originals.items():
            group = cells.get(mask(old, i, j))
            if group is not None:
                group.append((old[i], old[j], n))
        for p, best in chosen.items():
            y, v = p[i], p[j]
            for x, u, n in cells[mask(p, i, j)]:
                if x == y or u == v:
                    continue
                for method, a, b in Pair(x, y, u, v).options(changes, j - i):
                    rank = a, b, -n, i, j
                    if method not in best or rank > best[method]:
                        best[method] = rank
    return chosen


def answer(
    book: Index, changes: Changes, p: Words, scores: Scores
) -> Iterator[tuple[str, int, dict[str, str]]]:
    """Project the unseen part of the row after selection is complete."""
    for mode, (_, _, negative, i, j) in scores.items():
        start, stop = book.starts[-negative : -negative + 2]
        pair = Pair(book.text[start + i], p[i], book.text[start + j], p[j])
        suffix = tuple(book.text[start + len(p) : stop - 1])
        outputs = pair.project(changes, suffix)
        yield mode, -negative, {k: spell(book, w) for k, w in outputs.items()}


def count(
    stats: Totals, name: str, outputs: dict[str, str], base: str, goal: str
) -> None:
    """Separate alignment coverage, recovery of exact endings and losses."""
    totals = stats[name]
    totals["offered"] += 1
    totals["single"] += base == goal
    for label, value in outputs.items():
        totals[label] += value == goal
    totals["first word"] += outputs["initial"].split()[0] == goal.split(maxsplit=1)[0]


def combinations_report(
    stats: Totals,
    alternatives: dict[str, str],
    base: str,
    goal: str,
    label_group: str = "order",
) -> None:
    """Compare choices between the available alignments without supplying an ending."""
    paired = alternatives.get("paired", "")
    separate = alternatives.get("separate", "")
    for label, answer in (
        ("single", base),
        ("rescue", base or paired),
        ("prefer", paired or base),
        ("extend", base or separate),
        ("combined", paired or base or separate),
    ):
        group = stats[label_group + " " + label]
        group["questions"] += 1
        group["offered"] += bool(answer)
        group["next"] += answer.split()[:1] == goal.split()[:1]
        group["match"] += answer == goal
        group["gain"] += answer == goal and base != goal
        group["loss"] += answer != goal and base == goal


def study(split: str, width: int, *, without_ck: bool = False) -> None:
    """Report the new alignments, including what happens when no old row fit."""
    data, folder = workspace(without_ck=without_ck)
    book = Index(data / "index")
    items = panel(split, width)
    prompts = [tuple(book.encode(q.prompt.split())) for q in items]
    changes = tables(folder)
    chosen = choose(changes, starts(book, width), prompts, width)
    stats: Totals = defaultdict(Counter)
    rows = cases(folder, items, f"{split}-{width}", earlier=False)
    with (folder / f"{split}-{width}-visible.tsv").open("w", encoding="utf-8") as trace:
        for p, (q, row) in zip(prompts, rows, strict=True):
            base = row["oneway"]
            best = chosen.get(p, {})
            options: dict[str, str] = {}
            for method, n, outputs in answer(book, changes, p, best):
                options[method] = outputs["walk"]
                count(stats, method, outputs, base, q.target)
                if "paired" in best:
                    count(stats, "paired trials " + method, outputs, base, q.target)
                if not base:
                    count(stats, "extra " + method, outputs, base, q.target)
                    if "paired" in best:
                        count(stats, "paired extra " + method, outputs, base, q.target)
                if method == "paired":
                    print(
                        q.uid,
                        n,
                        q.prompt,
                        base,
                        *outputs.values(),
                        sep="\t",
                        file=trace,
                    )
            combinations_report(stats, options, base, q.target)
            if q.owner == "CK":
                combinations_report(stats, options, base, q.target, "CK")
            if not set(q.prompt.split() + q.target.split()).intersection(
                ("tom", "mary")
            ):
                combinations_report(stats, options, base, q.target, "other names")
    for name, c in sorted(stats.items()):
        print(name, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--width", type=int, choices=[6, 7], default=6)
    parser.add_argument("--without-ck", action="store_true")
    args = parser.parse_args()
    study(args.split, args.width, without_ck=args.without_ck)
