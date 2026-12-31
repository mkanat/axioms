"""Post hoc checks for reuse across questions and exact paths after a changed word."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST
from ai.training.dialogue.blind import assign, read
from ai.training.dialogue.longer import METHODS, content, plans
from ai.training.dialogue.pairs import BASE, read_pairs
from ai.training.dialogue.references import Training
from ai.training.dialogue.steps import PathCounts, predictions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.dialogue.blind import Display, Reading
    from ai.training.dialogue.longer import Plan
    from ai.training.dialogue.references import Words

SCORES = Path(__file__).parent / "results/test/readings.tsv"


def readings(index: Index) -> Iterator[tuple[Display, Reading]]:
    """Reconstruct each anonymous display and retrieve both masked judgments."""
    grades = read(SCORES)
    for name, packet in assign("test", index):
        for display in packet:
            r = next(grades)
            if r.packet != name or r.code != display.code:
                raise ValueError("Changed prompt or continuation")
            yield display, r
    if next(grades, None):
        raise ValueError("Extra reading")


def show(index: Index, code: str) -> None:
    """Recover the supplied words, choices and source rows for a display code."""
    displays = {d.code: (d, r) for d, r in readings(index)}
    item = displays[code][0].item
    print(item.p.turn, item.k)
    print("Q", *item.p.q)
    print("R", *item.p.r[: item.k])
    print(item.target)
    print(item.literal)
    for d, r in displays.values():
        if d.item is item:
            print(d.code, r.a, r.b, ",".join(d.methods), d.answer, sep="\t")
    ids: set[int] = set()
    for method, entry in item.donors.items():
        ids.update((entry[0], entry[2]))
        print(method, *entry)
    if item.target:
        ids.add(item.target.old)
    for i, pair in enumerate(read_pairs("train")):
        if i in ids:
            print(i, pair.question_id, " ".join(pair.question).casefold())
            print(i, pair.answer_id, " ".join(pair.reply[:48]).casefold())


def changes(training: Training, case: tuple[str, int] | None = None) -> None:
    """Compare both existing paths wherever their first proposed words differ."""
    methods = ("add", "echo", "front", "full", "corroborated")
    results = {m: (PathCounts(), PathCounts()) for m in methods}
    for p, k, paths, evidence in predictions("test", training, controls=False):
        gold = p.r[k : k + 6]
        if case is not None:
            if (p.turn, k) == case:
                print(p.turn, k)
                print("Q", *p.q)
                print("R", *p.r[:k])
                print("Recorded", *gold)
                for m, output in paths.items():
                    print(m, " ".join(output), evidence.get(m, ""), sep="\t")
                return
            continue
        rare = p.rare[k : k + 6]
        for m, (trial, control) in results.items():
            if paths[m][0] != paths["local"][0]:
                trial.record(paths[m], gold, rare, 6)
                control.record(paths["local"], gold, rare, 6)
    if case is not None:
        raise ValueError("No such evaluation prefix")
    with (BASE / "test/changes.tsv").open("w", encoding="utf-8") as stream:
        print(
            "method",
            "step",
            "cases",
            "exact",
            "local-exact",
            "at-step",
            "local-at-step",
            sep="\t",
            file=stream,
        )
        for m, (trial, control) in results.items():
            for h, n in enumerate(trial.n):
                print(
                    m,
                    h + 1,
                    n,
                    trial.exact[h],
                    control.exact[h],
                    trial.at[h],
                    control.at[h],
                    sep="\t",
                    file=stream,
                )


def new_eights(index: Index, item: Plan, answer: Words) -> bool:
    """Check every eight-position run against training, question and supplied prefix."""
    words = content(answer)
    if len(words) < 8:
        return False
    for j in range(len(words) - 7):
        run = words[j : j + 8]
        if index.contains(index.encode(run)):
            return False
        for source in (item.p.q, item.p.r[: item.k]):
            if any(source[i : i + 8] == run for i in range(len(source) - 7)):
                return False
    return True


class Reuse(NamedTuple):
    """Measure repetition across prompts independently of whether a reply occurred before 2021."""

    output: Words
    questions: int
    new: bool


def count(index: Index, training: Training) -> None:
    """Use all questions at one prefix length for the cross-prompt comparison."""
    dest = BASE / "test"
    grades = {
        (d.item.k, d.item.p.i, m): (d.group, min(r.a, r.b), d.code)
        for d, r in readings(index)
        for m in d.methods
    }
    if len(grades) != 315 * len(METHODS):
        raise ValueError("Missing graded method")
    prompts: dict[tuple[int, str, Words], set[Words]] = defaultdict(set)
    items = list(plans("test", training))
    for item in items:
        for m, answer in item.outputs.items():
            prompts[(item.k, m, answer)].add(item.p.q)
    groups: dict[tuple[str, int, str], list[Reuse]] = defaultdict(list)
    with (dest / "direct.tsv").open("w", encoding="utf-8") as direct:
        print(
            "group",
            "cut",
            "method",
            "code",
            "questions",
            "new-eights",
            sep="\t",
            file=direct,
        )
        for item in items:
            if not item.target:
                continue
            k = item.k
            for m, answer in item.outputs.items():
                seen = len(prompts[(k, m, answer)])
                record = Reuse(answer, seen, new_eights(index, item, answer))
                groups[("eligible", k, m)].append(record)
                key = k, item.p.i, m
                if key in grades:
                    group, grade, code = grades[key]
                    groups[(group, k, m)].append(record)
                    if grade >= 4:
                        groups[(group + "-detail", k, m)].append(record)
                    if grade == 5:
                        print(
                            group,
                            k,
                            m,
                            code,
                            seen,
                            int(record.new),
                            sep="\t",
                            file=direct,
                        )
    with (dest / "reuse.tsv").open("w", encoding="utf-8") as out:
        print(
            "group",
            "cut",
            "method",
            "n",
            "distinct",
            "mode-count",
            "repeated",
            "at-least-eight",
            "new-eights",
            "new-and-unique",
            sep="\t",
            file=out,
        )
        for key, records in sorted(groups.items()):
            freq = Counter(r.output for r in records)
            print(
                *key,
                len(records),
                len(freq),
                max(freq.values()),
                sum(r.questions > 1 for r in records),
                sum(len(content(r.output)) >= 8 for r in records),
                sum(r.new for r in records),
                sum(r.new and r.questions == 1 for r in records),
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--show", help="Inspect a display code from readings.tsv")
    group.add_argument(
        "--prefix",
        nargs=2,
        metavar=("TURN", "CUT"),
        help="Inspect a question turn and prefix length",
    )
    args = parser.parse_args()
    old = Index(DEST / "index")
    if args.show:
        show(old, args.show)
    elif args.prefix:
        changes(Training.load(), (args.prefix[0], int(args.prefix[1])))
    else:
        earlier = Training.load()
        count(old, earlier)
        changes(earlier)
