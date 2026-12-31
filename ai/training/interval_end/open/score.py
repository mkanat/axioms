"""Join the sealed ledgers to the references and compare every rule on identical prompts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.open.chain import Census, chained, verify
from ai.training.interval_end.open.scan import (
    DEST,
    HEADER,
    PANELS,
    RECORD,
    RIVALS,
    SAMPLE,
    Evidence,
    group,
    keep,
    requests,
)
from ai.training.interval_end.open.write import RULES, RUNS
from ai.training.interval_end.population import document
from ai.training.interval_end.score import Delta
from ai.training.interval_end.traces import decode, encode, repeated

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.interval_end.open.chain import Hits
    from ai.training.interval_end.population import Document


class Case(NamedTuple):
    """One tested opening and its independently written proposals."""

    row: int
    p: int
    given: list[int]
    target: int
    local: int
    width: int
    kind: str
    answers: dict[str, int]
    evidence: dict[str, Evidence]
    long_width: int
    full: bool

    def answer(self, rule: str) -> int:
        """Unopposed local decisions also count toward every rule's total."""
        return self.answers.get(rule, self.local)


def unpack(stats: tuple[int, ...]) -> tuple[dict[str, int], dict[str, Evidence], int]:
    """Decode the sparse method predictions and origin records."""
    n = len(RULES)
    answers = dict(zip(RULES, stats[:n], strict=True))
    answers["exact"] = stats[n + 1]
    pos = n + 2
    origins = {}
    for j, name in enumerate(RIVALS):
        begin = pos + j * 7
        origins[name] = Evidence(*stats[begin : begin + 7])
    return answers, origins, stats[n]


def cases(folder: Path, doc: Document) -> Iterator[Case]:
    """Recover every coordinate and check that continuation sampling used no answers."""
    data = (folder / (doc.name + ".bin")).read_bytes()
    start = 0
    for i, (row, p, given) in enumerate(requests(doc)):
        entry: tuple[int, ...] = HEADER.unpack_from(data, start)
        start += HEADER.size
        if (row, p, given[-1]) != entry[:3]:
            raise ValueError("Different book or prompt")
        local, width, active, full = entry[3:]
        answers: dict[str, int] = {}
        origins: dict[str, Evidence] = {}
        longest = width
        if active:
            answers, origins, longest = unpack(RECORD.unpack_from(data, start))
            start += RECORD.size
            if answers["local"] != local:
                raise ValueError("Local predictions disagree")
        if bool(full) != (
            i % SAMPLE == 0
            or (bool(answers) and any(answers[m] != local for m in RIVALS))
        ):
            raise ValueError("Incorrect continuation sample")
        kind = "word" if doc.alphabetic[row][p - 1] else "mark"
        line = doc.rows[row]
        yield Case(
            row,
            p,
            given,
            line[p] if p < len(line) else 0,
            local,
            width,
            kind if given[-1] > 0 else "unknown",
            answers,
            origins,
            longest,
            bool(full),
        )
    if start != len(data):
        raise ValueError("Unused first-position records")


@dataclass(slots=True)
class Total:
    """Count only disagreements explicitly. Every other rule keeps the local hit."""

    n: int = 0
    correct: int = 0
    changes: dict[str, Delta] = field(default_factory=lambda: defaultdict(Delta))

    def add(self, q: Case) -> None:
        """Use all cases in a group, even when every proposal misses."""
        self.n += 1
        base = q.local == q.target
        self.correct += base
        for name, answer in q.answers.items():
            if answer != q.local:
                self.changes[name].add(correct=answer == q.target, base=base)


@dataclass(slots=True)
class Runs:
    """Keep both the first-position disagreements and differences later in the output."""

    n: int = 0
    correct: Counter[int] = field(default_factory=Counter)
    changed: int = 0
    later: int = 0
    loops: int = 0

    def add(self, t: list[int], ref: list[int], base: list[int]) -> None:
        """Count a correctly matched early End as a complete answer."""
        self.n += 1
        self.changed += t != base
        self.later += t != base and t[0] == base[0]
        self.loops += repeated(t)
        for k in (1, 2, 3, 6):
            self.correct[k] += t[:k] == ref[:k]


def labels(q: Case) -> Iterator[str]:
    """Use support for the complete proposal and exact distance since z as diagnostics."""
    if q.kind != "word" or not q.answers:
        return
    a = q.answers
    if a["pending"] != a["closed"] and q.local not in {a["pending"], a["closed"]}:
        yield "conflict"
    if a["guard"] != a["joint"]:
        yield "objection"
    for name in RIVALS:
        if a[name] == q.local:
            continue
        yield name
        e = q.evidence[name]
        yield name + (
            "/missing" if e.exact < 0 else "/positive" if e.exact else "/negative"
        )
        yield name + f"/age{e.age}"
        if e.age > 0:
            yield name + "/later"
        if q.long_width > 3:
            yield name + "/long"


def read_runs(q: Case, source: TextIO) -> dict[str, list[int]]:
    """Verify that each run starts from its own single-step prediction."""
    row, p, *encoded = next(source).split()
    if (int(row), int(p)) != (q.row, q.p):
        raise ValueError("Invalid rollout coordinate")
    result = {}
    for name, field_text in zip(RUNS, encoded, strict=True):
        words = decode(field_text)
        if (
            words[0] != q.answer(name)
            or len(words) > 6
            or (len(words) < 6 and words[-1] > 0)
            or any(t <= 0 for t in words[:-1])
        ):
            raise ValueError("Invalid output")
        result[name] = words
    return result


