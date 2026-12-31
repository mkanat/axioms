"""File occurrence tests, then measure fixed offers after the original Q."""

from __future__ import annotations

import argparse
import csv
import subprocess
from bisect import bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import words
from ai.training.prose.joint.slot.check.masks import MASK
from ai.training.prose.joint.slot.check.pairing import PAIR
from ai.training.prose.joint.slot.check.pilot import JOINT, ROW, WORK
from ai.training.prose.joint.slot.pairing import Effect
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.slot.check.replay import Sequence


def write(root: Path, name: str, dest: Path) -> None:
    """Use just the training positions and the original ballots."""
    helper = dest.parent / "signed"
    code = Path(__file__).with_suffix(".cpp")
    subprocess.run(
        ["g++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", code, "-o", helper],
        check=True,
    )
    subprocess.run(
        [helper, root / "links/index", JOINT / "slot" / name / "observations", dest],
        check=True,
    )


def supported(counts: Sequence) -> bool:
    """Require two positive articles in both cells and zero in the two crosses."""
    return min(counts[:2]) >= 2 and not any(counts[2:])


def groups(n: int, bits: int) -> set[str]:
    """Keep the signed constraints separate from their single-row counterpart."""
    required = (1 << n) - 1
    nearest = bool(bits & 1)
    last_two = bool(bits & 8192)
    full = bool(bits & 4096)
    direct = bits & required == required
    reverse = (bits >> 4) & required == required
    order = (bits >> 8) & required == required
    keys = {
        "all",
        "all_signed" if direct else "signed_missing",
        "nearest" if nearest else "nearest_missing",
    }
    if full:
        keys.add("continuous")
    if direct and not full:
        keys.add("separate_only")
    if n >= 2 and nearest and not full:
        keys.add("primary_supported" if direct else "primary_missing")
    if last_two:
        keys.add("final_two")
        if n >= 3 and not full:
            keys.add("two_supported" if direct else "two_missing")
    if reverse:
        keys.add("reversed")
    if reverse != direct:
        keys.add("positive_only" if direct else "negative_only")
    if n >= 3 and order != direct:
        keys.add("original_only" if direct else "reordered_only")
    return keys


class Offer(NamedTuple):
    """Keep three approaches fixed and compare support for their original words."""

    i: int
    d: int
    x: int
    y: int
    z: int
    method: str
    f: int
    keys: set[str]
    rival: int = 0


def questions(r: Sequence, proof: Sequence, pair: Sequence) -> Iterator[Offer]:
    """Describe support without any hidden words, including the direct contrast."""
    i, _, d, _, x, y, z = r[:7]
    exact, every, other = r[8], r[12], r[48]
    if i != proof[0] or (exact and i != pair[0]):
        raise ValueError("Out-of-order evidence")
    if exact:
        first = groups(d - 1, proof[1])
        second = groups(d - 1, proof[2])
        for k, options in ((1, first), (9, second)):
            if supported(pair[k : k + 4]):
                options.add("specific")
                options.update(
                    "specific_" + scope
                    for scope in ("all_signed", "continuous", "signed_missing")
                    if scope in options
                )
        yield Offer(i, d, x, y, z, "exact", exact, first)
        yield Offer(i, d, x, y, z, "every", every, second)
        yield Offer(i, d, x, y, z, "both", exact, first & second, every)
    if other:
        shifted = groups(d - 1, proof[3])
        if not r[54] & 4:
            shifted.add("new_distance")
            if "all_signed" in shifted:
                shifted.add("new_distance_supported")
        yield Offer(i, d, x, y, z, "other", other, shifted)


def offers(name: str) -> Iterator[Offer]:
    """Join the three sources using only ordered decision numbers."""
    directory = JOINT / "slot" / name
    with (
        (directory / "observations").open("rb") as records,
        (directory / "pairing").open("rb") as counts,
        (WORK / f"{name}.signed").open("rb") as evidence,
    ):
        while row := records.read(ROW.size):
            frame = ROW.unpack(row)
            if not (frame[8] or frame[48]):
                continue
            proof = MASK.unpack(evidence.read(MASK.size))
            pair = PAIR.unpack(counts.read(PAIR.size)) if frame[8] else ()
            yield from questions(frame, proof, pair)
        if counts.read(1) or evidence.read(1):
            raise ValueError("Extra decision evidence")


