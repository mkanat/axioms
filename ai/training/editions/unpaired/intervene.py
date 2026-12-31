"""Select a gain and a loss. Withhold one learned link, then restore one pair."""

from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.common import compile_study
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions
from ai.training.editions.unpaired.controls import Inventories, exchange, load
from ai.training.editions.unpaired.probe import (
    candidates,
    compile_votes,
    origins,
)
from ai.training.editions.unpaired.references import Truth
from ai.training.editions.unpaired.write.run import FIELDS, HEADER, compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.discover.common import Pair, Positions
    from ai.training.editions.unpaired.cohort import Words
    from ai.training.editions.unpaired.controls import Slot
    from ai.training.editions.unpaired.probe import Candidate, Origin, Request


class Evidence(NamedTuple):
    """Number of supporting intervals and combined word exposures."""

    support: int
    exposure: int


def profiles(align: Path) -> dict[Pair, Evidence]:
    """Use only learned origins accepted on the literal first pass."""
    result: dict[Pair, Evidence] = {}
    with (align / "first.counts").open(encoding="utf-8") as f:
        for line in f:
            x, y, a, b, used, _, _, n, *_ = line.split()
            if used == "1":
                result[(x, y)] = Evidence(int(n), int(a) + int(b))
    return result


def supporting_position(x: Words, y: Words, path: Positions, link: Pair) -> str:
    """Locate one equal signed displacement from an earlier or later origin."""
    u, v = link
    if u in y or v in x or u not in x or v not in y:
        return ""
    a = b = -1
    for c, d in (*path, (len(x), len(y))):
        for i in range(a + 1, c):
            if x[i] != u:
                continue
            for j in range(b + 1, d):
                if y[j] != v:
                    continue
                if i - a == j - b:
                    origin = "[Start]" if a == -1 else x[a]
                    return f"{i} {j} {origin} +{i - a}"
                if c - i == d - j:
                    origin = "[End]" if c == len(x) else x[c]
                    return f"{i} {j} {origin} {i - c}"
        a, b = c, d
    return ""


class Intervention(NamedTuple):
    """Effect of one training change on the set of paired texts and a reply."""

    treatment: str
    removed: int
    added: int
    present: bool
    alternative: bool
    answer: Words


