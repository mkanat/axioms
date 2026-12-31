"""Remove individual cross-book witnesses for a word absent from the visible request."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired import probe
from ai.training.editions.unpaired.controls import load
from ai.training.editions.unpaired.parts.design import OUT, PAIRS, trials
from ai.training.editions.unpaired.parts.run import jobs
from ai.training.editions.unpaired.write.reference import evaluation
from ai.training.editions.unpaired.write.run import FIELDS, HEADER

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.corpus.editions.lookup import Ref
    from ai.training.editions.unpaired.cohort import Pair, Words
    from ai.training.editions.unpaired.parts.run import Job


class Attempt(NamedTuple):
    """One gain or loss against rotating the same targets."""

    index: int
    prompt: str
    words: Words
    other: str
    answer: str

    @property
    def gain(self) -> bool:
        """Check only the next word, even if the rest of the answer is wrong."""
        return self.words[0] == self.answer


def changed(job: Job) -> Iterator[Attempt]:
    """Find lexical changes on clear passages with a nonempty opening."""
    rows = evaluation(job.root / "evaluation.tsv")
    with (
        (job.root / "positions.tsv").open(encoding="ascii") as positions,
        job.requests.open(encoding="utf-8") as prompts,
        job.ledger("remote").open(encoding="utf-8") as first,
        job.ledger("remote_shuffle").open(encoding="utf-8") as second,
    ):
        if next(first) != HEADER or next(second) != HEADER:
            raise ValueError("Unexpected columns")
        stream = zip(positions, prompts, first, second, strict=True)
        for index, (position, prompt, candidate, rotated) in enumerate(stream):
            i, k, clear, _ = map(int, position.split())
            row = rows[i]
            if not clear or not k or k >= len(row.y) or not row.y[k][0].isalnum():
                continue
            offered = tuple(candidate.split("\t")[len(FIELDS)].split())
            w = offered[0]
            if not w[0].isalnum() or w in row.x or w in row.y[:k]:
                continue
            other = rotated.split("\t")[len(FIELDS)].split()[0]
            if (w == row.y[k]) != (other == row.y[k]):
                yield Attempt(index, prompt.rstrip("\n"), offered, other, row.y[k])


def witnesses(case: Attempt, result: probe.Reply) -> probe.Vote | None:
    """Require exactly two voting sites in different proposed training pairs."""
    if result.words != case.words:
        raise ValueError("Independent response does not match the sealed words")
    k = len(case.prompt.split("\t")[1].split())
    for vote in result.votes:
        if vote.y + vote.seen == k and len(vote.sites) == 2:
            if vote.offered[vote.seen] != case.words[0]:
                raise ValueError("Wrong proposed word")
            return vote if vote.sites[0][0] != vote.sites[1][0] else None
    return None


def controls(lines: list[str], vote: probe.Vote) -> list[int]:
    """Choose two other pairs with close lengths on both sides, without replacement."""
    sizes = [tuple(len(part.split()) for part in row.split("\t")) for row in lines]
    taken = {i for i, _, _ in vote.sites}
    selected: list[int] = []
    for witness, _, _ in vote.sites:
        a, b = sizes[witness]
        _, i = min(
            (abs(x - a) + abs(y - b), i)
            for i, (x, y) in enumerate(sizes)
            if i not in taken
        )
        taken.add(i)
        selected.append(i)
    return selected


def omit(command: Path, rows: list[str], skip: int, prompt: str) -> str:
    """Rebuild the entire writer, withholding just one proposed training pair."""
    reduced = command.parent / "reduced.tsv"
    with reduced.open("w", encoding="utf-8") as f:
        f.writelines(rows[:skip])
        f.writelines(rows[skip + 1 :])
    return probe.recount(command, reduced, [prompt])[0].words[0]


def inspect(
    command: Path,
    job: Job,
    refs: list[tuple[Ref, Ref]],
    record: tuple[Attempt, probe.Vote],
    out: TextIO,
) -> None:
    """Check the cited intervals and reissue the same prompt after each omission."""
    event, vote = record
    rows = job.train("remote").read_text(encoding="utf-8").splitlines(keepends=True)
    for site, alternative in zip(vote.sites, controls(rows, vote), strict=True):
        row, x, y = site
        a, b = ((*s.split(), "[End]") for s in rows[row].split("\t"))
        if (
            a[x : x + len(vote.consumed)] != vote.consumed
            or b[y : y + len(vote.offered)] != vote.offered
        ):
            raise ValueError("Site does not give the proposed exchange")
        print(
            job.direction,
            job.out.parents[1].name,
            event.index,
            "gain" if event.gain else "loss",
            event.words[0],
            event.other,
            event.answer,
            " ".join(vote.consumed),
            " ".join(vote.offered),
            vote.seen,
            vote.total,
            vote.depth,
            row,
            x,
            y,
            *(" ".join(map(str, r)) for r in refs[row]),
            omit(command, rows, row, event.prompt),
            alternative,
            omit(command, rows, alternative, event.prompt),
            sep="\t",
            file=out,
        )


def sample(command: Path, job: Job, refs: list[tuple[Ref, Ref]], out: TextIO) -> None:
    """Use a fixed visible-text order and at most six distinct exchanges per outcome."""
    events = sorted(changed(job), key=lambda e: sha256(e.prompt.encode()).digest())
    replay = probe.recount(command, job.train("remote"), [e.prompt for e in events])
    groups: dict[bool, dict[Pair, tuple[Attempt, probe.Vote]]] = {True: {}, False: {}}
    for event, reply in zip(events, replay, strict=True):
        vote = witnesses(event, reply)
        if vote:
            groups[event.gain].setdefault((vote.consumed, vote.offered), (event, vote))
    for gain, offers in groups.items():
        selected = list(offers.values())[:6]
        for record in selected:
            inspect(command, job, refs, record, out)
        print(
            job.direction,
            job.out.parents[1].name,
            "gain" if gain else "loss",
            sum(e.gain == gain for e in events),
            len(offers),
            len(selected),
            flush=True,
        )


def trace(pair: str) -> None:
    """Use only the disjoint-book trials after the four-word exclusion."""
    base = OUT / pair
    with (
        TemporaryDirectory(dir=base) as work,
        (base / "trace.tsv").open("w", encoding="utf-8") as out,
    ):
        program = probe.compile_votes(Path(work))
        print(
            "direction trial request kind issued shuffled target consume offer seen total depth row x y source destination without control placebo".replace(
                " ", "\t"
            ),
            file=out,
        )
        for case, left, right in trials(pair):
            if case.unit != "books" or case.quarters:
                continue
            for given, job in jobs(pair):
                if given == case:
                    slots = load(job.out.parent / "slots" / "remote.ids")
                    a, b = (left, right) if pair == job.direction else (right, left)
                    sample(
                        program, job, [(a.refs[i], b.refs[j]) for i, j in slots], out
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=PAIRS)
    trace(PAIRS[parser.parse_args().group])
