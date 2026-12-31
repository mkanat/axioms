"""Freeze cut selections and one-way rewrites before reading reference answers."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.panels import load
from ai.training.movement_letters.rotations.model import (
    OPPOSITE,
    Cuts,
    Evidence,
    render,
    rotations,
)
from ai.training.movement_letters.rotations.samples import (
    Pair,
    discover,
    projected_answers,
    prompts,
    training_pairs,
)
from ai.training.questions.panel import fingerprint

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.movement_letters.motions import Rotation


class Trial(NamedTuple):
    """One input with predictions and its partner or later panel lookup ID."""

    prompt: str
    replies: dict[str, str]
    target: str
    omitted: tuple[str, ...] = ()
    supported: bool = False


type Series = dict[tuple[str, str, str], list[Trial]]
type Choices = dict[Pair, dict[str, Cuts]]
type Table = list[list[str | int]]


def bodies(rows: Cuts) -> set[str]:
    """Ignore the terminal when excluding a complete body."""
    return {c.first(end) + c.tail for c in rows for end in OPPOSITE}


def exclusions(
    rows: Cuts, initial: str = ""
) -> Iterator[tuple[tuple[str, ...], Cuts, Evidence]]:
    """Remove whole combinations or first spellings plus any shared full bodies."""
    groups: dict[tuple[str, ...], list[Rotation]] = defaultdict(list)
    spellings = {cut: bodies((cut,)) for cut in rows}
    for cut in rows:
        key = (cut.opening, cut.head)
        if initial:
            key = (cut.opening if initial == "." else cut.head,)
        groups[key].append(cut)
    for key, group in groups.items():
        held = tuple(group)
        excluded = bodies(held)
        evidence = Evidence.learn(
            c
            for c in rows
            if (key[0] not in c[:2] if initial else c[:2] != key)
            and excluded.isdisjoint(spellings[c])
        )
        yield key, held, evidence


def withhold(rows: Cuts, series: Series) -> None:
    """Pass a single body and its mark to each writer, concealing both cut positions."""
    for key, held, evidence in exclusions(rows):
        for end, target in OPPOSITE.items():
            for cut in held:
                prompt = render(cut, end)
                series[("combination", "train", end)].append(
                    Trial(
                        prompt,
                        evidence.write(prompt),
                        render(cut, target),
                        key,
                        evidence.accepts(cut),
                    )
                )
    for end, target in OPPOSITE.items():
        for key, held, evidence in exclusions(rows, end):
            for cut in held:
                supported = (
                    cut.head in evidence.roles.heads
                    if end == "."
                    else cut.opening in evidence.roles.openings
                )
                prompt = render(cut, end)
                series[("first", "train", end)].append(
                    Trial(
                        prompt,
                        evidence.infer(prompt),
                        render(cut, target),
                        key,
                        supported,
                    )
                )


def prepare() -> tuple[Cuts, dict[str, Choices], Series]:
    """Predict from unspaced letters, keeping partner and panel tests separate."""
    training = training_pairs()
    rows = tuple(p.options[0] for p in training if len(p.options) == 1)
    learned = Evidence.learn(rows)
    series: Series = defaultdict(list)
    withhold(rows, series)
    decisions = {}
    for split in ("train", "dev", "test"):
        pairs = training if split == "train" else discover(split)
        decisions[split] = {p: learned.select(p.options) for p in pairs}
        if split != "train":
            for p in pairs:
                for end, target in OPPOSITE.items():
                    prompt = render(p.options[0], end)
                    answer = render(p.options[0], target)
                    series[("partner", split, end)].append(
                        Trial(prompt, learned.write(prompt), answer)
                    )
    for source, uid, prompt in prompts():
        replies = learned.write(prompt) | learned.infer(prompt)
        series[("panel", source, prompt[-1])].append(Trial(prompt, replies, uid))
    return rows, decisions, series


def freeze(out: Path, decisions: dict[str, Choices], series: Series) -> None:
    """Commit to every prompt, candidate selection and reply without distributing text."""
    data: dict[str, object] = {
        "cuts-" + k: list(v.items()) for k, v in decisions.items()
    }
    data.update({"-".join(k): v for k, v in series.items()})
    with (out / "decisions.sha256").open("w", encoding="ascii") as check:
        for name, items in sorted(data.items()):
            raw = json.dumps(items, sort_keys=True, separators=(",", ":"))
            print(sha256(raw.encode("ascii")).hexdigest(), name, file=check)


def save(out: Path, name: str, columns: str, records: Table) -> None:
    """Publish only aggregate outcomes."""
    with (out / name).open("w", encoding="ascii", newline="") as data:
        writer = csv.writer(data, delimiter="\t", lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(records)


def cut_tables(out: Path, rows: Cuts, decisions: dict[str, Choices]) -> None:
    """Audit both edge pairs, including ambiguous cases with no valid answer."""
    characteristics: Table = []
    scores: Table = []
    train_ids = {
        uid for p in decisions["train"] if len(p.options) == 1 for uid in p[:2]
    }
    train_bodies = bodies(rows)
    for split, choices in decisions.items():
        valid = projected_answers(split, list(choices))
        samples = {
            "unique": [p for p in choices if len(p.options) == 1],
            "ambiguous": [p for p in choices if len(p.options) > 1],
        }
        if split == "train":
            samples["other"] = [
                p
                for p in samples["ambiguous"]
                if len(valid[p]) != 1 or valid[p][0][:2] != ("this", "is")
            ]
        for kind, pairs in samples.items():
            ids = {uid for p in pairs for uid in p[:2]}
            texts = bodies(tuple(p.options[0] for p in pairs))
            exchanges = Counter(valid[p][0][:2] for p in pairs if len(valid[p]) == 1)
            characteristics.append(
                [
                    split,
                    kind,
                    len(pairs),
                    len(ids),
                    len(ids & train_ids),
                    len(texts),
                    len(texts & train_bodies),
                    sum(not valid[p] for p in pairs),
                    sum(len(valid[p]) == 1 for p in pairs),
                    sum(len(valid[p]) > 1 for p in pairs),
                    len(exchanges),
                    exchanges[("this", "is")],
                    max(exchanges.values(), default=0),
                ]
            )
            if kind == "unique" or not pairs:
                continue
            for method in choices[pairs[0]]:
                selected = [
                    (choices[p][method], valid[p]) for p in pairs if choices[p][method]
                ]
                ties = sum(len(c) > 1 for c, _ in selected)
                hits = sum(len(c) == 1 and c[0] in v for c, v in selected)
                credit = sum(len(set(c).intersection(v)) / len(c) for c, v in selected)
                scores.append(
                    [
                        split,
                        kind,
                        method,
                        len(pairs),
                        len(selected),
                        ties,
                        hits,
                        f"{credit:.6f}",
                    ]
                )
    save(
        out,
        "pairs.tsv",
        "split kind pairs ids reused_ids bodies reused_bodies no_valid one_valid several_valid exchanges this_is largest",
        characteristics,
    )
    save(
        out,
        "cuts.tsv",
        "split kind method pairs offered ties exact_single fractional",
        scores,
    )


def writing_table(out: Path, series: Series) -> None:
    """Score full projected strings and count abstentions in each denominator."""
    refs = {"tatoeba": load("test"), "transfer": load("transfer")}
    results: Table = []
    for (task, source, end), trials in sorted(series.items()):
        n = len(trials)
        if task == "panel":
            answers = refs["tatoeba" if source == "tatoeba" else "transfer"]
            agreed = {
                i: answers[t.target].string
                for i, t in enumerate(trials)
                if answers[t.target].accepted
            }
            declines = {i for i, t in enumerate(trials) if answers[t.target].rejected}
            reachable = sum(
                any(
                    fingerprint((render(c, OPPOSITE[end]),)) == answer
                    for c in rotations(trials[i].prompt)
                )
                for i, answer in agreed.items()
            )
        else:
            agreed = {i: fingerprint((t.target,)) for i, t in enumerate(trials)}
            declines: set[int] = set()
            reachable = n
        groups = Counter(t.omitted for t in trials if t.omitted)
        supported = {i for i, t in enumerate(trials) if t.supported}
        exact = {
            method: {
                i
                for i, answer in agreed.items()
                if fingerprint((trials[i].replies[method],)) == answer
            }
            for method in trials[0].replies
        }
        base = {"first": "either", "combination": "pooled"}.get(task, "seen")
        for method, hits in exact.items():
            offered = {i for i, t in enumerate(trials) if t.replies[method]}
            correct = Counter(trials[i].omitted for i in hits)
            rate = (
                mean(correct[g] / size for g, size in groups.items()) if groups else 0.0
            )
            results.append(
                [
                    task,
                    source,
                    end,
                    method,
                    n,
                    len(offered),
                    len(agreed),
                    len(offered & agreed.keys()),
                    reachable,
                    len(hits),
                    len(declines),
                    len(declines & offered),
                    len(groups) if groups else "-",
                    f"{rate:.6f}" if groups else "-",
                    len(supported) if groups else "-",
                    len(hits & supported) if groups else "-",
                    base,
                    len(hits - exact[base]),
                    len(exact[base] - hits),
                ]
            )
    save(
        out,
        "writing.tsv",
        "task split input method n offered agreed agreed_offered reachable exact declined declined_offered groups macro supported supported_exact baseline gains losses",
        results,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--predict-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    training_rows, selections, trials = prepare()
    freeze(args.out, selections, trials)
    if not args.predict_only:
        cut_tables(args.out, training_rows, selections)
        writing_table(args.out, trials)
