"""Prepare anonymous packets and combine two independent readings of each distinct display."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST
from ai.training.dialogue.longer import METHODS, absent_lead, content, plans
from ai.training.dialogue.pairs import BASE, digest
from ai.training.dialogue.references import Training, close

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.dialogue.longer import Plan

MAX_PER_PACKET = 64
SIZE = {"main": 96, "challenge": 64}


def challenge(index: Index, t: Training, item: Plan) -> bool:
    """Identify literal novel joins with more distant spellings on both sides."""
    g = item.target
    return bool(
        g
        and "checked" in item.donors
        and not close(g.x, g.y)
        and g.x not in t.names
        and g.y not in t.names
        and absent_lead(index, item, "checked")
    )


def select(split: str, index: Index) -> Iterator[tuple[str, Plan]]:
    """Sample distinct questions and debates without looking at the generated fit."""
    t = Training.load()
    candidates = [
        item for item in plans(split, t) if item.target and item.p.prompt_clean
    ]
    debates: set[str] = set()
    turns: set[str] = set()
    for group, n in SIZE.items():
        for k in (8, 0):
            available = [
                item
                for item in candidates
                if item.k == k
                and item.p.debate not in debates
                and item.p.turn not in turns
                and (group == "main" or challenge(index, t, item))
            ]
            available.sort(
                key=lambda item, group=group, k=k: digest(f"{group}/{k}/{item.p.turn}")
            )
            used = 0
            for item in available:
                if item.p.debate in debates:
                    continue
                yield group, item
                debates.add(item.p.debate)
                turns.add(item.p.turn)
                used += 1
                if used >= n:
                    break
            print(group, k, used, "from", len(available), "eligible rows")


class Display(NamedTuple):
    """One context with one possible continuation and its hidden identity."""

    code: str
    group: str
    item: Plan
    methods: tuple[str, ...]
    answer: str

    def line(self) -> str:
        """Hide target evidence, role, source, author and conditions."""
        p = self.item.p
        prefix = " ".join(p.r[: self.item.k]) or "~"
        return "\t".join((self.code, " ".join(p.q), prefix, self.answer))


def assign(split: str, index: Index) -> Iterator[tuple[str, list[Display]]]:
    """Distribute the distinct displays of a question across separate packets."""
    buckets: dict[int, list[Display]] = defaultdict(list)
    for group, item in select(split, index):
        alternatives: dict[str, list[str]] = defaultdict(list)
        for name in METHODS:
            alternatives[" ".join(item.outputs[name])].append(name)
        n = len(METHODS)
        offset = int.from_bytes(digest("place/" + item.p.turn)) % n
        codes = {
            digest(f"view/{item.p.turn}/{item.k}/{answer}").hex()[:12]: answer
            for answer in alternatives
        }
        if len(codes) != len(alternatives):
            raise ValueError("Display code collision")
        for j, (code, answer) in enumerate(sorted(codes.items())):
            displayed = Display(code, group, item, tuple(alternatives[answer]), answer)
            buckets[(offset + j) % n].append(displayed)
    for number, bucket in sorted(buckets.items()):
        bucket.sort(key=lambda d: digest("order/" + d.code))
        for i in range(0, len(bucket), MAX_PER_PACKET):
            yield f"p{number:02d}{i // MAX_PER_PACKET}", bucket[i : i + MAX_PER_PACKET]


def prepare(split: str) -> None:
    """Write only the masked text used by a reader."""
    dest = BASE / "blind" / split
    dest.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    for name, packet in assign(split, Index(DEST / "index")):
        codes = {d.code for d in packet}
        if (
            seen & codes
            or len(codes) != len(packet)
            or len({d.item.p.turn for d in packet}) != len(packet)
        ):
            raise ValueError("Repeated display or question")
        seen.update(codes)
        (dest / f"{name}.txt").write_text(
            "".join(d.line() + "\n" for d in packet), encoding="utf-8"
        )
        print(name, len(packet))
    print(len(seen), "distinct displays")


class Reading(NamedTuple):
    """Preserve paired ratings at display level without copying source text."""

    packet: str
    code: str
    a: int
    b: int


def validate(reader: Reading) -> None:
    """Limit the ratings to the six allowed levels."""
    if not (0 <= reader.a <= 5 and 0 <= reader.b <= 5):
        raise ValueError(reader)


def collect(split: str) -> None:
    """Check every masked file, merge ratings, and retain an auditable code key."""
    dest = BASE / "blind" / split
    with (BASE / split / "readings.tsv").open("w", encoding="utf-8") as out:
        print("packet", "code", "a", "b", sep="\t", file=out)
        for name, packet in assign(split, Index(DEST / "index")):
            actual = (dest / f"{name}.txt").read_text(encoding="utf-8").splitlines()
            if actual != [d.line() for d in packet]:
                raise ValueError("Changed packet")
            answers = [
                (dest / f"{name}.{slot}.tsv").read_text(encoding="utf-8").splitlines()
                for slot in ("a", "b")
            ]
            for d, a, b in zip(packet, *answers, strict=True):
                ca, va = a.split("\t")
                cb, vb = b.split("\t")
                if ca != d.code or cb != d.code:
                    raise ValueError(name, d.code)
                r = Reading(name, d.code, int(va), int(vb))
                validate(r)
                print(*r, sep="\t", file=out)


def read(path: Path) -> Iterator[Reading]:
    """Read the saved scores without requiring a new round of judgments."""
    with path.open(encoding="utf-8") as stream:
        if next(stream).strip().split() != ["packet", "code", "a", "b"]:
            raise ValueError("Bad heading")
        for line in stream:
            packet, code, a, b = line.split()
            r = Reading(packet, code, int(a), int(b))
            validate(r)
            yield r


@dataclass
class Scores:
    """Aggregate one transcript version per prompt, taking the lower grade."""

    by_prompt: dict[tuple[str, int, int], dict[str, int]]
    breakdown: dict[tuple[str, int, str], Counter[str]]
    agreement: Counter[str]

    def add(self, index: Index, d: Display, r: Reading) -> None:
        """Keep duplicate text under each method that produced it."""
        self.agreement["displays"] += 1
        self.agreement["same"] += r.a == r.b
        for h in range(1, 6):
            self.agreement[f"agree{h}"] += (r.a >= h) == (r.b >= h)
        value = min(r.a, r.b)
        prompt = d.item
        g = prompt.target
        if not g:
            raise ValueError("Inactive prompt")
        for method in d.methods:
            self.by_prompt[(d.group, prompt.k, prompt.p.i)][method] = value
            counts = self.breakdown[(d.group, prompt.k, method)]
            counts["n"] += 1
            for h in range(1, 6):
                counts[str(h)] += value >= h
            if value >= 4:
                words = content(prompt.outputs[method])
                counts["new-full"] += bool(words) and not index.contains(
                    index.encode(words)
                )
                counts["new-lead"] += len(words) >= g.d and absent_lead(
                    index, prompt, method
                )
                codes = index.encode(words)
                counts["no-old-eight"] += len(codes) >= 8 and not any(
                    index.contains(codes[j : j + 8]) for j in range(len(codes) - 7)
                )
                counts["joined"] += method in prompt.donors

    def save(self, dest: Path) -> None:
        """Compare like prompts and disclose exact disagreement counts."""
        with (dest / "grades.tsv").open("w", encoding="utf-8") as out:
            metrics = (
                "n",
                "1",
                "2",
                "3",
                "4",
                "5",
                "new-full",
                "new-lead",
                "no-old-eight",
                "joined",
            )
            print("group", "cut", "method", *metrics, sep="\t", file=out)
            for names, c in sorted(self.breakdown.items()):
                print(*names, *(c[k] for k in metrics), sep="\t", file=out)
        with (dest / "agreement.tsv").open("w", encoding="utf-8") as out:
            for name, count in sorted(self.agreement.items()):
                print(name, count, sep="\t", file=out)
        with (dest / "contrasts.tsv").open("w", encoding="utf-8") as out:
            print(
                "group",
                "cut",
                "method",
                "control",
                "threshold",
                "wins",
                "losses",
                sep="\t",
                file=out,
            )
            for group, cut in product(SIZE, (0, 8)):
                ratings = [
                    v
                    for (g, k, _), v in self.by_prompt.items()
                    if g == group and k == cut
                ]
                for method, control, threshold in product(
                    ("narrow", "wide", "splice", "checked"), METHODS, (2, 4, 5)
                ):
                    if method == control:
                        continue
                    wins = sum(v[method] >= threshold > v[control] for v in ratings)
                    losses = sum(v[control] >= threshold > v[method] for v in ratings)
                    print(
                        group,
                        cut,
                        method,
                        control,
                        threshold,
                        wins,
                        losses,
                        sep="\t",
                        file=out,
                    )


def report(split: str, scores: Path) -> None:
    """Re-create the assignment and summarize previously saved grades."""
    index = Index(DEST / "index")
    result = Scores(defaultdict(dict), defaultdict(Counter), Counter())
    inputs = read(scores)
    for name, packet in assign(split, index):
        for display in packet:
            r = next(inputs)
            if r.packet != name or r.code != display.code:
                raise ValueError("Unknown display")
            result.add(index, display, r)
    if next(inputs, None) is not None:
        raise ValueError("Extra readings")
    result.save(BASE / split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("mode", choices=("prepare", "collect", "report"))
    parser.add_argument("--scores")
    options = parser.parse_args()
    if options.mode == "prepare":
        prepare(options.split)
    elif options.mode == "collect":
        collect(options.split)
    else:
        report(
            options.split,
            Path(options.scores)
            if options.scores
            else BASE / options.split / "readings.tsv",
        )
