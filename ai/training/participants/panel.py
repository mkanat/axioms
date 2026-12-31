"""Blind three operations on each unseen sentence and audit the exact readings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.participants.extract import OUT, ROOT
from ai.training.participants.positions import learn
from ai.training.participants.rewrite import KINDS, candidates, overview, uid

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions
    from ai.training.participants.rewrite import Example

FORWARD = ("linked", "separate", "letters")
EXTRA = ("role", "edges", "arbitrary")
REVERSE = ("linked", "separate")
GROUPS = (
    [("structured", False, g) for g in (*FORWARD, *EXTRA)]
    + [("structured", True, g) for g in REVERSE]
    + [("tatoeba", False, g) for g in FORWARD]
)
N = 24
BATCHES = 6
KEY = OUT / "keys.tsv"
RATINGS = Path(__file__).with_name("ratings.tsv")


def select(positions: Positions, source: str) -> Iterator[tuple[Example, str, str]]:
    """Read one source per group and never reuse a complete source sentence."""
    root = ROOT / source
    ids = (root / "test.ids").read_text(encoding="utf-8").splitlines()
    groups = (
        (root / "test.groups").read_text(encoding="utf-8").splitlines()
        if source == "tatoeba"
        else ids
    )
    owners = (
        (root / "test.owners").read_text(encoding="utf-8").splitlines()
        if source == "tatoeba"
        else ["-"] * len(ids)
    )
    pool = list(candidates(positions, source, "test"))
    overview(positions, pool, samples=False)
    pool.sort(key=lambda item: item.key())
    seen: set[str] = set()
    used: set[str] = set()
    for data, wide, category in GROUPS:
        if data != source:
            continue
        count = 0
        for candidate in pool:
            if candidate.wide != wide or candidate.stratum() != category:
                continue
            group = groups[candidate.row]
            original = candidate.original().casefold()
            if group in seen or original in used:
                continue
            seen.add(group)
            used.add(original)
            count += 1
            yield candidate, ids[candidate.row], owners[candidate.row]
            if count == N:
                break
        print("Selected", source, wide, category, count, flush=True)


def prepare() -> None:
    """Give each of the three edits of a source to different pairs of readers."""
    positions = learn()
    tasks: list[list[str]] = [[] for _ in range(BATCHES)]
    records = []
    identifiers: set[str] = set()
    inputs: set[str] = set()
    for source in ("structured", "tatoeba"):
        for s, item_id, owner in select(positions, source):
            question = s.original()
            if question in inputs:
                raise ValueError("Repeated source")
            i = len(inputs)
            inputs.add(question)
            fields = [
                source,
                item_id,
                owner,
                str(s.row),
                str(s.part.start),
                s.stratum(),
                "shorten" if s.wide else "expand",
                s.word.decode(),
                str(int(s.ending)),
            ]
            for k, mode in enumerate(KINDS):
                edit = s.display(positions, mode)
                display = question + "\t" + edit
                h = uid(display)
                if h in identifiers:
                    raise ValueError("Repeated display")
                identifiers.add(h)
                batch = 3 * (i % 2) + ((i // 2 + k) % 3)
                tasks[batch].append(f"{h}\t{display}")
                records.append("\t".join([h, str(batch), mode, *fields, display]))
    KEY.write_text("\n".join(records) + "\n", encoding="utf-8")
    print(len(inputs), len(records), sha256(KEY.read_bytes()).hexdigest())
    for i, task in enumerate(tasks):
        (OUT / f"read{i}.tsv").write_text(
            "\n".join(sorted(task)) + "\n", encoding="utf-8"
        )
        print("Batch", i, len(task))


def read(path: Path) -> dict[str, tuple[str, str]]:
    """Verify identifiers and allowed scores before joining readers to sources."""
    results: dict[str, tuple[str, str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        code, a, b = line.split("\t")
        if code in results or not {a, b} <= {"0", "1", "2", "?"}:
            raise ValueError(f"Duplicate or invalid grade {code}")
        results[code] = (a, b)
    return results


def combine(inputs: str, answers: str, batches: int, destination: Path) -> None:
    """Join the two original readings by their anonymous display identifiers."""
    rows: list[str] = []
    for i in range(batches):
        codes = [
            line.split("\t", 1)[0]
            for line in (OUT / f"{inputs}{i}.tsv")
            .read_text(encoding="utf-8")
            .splitlines()
        ]
        grades: list[list[str]] = []
        for label in "ab":
            path = OUT / f"{answers}{i}{label}.tsv"
            records = [
                line.split("\t")
                for line in path.read_text(encoding="utf-8").splitlines()
            ]
            if [code for code, _ in records] != codes:
                raise ValueError(f"Wrong IDs for {path}")
            grades.append([grade for _, grade in records])
        rows.extend(f"{h}\t{a}\t{b}" for h, a, b in zip(codes, *grades, strict=True))
    destination.write_text("\n".join(sorted(rows)) + "\n", encoding="utf-8")
    read(destination)


def score() -> None:
    """Require both readers to agree on naturalness or preservation for credit."""
    labels = read(RATINGS)
    tally: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)
    seen: set[str] = set()
    for line in KEY.read_text(encoding="utf-8").splitlines():
        code, _, method, source, _, owner, _, _, category, mode, _, _, display = (
            line.split("\t", 12)
        )
        if uid(display) != code or code in seen:
            raise ValueError("Changed display")
        seen.add(code)
        a, b = labels[code]
        for key in [
            (source, mode, category, method),
            (source, mode, category, "CK" if owner == "CK" else "other", method),
        ]:
            count = tally[key]
            count["n"] += 1
            count["natural"] += a in {"1", "2"} and b in {"1", "2"}
            count["kept"] += a == b == "2"
            count["uncertain"] += "?" in {a, b}
            count["agree"] += a == b
    if seen != labels.keys():
        raise ValueError("Unexpected ratings")
    print("Agreement", sum(a == b for a, b in labels.values()), "of", len(labels))
    for key, count in sorted(tally.items()):
        if len(key) == 4 or (key[0] == "tatoeba" and key[-1] == "both"):
            print(*key, dict(count))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    if parser.parse_args().prepare:
        prepare()
    else:
        score()
