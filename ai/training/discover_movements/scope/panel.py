"""Assemble two scope decisions at every identical unfinished restatement."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.mine import OUT
from ai.training.discover_movements.requests import token

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.discover_movements.mine import Words

WORK = OUT / "scope"
HERE = Path(__file__).parent
SAMPLES = HERE / "pairs.tsv"
VOTES = HERE / "votes.tsv"
READERS = ("x", "y")


class Item(NamedTuple):
    """The original, desired restatement and its minimal foil."""

    pair: int
    source: Words
    prefix: Words
    intended: Words
    alternative: Words
    mark: str
    stay: bool
    anchor: int

    def uid(self) -> str:
        """Identify an item without presupposing the preference."""
        a, b = sorted([self.intended, self.alternative])
        return token("/".join(" ".join(z) for z in (self.source, a, b)))

    def shown(self, reader: str) -> str:
        """Balance the two answer positions between the readers."""
        r = int(token("order/" + self.uid()), 16) % 2
        return "A" if READERS.index(reader) == r else "B"

    def display(self, reader: str) -> str:
        """Present the source and two complete alternatives."""
        x, y = self.intended, self.alternative
        if self.shown(reader) == "B":
            x, y = y, x
        return "\t".join([self.uid(), *(" ".join(w) for w in (self.source, x, y))])


def items(lines: Sequence[str]) -> list[Item]:
    """Check the announced surface constraints and keep every contrast."""
    data = []
    for pair, line in enumerate(lines):
        panel = pair // 12
        if not all(s.isalpha() for s in line.split()):
            raise ValueError(f"Bad letters on {pair}")
        a, b, c, t, q, w = (tuple(p.casefold().split()) for p in line.split("\t"))
        if not (
            2 <= len(a) <= 5 and 1 <= len(b) <= 3 and 2 <= len(c) <= 4 and len(w) == 1
        ):
            raise ValueError(f"Bad opening on {pair}")
        if not (1 <= len(t) <= 4 and 1 <= len(q) <= 4 and t != q):
            raise ValueError(f"Bad contrast on {pair}")
        if (panel < 2) == (t[0] == q[0]) or (panel >= 2 and len(t) != len(q)):
            raise ValueError(f"Incorrect contrast condition on {pair}")
        if w[0] not in ({"to"}, {"for"}, {"to"}, {"to", "for"})[panel]:
            raise ValueError(f"Unexpected word on {pair}")
        for s, stay in ((t, True), (q, False)):
            src = (*a, *b, *c, *s, ".")
            if len(src) > 14:
                raise ValueError(f"Too long on {pair}")
            left = (*a, *c, *w, *b, *s, ".")
            right = (*a, *c, *s, *w, *b, ".")
            intended, other = (left, right) if stay else (right, left)
            data.append(
                Item(
                    pair,
                    src,
                    a + c,
                    intended,
                    other,
                    w[0],
                    stay,
                    len(a + c) + (0 if stay else len(s)),
                )
            )
    if len({z.uid() for z in data}) != 96:
        raise ValueError("Expected 96 distinct requests")
    return data


def packets(data: Sequence[Item]) -> dict[tuple[str, int], list[Item]]:
    """Show one member of each pair in a reader's shuffled packet."""
    panels: dict[tuple[str, int], list[Item]] = defaultdict(list)
    for label in READERS:
        for q in data:
            j = (int(token(f"{label}/{q.pair}"), 16) + int(q.stay)) % 2
            panels[(label, j)].append(q)
    for (name, _), rows in panels.items():
        rows.sort(key=lambda x, n=name: token(n + "/" + x.uid()))
        if len({z.pair for z in rows}) != 48:
            raise ValueError("Repeated pair")
    return dict(panels)


def build() -> None:
    """Recover the unedited author files and send the masked pairs."""
    rows = []
    for i in range(4):
        packet = (WORK / f"{i}.tsv").read_text(encoding="utf-8").splitlines()
        if len(packet) != 12:
            raise ValueError("Expected twelve pairs")
        rows.extend(packet)
    data = items(rows)
    SAMPLES.write_text("\n".join(rows) + "\n", encoding="utf-8")
    for (label, j), group in packets(data).items():
        text = "".join(z.display(label) + "\n" for z in group)
        (WORK / f"{label}{j}.tsv").write_text(text, encoding="utf-8")


def collect(data: Sequence[Item]) -> None:
    """Replay the A/B assignment separately from the program's choices."""
    results: dict[str, dict[str, str]] = defaultdict(dict)
    for (label, j), group in packets(data).items():
        unseen = {t.uid(): t for t in group}
        for line in (
            (WORK / f"{label}{j}.answers").read_text(encoding="utf-8").splitlines()
        ):
            uid, choice = line.split()
            task = unseen.pop(uid)
            if choice not in {"A", "B", "E", "N"}:
                raise ValueError("Unknown grade")
            results[uid][label] = (
                "S"
                if choice == task.shown(label)
                else "D"
                if choice in {"A", "B"}
                else choice
            )
        if unseen:
            raise ValueError("Incomplete ratings")
    with VOTES.open("w", encoding="utf-8") as f:
        for uid, ans in sorted(results.items()):
            print(uid, ans["x"], ans["y"], sep="\t", file=f)


def ratings(data: Sequence[Item]) -> dict[str, tuple[str, str]]:
    """Check the saved preference codes and identifiers."""
    result = {}
    for line in VOTES.read_text(encoding="utf-8").splitlines():
        uid, a, b = line.split()
        if uid in result or any(z not in {"S", "D", "N", "E"} for z in (a, b)):
            raise ValueError("Ambiguous preference")
        result[uid] = (a, b)
    if result.keys() != {z.uid() for z in data}:
        raise ValueError("Mismatched prompts")
    return result


def tasks() -> list[Item]:
    """Load the fixed author prompts."""
    return items(SAMPLES.read_text(encoding="utf-8").splitlines())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    if parser.parse_args().collect:
        collect(tasks())
    else:
        build()
