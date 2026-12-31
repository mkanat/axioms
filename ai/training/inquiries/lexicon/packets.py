"""Make two blind readings per unordered lexical pair without repeating words."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.lexicon.read import FOLDER, TURNS, table

if TYPE_CHECKING:
    from collections.abc import Iterable

type Pair = tuple[str, str]

CONTROLS = {
    "F": (
        ("desk", "desks"),
        ("go", "went"),
        ("give", "gave"),
        ("aim", "aims"),
        ("walk", "walked"),
    ),
    "S": (
        ("start", "begin"),
        ("purchase", "buy"),
        ("assist", "help"),
        ("quick", "rapid"),
        ("shut", "close"),
    ),
    "O": (
        ("early", "late"),
        ("empty", "full"),
        ("accept", "reject"),
        ("win", "lose"),
        ("hot", "cold"),
    ),
    "R": (
        ("doctor", "hospital"),
        ("feather", "bird"),
        ("book", "author"),
        ("hammer", "nail"),
        ("piano", "music"),
    ),
    "U": (
        ("banana", "parliament"),
        ("ribbon", "algebra"),
        ("clock", "avocado"),
        ("squirrel", "aperture"),
        ("fraction", "sofa"),
    ),
}
CONTRAST = ("topic", "reverse", "farther", "count", "both")
READING = FOLDER / "readings"
PUBLISHED = Path(__file__).with_name("ratings.tsv")
PACKETS = 48


def ordered(pair: Pair) -> Pair:
    """Identify a lexical question independent of left-right presentation."""
    x, y = pair
    return (x, y) if x < y else (y, x)


def select() -> set[Pair]:
    """Read the training inventories only."""
    source = {r.x for r in table("second")}
    return {
        ordered((r.x, r.y))
        for k in (*TURNS, *CONTRAST)
        for r in table(k)
        if k in TURNS or r.x in source
    }


def priority(tag: str, pair: Pair) -> bytes:
    """Use a fixed domain for the order of each packet."""
    return sha256(repr((tag, pair)).encode()).digest()


class Item(NamedTuple):
    """One display and an optional hidden control letter."""

    pair: Pair
    known: str = ""


def place(tag: str, pairs: set[Pair]) -> list[list[Item]]:
    """Balance lengths, prevent repeated Masses and insert the controls blind."""
    groups: list[list[Item]] = [[] for _ in range(PACKETS)]
    used: list[set[str]] = [set() for _ in groups]
    for pair in sorted(pairs, key=lambda x: priority(tag, x)):
        x, y = pair
        n = min(
            (i for i, u in enumerate(used) if x not in u and y not in u),
            key=lambda i: (len(groups[i]), priority(f"{tag}-{i}", pair)),
        )
        used[n].update(pair)
        groups[n].append(Item(pair))
    for i, group in enumerate(groups):
        name = f"{tag}{i:02}"
        for known, choices in CONTROLS.items():
            pool = [
                ordered(q)
                for q in choices
                if ordered(q) not in pairs and not used[i].intersection(q)
            ]
            if not pool:
                raise ValueError((name, known))
            extra = min(pool, key=lambda p: priority(name, p))
            used[i].update(extra)
            group.append(Item(extra, known))
        group.sort(key=lambda item: priority("order" + name, item.pair))
        for j, item in enumerate(group):
            if priority("display" + name, item.pair)[0] % 2:
                x, y = item.pair
                group[j] = Item((y, x), item.known)
        if len(used[i]) != 2 * len(group):
            raise ValueError("Duplicate term")
    return groups


def names() -> dict[str, list[Item]]:
    """Check independent coverage in both assignments."""
    pairs = select()
    out = {}
    for tag in ("a", "b"):
        groups = place(tag, pairs)
        cases = [
            ordered(item.pair) for group in groups for item in group if not item.known
        ]
        if len(cases) != len(pairs) or set(cases) != pairs:
            raise ValueError("Coverage")
        for i, items in enumerate(groups):
            out[f"{tag}{i:02}"] = items
    return out


def presentation(group: list[Item]) -> str:
    """Return the full contents of a packet in groups of eight."""
    lines = []
    for start in range(0, len(group), 8):
        pairs = [" / ".join(item.pair) for item in group[start : start + 8]]
        lines.append(f"{start // 8 + 1}\t" + " | ".join(pairs) + "\n")
    return "".join(lines)


def prepare(packets: dict[str, list[Item]]) -> None:
    """Set writing assignments without looking at any judgments."""
    displays = READING / "packets"
    displays.mkdir(exist_ok=True, parents=True)
    (READING / "answers").mkdir(exist_ok=True)
    for name, group in packets.items():
        (displays / f"{name}.txt").write_text(presentation(group), encoding="utf-8")


def decode(group: list[Item], lines: Iterable[str]) -> str:
    """Require exactly one judgment for each item at its intended row."""
    words = "".join(lines).split()
    sizes = [len(group[i : i + 8]) for i in range(0, len(group), 8)]
    if [len(w) for w in words] != sizes or set("".join(words)) - CONTROLS.keys():
        raise ValueError("Unreadable judgments")
    return "".join(words)


def answered(name: str, group: list[Item]) -> str:
    """Reject any changed packet before reading its scores."""
    text = (READING / "packets" / (name + ".txt")).read_text(encoding="utf-8")
    if text != presentation(group):
        raise ValueError("Different displayed pairs")
    return decode(
        group,
        (READING / "answers" / (name + ".txt"))
        .read_text(encoding="ascii")
        .splitlines(keepends=True),
    )


def save(packets: dict[str, list[Item]], path: Path) -> None:
    """Save enough information to replay all aggregate comparisons."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("packet", "position", "left", "right", "control", "grade"))
        for name, group in packets.items():
            labels = answered(name, group)
            for i, (entry, label) in enumerate(zip(group, labels, strict=True), 1):
                writer.writerow((name, i, *entry.pair, entry.known or "-", label))


def main() -> None:
    """Issue packets or verify all expected evaluations before publishing."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "check", "save"])
    args = parser.parse_args()
    packets = names()
    if args.action == "prepare":
        prepare(packets)
        print("Packets", len(packets), "displays", sum(map(len, packets.values())))
        return
    pending = []
    for name, items in packets.items():
        try:
            answered(name, items)
        except (FileNotFoundError, ValueError):
            pending.append(name)
    print("Pending", len(pending), *pending)
    if not pending and args.action == "save":
        save(packets, PUBLISHED)


if __name__ == "__main__":
    main()