class Scores:
    """Apply the held-out answer only after support for each offer is fixed."""

    def __init__(self, name: str, root: Path) -> None:
        """Map the shared literal and selected replies in their priority order."""
        split = "dev" if name == "pilot" else name
        base = root / "prose"
        path = base / split
        self.train = words(root / "links/index/text")
        self.starts = [p - j - 2 for j, p in enumerate(words(path / "starts"))]
        self.text = words(path / "text")
        self.pages = words(path / "pages")
        self.letters = (path / "letters").read_bytes()
        self.screen = words(base / "overlap" / f"{split}.rows")
        self.one = words(base / "literal" / f"{split}.one")
        folder = JOINT / "pilot" if name == "pilot" else JOINT
        self.ledgers = [words(folder / f"{split}.next")]
        if name != "pilot":
            self.ledgers.append(words(base / "literal" / f"{split}.strong_next"))
        self.head = [0] * len(self.ledgers)
        self.results: dict[tuple[str, ...], Effect] = {}

    def choice(self, i: int) -> int:
        """Keep all filed decisions, including ones equal to the fallback."""
        for k, data in enumerate(self.ledgers):
            j = self.head[k]
            while j < len(data) and data[j] < i:
                j += 7
            self.head[k] = j
            if j < len(data) and data[j] == i:
                return data[j + 1]
        source = self.one[8 * i + 5]
        if not source:
            raise ValueError("Missing literal answer")
        return self.train[source + 1]

    def include(self, case: Offer) -> None:
        """Mark each article's first offer within the corresponding evidence group."""
        r = bisect_right(self.starts, case.i) - 1
        wanted = self.text[case.i + r + 3]
        page = self.pages[r]
        scopes = ["all", "first"]
        lexical = (case.x, case.y, case.z, case.f)
        if case.rival:
            lexical += (case.rival,)
        if all(self.letters[k] for k in lexical):
            scopes.append("letters")
        if not any(self.screen[2 * r : 2 * r + 2]):
            scopes.append("clear")
        if self.one[case.i * 8] < case.d:
            scopes.append("new_xq")
        bases = (
            {"every": case.rival}
            if case.rival
            else {"donor": case.z, "combined": self.choice(case.i)}
        )
        for group in case.keys:
            for scope in scopes:
                for label, old in bases.items():
                    key = (case.method, group, scope, label)
                    row = self.results.setdefault(key, Effect())
                    if scope != "first" or row.article != page:
                        row.add(page, wanted, old, case.f)

    def save(self, dest: Path) -> None:
        """Write only supported scopes. An absent scope had no offers."""
        with dest.open("w", encoding="ascii", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "method",
                    "condition",
                    "scope",
                    "compared",
                    "n",
                    "pages",
                    "changed",
                    "before",
                    "after",
                    "gain",
                    "loss",
                    "up",
                    "down",
                ]
            )
            for key, cell in sorted(self.results.items()):
                writer.writerow([*key, *cell.result()])


def run(action: str, name: str) -> None:
    """Keep the independent rehearsal and larger partitions separate."""
    root = home(pilot=name == "pilot")
    WORK.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=WORK) as tmp:
        if action == "write":
            dest = Path(tmp) / f"{name}.signed"
            write(root, name, dest)
        else:
            dest = Path(tmp) / f"{name}.signed.tsv"
            scorer = Scores(name, root)
            for case in offers(name):
                scorer.include(case)
            scorer.save(dest)
        dest.replace(WORK / dest.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("write", "report"))
    parser.add_argument("partition", choices=("pilot", "dev", "test"))
    args = parser.parse_args()
    run(args.action, args.partition)