@dataclass
class Replay:
    """Keep direct measurements separate from the post-score perturbations."""

    folder: Path
    temp: Path
    data: Inventories
    original: set[Slot]
    writer: Path
    search: Path
    profile: dict[Pair, Evidence]
    critical: dict[Slot, list[Origin]]

    @property
    def align(self) -> Path:
        """Use exactly the recorded anonymous inputs and learned links."""
        return self.folder / "align"

    @classmethod
    def start(cls, pair: str, temp: Path) -> Replay:
        """Compile the original search and writer and verify second rediscovery."""
        root = OUT / pair
        align = root / "align"
        replay = cls(
            root,
            temp,
            Inventories.open(root),
            set(load(align / "second.ids")),
            compile_program(temp),
            compile_study("audit_chain", temp),
            profiles(align),
            origins(align),
        )
        if replay.rediscover() != replay.original:
            raise ValueError("Pair membership changed during replay")
        for name in ("second.rows", "again.words", "second.counts"):
            if (temp / name).read_bytes() != (align / name).read_bytes():
                raise ValueError(f"Discovery replay changed {name}")
        return replay

    def rediscover(self, without: Pair | None = None) -> set[Slot]:
        """Suppress the word correspondence everywhere in a full new search."""
        subprocess.run(
            [
                self.search,
                self.align / "left.txt",
                self.align / "right.txt",
                self.align / "edge.words",
                self.temp,
                *(without or ()),
            ],
            check=True,
        )
        return {(i, j) for i, j, _ in associations(self.temp / "second.rows")}

    def answer(self, direction: str, request: Request, pairs: set[Slot]) -> Words:
        """Retrain the same writer from the altered texts and issue without keys."""
        if self.folder.name == direction:
            data, offered = self.data, sorted(pairs)
        else:
            data, offered = self.data.swap(), exchange(sorted(pairs))
        train = data.save(self.temp, "trial", offered)
        p = subprocess.run(
            [self.writer, train],
            input=request.prompt + "\n",
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
        header, line = p.stdout.splitlines()
        if header != HEADER.removesuffix("\n"):
            raise ValueError("Changed writer schema")
        return tuple(line.split("\t")[len(FIELDS)].split())

    def control_links(self, case: Candidate) -> Iterator[Pair]:
        """Match a remote link on support then exposure, requiring a real effect."""
        x, y = case.origin.pair
        unused = {
            source.link
            for needed in self.critical.values()
            for source in needed
            if set(source.link).isdisjoint(
                (
                    *self.data.left[x],
                    *self.data.right[y],
                    *case.request.source,
                    *case.request.target,
                )
            )
        }
        real = self.profile[case.origin.link]

        def distance(link: Pair) -> tuple[int, int, Pair]:
            profile = self.profile[link]
            return (
                abs(real.support - profile.support),
                abs(real.exposure - profile.exposure),
                link,
            )

        yield from sorted(unused, key=distance)

    def test(
        self, direction: str, case: Candidate
    ) -> tuple[Pair, list[Intervention]] | None:
        """Require the lost pair to make the difference at this scored opening."""
        request = case.request
        chosen = case.origin.pair
        logs: list[Intervention] = []

        def apply(name: str, offer: set[Slot]) -> Words:
            answer = self.answer(direction, request, offer)
            altered = any(
                (i, j) != chosen and (i == chosen[0] or j == chosen[1])
                for i, j in offer
            )
            logs.append(
                Intervention(
                    name,
                    len(self.original - offer),
                    len(offer - self.original),
                    chosen in offer,
                    altered,
                    answer,
                )
            )
            return answer

        if request.exact(apply("omit_pair", self.original - {chosen})) == request.exact(
            request.second
        ):
            return None
        if apply("replay", self.original) != request.second:
            raise ValueError("Original answer changed in the isolated replay")
        fresh = self.rediscover(case.origin.link)
        if chosen in fresh:
            raise ValueError("Pair survived without a necessary origin")
        removed = apply("omit_link", fresh)
        if request.exact(removed) == request.exact(request.second):
            return None
        if apply("restore_pair", fresh | {chosen}) != request.second:
            return None
        control = next(self.control_links(case))
        alternative = self.rediscover(control)
        if not self.original - alternative:
            raise ValueError("Control must also alter the recovered inventory")
        apply("omit_control", alternative)
        return control, logs


def location(t: Truth, pair: Slot) -> str:
    """Give the external references in discovery order for explanation only."""
    i, j = pair
    result = []
    for row in (t.left[i], t.right[j]):
        ref = t.rows[row].ref
        result.append(f"{ref.book} {ref.chapter}:{ref.verse}")
    return " / ".join(result)


def explain(
    replay: Replay, direction: str, case: Candidate, control: Pair
) -> Iterator[str]:
    """Recount actual equal displacements, then locate the downstream vote."""
    truth = Truth.restore(replay.folder.name, replay.data)
    link = case.origin.link
    profile = replay.profile[link]
    yield f"learned {' '.join(link)} {profile.support} {profile.exposure}"
    yield f"control {' '.join(control)} {replay.profile[control].support} {replay.profile[control].exposure}"
    n = 0
    for i, j, path in associations(replay.align / "first.rows"):
        x, y = replay.data.left[i], replay.data.right[j]
        pos = supporting_position(
            tuple(w for w in x if w.isalpha()),
            tuple(w for w in y if w.isalpha()),
            path,
            link,
        )
        if pos:
            n += 1
            if n <= 3:
                yield f"support {location(truth, (i, j))} {pos}"
    if n != profile.support:
        raise ValueError("Recounted link support differs")
    offered = load(OUT / direction / "slots" / "second.ids")
    vote = case.vote
    yield f"vote {vote.x} {vote.y} {' '.join(vote.consumed)} -> {' '.join(vote.offered)}"
    yield f"votes {len(vote.sites)}/{vote.total} depth {vote.depth} visible {vote.seen}"
    for r, i, j in vote.sites:
        a, b = offered[r]
        slot = (a, b) if direction == replay.folder.name else (b, a)
        if r == case.train and slot != case.origin.pair:
            raise ValueError("Training support does not match restored pairing")
        yield f"witness {location(truth, slot)} at {i} {j} chosen {int(r == case.train)}"
    a, b = case.origin.pair
    yield f"left {a} {' '.join(replay.data.left[a])}"
    yield f"right {b} {' '.join(replay.data.right[b])}"


def run(pair: str, attempts: int) -> None:
    """Record the search size and the first successful trace in each direction of effect."""
    with (
        TemporaryDirectory(dir=OUT) as tmp,
        (OUT / f"{pair}.trace.txt").open("w", encoding="utf-8") as record,
    ):
        root = Path(tmp)
        replay = Replay.start(pair, root)
        votes = compile_votes(root)
        readings = {
            d: candidates(d, votes, replay.critical) for d in directions((pair,))
        }
        for kind in ("gain", "loss"):
            ranked = [(d, c) for d, arms in readings.items() for c in arms[kind]]
            ranked.sort(key=lambda item: item[1].priority())
            print(kind, len(ranked), "candidate chains", file=record)
            print(pair, kind, len(ranked), flush=True)
            for number, (direction, case) in enumerate(ranked[:attempts], 1):
                r = case.request
                print(
                    "try",
                    number,
                    direction,
                    r.row,
                    r.k,
                    case.train,
                    *case.origin.link,
                    file=record,
                    flush=True,
                )
                result = replay.test(direction, case)
                if result is None:
                    continue
                control, logs = result
                print(
                    "selected",
                    direction,
                    r.address,
                    r.k,
                    "full" if r.full else "six",
                    int(r.clear),
                    int(r.novel),
                    file=record,
                )
                print("request", r.prompt, file=record)
                print("reference", *r.reference, file=record)
                print("first", *r.first, file=record)
                print("second", *r.second, file=record)
                for line in explain(replay, direction, case, control):
                    print(line, file=record)
                for what, lost, gained, present, other, answer in logs:
                    print(
                        what,
                        lost,
                        gained,
                        int(present),
                        int(other),
                        int(r.exact(answer)),
                        *answer,
                        file=record,
                    )
                break
            else:
                print("No qualifying trace among the attempts", file=record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pair", choices=(*PILOT, *TEST))
    parser.add_argument("--attempts", type=int, default=8)
    args = parser.parse_args()
    run(args.pair, args.attempts)