def selections(q: Case, i: int) -> Iterator[str]:
    """Measure systematic and event-selected prompts separately."""
    if i % SAMPLE == 0:
        yield "sample"
        yield "sample/" + q.kind
    if q.kind == "word":
        for rule in RIVALS:
            if q.answer(rule) != q.local:
                yield rule
                if q.evidence[rule].age > 0:
                    yield rule + "/later"


class Score:
    """Preserve the denominators including prompts where only the local answer was used."""

    def __init__(self, tab: Index) -> None:
        """Hold small paired totals, writing larger sets of events directly to disk."""
        self.tab = tab
        self.census = Census()
        self.first: dict[str, Total] = defaultdict(Total)
        self.roll: dict[tuple[str, str], Runs] = defaultdict(Runs)

    def changed(self, book: str, q: Case, out: TextIO) -> None:
        """Retain the whole origin, including any tail that had already been written."""
        for rule in RIVALS:
            t = q.answer(rule)
            if t == q.local:
                continue
            e = q.evidence[rule]
            span = q.given[-(e.width + e.d + e.age) :]
            unknown = (
                q.kind == "word"
                and t > 0
                and self.tab.words[t].isalpha()
                and not self.tab.contains([q.given[-1], t])
            )
            if unknown:
                self.first[rule + "/new"].add(q)
            print(
                book,
                q.row,
                q.p,
                q.kind,
                rule,
                q.local,
                t,
                q.target,
                q.width,
                q.long_width,
                q.answers["exact"],
                int(unknown),
                encode(span),
                *e,
                sep="\t",
                file=out,
            )

    def run(self, doc: Document, i: int, q: Case, f: TextIO, hits: Hits) -> None:
        """Score each generated path against exactly the same suffix."""
        runs = read_runs(q, f)
        ref = doc.rows[q.row][q.p : q.p + 6]
        groups = list(selections(q, i))
        if len(ref) < 6:
            ref.append(0)
        else:
            complete = [g + "/full" for g in groups]
            if len(doc.rows) <= 10 * q.row < 9 * len(doc.rows):
                groups.extend(g + "/middle" for g in complete)
            groups.extend(complete)
        verify(runs, ref, hits)
        for group_name in groups:
            for name, tokens in runs.items():
                self.roll[(group_name, name)].add(tokens, ref, runs["local"])

    def score(self, doc: Document, folder: Path, out: TextIO) -> int:
        """Read one verified book and return its request count."""
        n = 0
        with (folder / (doc.name + ".runs")).open(encoding="utf-8") as f:
            for i, (q, hits) in enumerate(chained(cases(folder, doc))):
                self.census.add(doc, q, hits)
                self.first["all"].add(q)
                self.first[q.kind].add(q)
                if q.kind == "word":
                    self.first[doc.name].add(q)
                if q.answers:
                    self.changed(doc.name, q, out)
                    for subset in labels(q):
                        self.first[subset].add(q)
                if q.full:
                    self.run(doc, i, q, f, hits)
                n += 1
            if f.read():
                raise ValueError("Unused rolls")
        return n

    def save(self, folder: Path) -> None:
        """Expose signs and changes as well as exact counts."""
        with (folder / "first.tsv").open("w", encoding="utf-8") as f:
            print(
                "group",
                "rule",
                "n",
                "hits",
                "changed",
                "gained",
                "lost",
                "net",
                sep="\t",
                file=f,
            )
            for group_name, counts in sorted(self.first.items()):
                for method in (*RULES, "exact"):
                    diff = counts.changes[method]
                    net = diff.gained - diff.lost
                    print(
                        group_name,
                        method,
                        counts.n,
                        counts.correct + net,
                        diff.changed,
                        diff.gained,
                        diff.lost,
                        net,
                        sep="\t",
                        file=f,
                    )
        with (folder / "runs.tsv").open("w", encoding="utf-8") as f:
            print(
                "group",
                "rule",
                "n",
                "changed",
                "later",
                "loops",
                "one",
                "two",
                "three",
                "six",
                sep="\t",
                file=f,
            )
            for (tag, name), count in sorted(self.roll.items()):
                print(
                    tag,
                    name,
                    count.n,
                    count.changed,
                    count.later,
                    count.loops,
                    *(count.correct[j] for j in (1, 2, 3, 6)),
                    sep="\t",
                    file=f,
                )


def evaluate(panel: str) -> None:
    """Verify the complete submission order before reading the screened books."""
    folder = DEST / panel
    files = (folder / "requests.tsv").read_text(encoding="utf-8").splitlines()
    expected = {name: int(n) for name, n in (s.split() for s in files)}
    if list(expected) != group(panel):
        raise ValueError("Missing prediction file")
    score = Score(Index(HERE))
    with (folder / "events.tsv").open("w", encoding="utf-8") as out:
        print(
            "book",
            "row",
            "p",
            "kind",
            "rule",
            "local",
            "written",
            "actual",
            "local_width",
            "exact_width",
            "longer",
            "new",
            "span",
            *Evidence._fields,
            sep="\t",
            file=out,
        )
        for name in keep(panel):
            if score.score(document(score.tab, name), folder, out) != expected[name]:
                raise ValueError("Missing book positions")
    score.save(folder)
    score.census.save(folder)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("dev", *PANELS))
    evaluate(cli.parse_args().panel)
