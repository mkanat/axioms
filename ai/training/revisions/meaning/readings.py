"""Score blinded individual substitutions with a paired comparison and full disagreements."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from ai.training.revisions.meaning.blind import Duel
from ai.training.revisions.meaning.positions import DATA

CODES = "ENDFU"
type Ballots = dict[tuple[int, int, int], str]


def parse(folder: Path, ballots: Path) -> Ballots:
    """Check every answer against the exact independently ordered reading packet."""
    expected: dict[tuple[str, int], list[int]] = {}
    for path in folder.glob("[01]-*.txt"):
        ids = [
            int(line.split()[0])
            for line in path.read_text(encoding="utf-8").splitlines()
        ]
        for r in (0, 1):
            expected[(path.stem, r)] = ids
    out: Ballots = {}
    with ballots.open(encoding="ascii") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            packet, person, *marks = line.split()
            side = int(packet.split("-")[0])
            reader = int(person)
            wanted = expected.pop((packet, reader))
            for index, claim in zip(wanted, marks, strict=True):
                i, s = int(claim[:-1]), claim[-1]
                k = (i, side, reader)
                if i != index or s not in CODES or k in out:
                    raise ValueError((packet, person, claim))
                out[k] = s
    if expected:
        raise ValueError(f"Missing responses to {len(expected)} packets")
    return out


class Results:
    """Agreement on each substitution and the paired difference in judgments."""

    def __init__(self) -> None:
        """Initialize counts for direct and indirect readings separately."""
        self.n = 0
        self.grades: dict[str, Counter[str]] = defaultdict(Counter)
        self.outcomes: dict[str, Counter[tuple[bool, bool]]] = defaultdict(Counter)
        self.packets: dict[str, Counter[int]] = defaultdict(Counter)

    def add(self, proposal: str, alternative: str, packets: tuple[str, str]) -> None:
        """Keep all unknown and disputed judgments in the denominator."""
        self.n += 1
        for packet in packets:
            self.packets[packet][int(proposal == "EE") - int(alternative == "EE")] += 1
        for key, grades in (("proposal", proposal), ("positions", alternative)):
            self.grades[key][grades] += 1
        for label, codes in (
            ("same", "E"),
            ("related", "EN"),
            ("fluent", "END"),
            ("different", "D"),
            ("failure", "F"),
            ("unclear", "U"),
        ):
            first = all(s in codes for s in proposal)
            second = all(s in codes for s in alternative)
            self.outcomes[label][(first, second)] += 1

    def rows(self, group: str) -> list[str]:
        """Separate paired outcomes from agreement between readers."""
        out = [f"group {group}  comparisons {self.n}"]
        out.append(
            "judgment both proposal_only positions_only neither proposal positions"
        )
        for label, v in self.outcomes.items():
            a, b, c, d = (v[(u, w)] for u, w in product((True, False), repeat=2))
            out.append(f"{label} {a} {b} {c} {d} {a + b} {a + c}")
        out.append(
            "method agree EE EN ED EF EU NE NN ND NF NU DE DN DD DF DU FE FN FD FF FU UE UN UD UF UU"
        )
        for method, g in self.grades.items():
            agree = sum(g[c + c] for c in CODES)
            table = " ".join(str(g[c + d]) for c, d in product(CODES, repeat=2))
            out.append(f"{method} {agree} {table}")
        out.append("method binary_agree first_E second_E both_E")
        for method, g in self.grades.items():
            a = sum(g["E" + c] for c in CODES)
            b = sum(g[c + "E"] for c in CODES)
            both = g["EE"]
            out.append(f"{method} {self.n - a - b + 2 * both} {a} {b} {both}")
        out.append("omit_packet remaining proposal_only positions_only net")
        same = self.outcomes["same"]
        for packet, lost in sorted(self.packets.items()):
            u = same[(True, False)] - lost[1]
            v = same[(False, True)] - lost[-1]
            out.append(f"{packet} {self.n - lost.total()} {u} {v} {u - v}")
        return out


def result(folder: Path, ballots: Path, words: list[str]) -> str:
    """Pair each judgment only after all reading packets have been checked."""
    opinions = parse(folder, ballots)
    packets = {
        (int(line.split()[0]), int(path.stem[0])): path.stem
        for path in folder.glob("[01]-*.txt")
        for line in path.read_text(encoding="utf-8").splitlines()
    }
    scores: dict[str, Results] = defaultdict(Results)
    with (folder / "key").open(encoding="ascii") as f:
        for line in f:
            index, role, *codes = line.split()
            values = list(map(int, codes))
            d = Duel(role, *values[:-4])
            side = values[-1]
            proposal, alternative = (
                "".join(opinions.pop((int(index), s, j)) for j in (0, 1))
                for s in (side, 1 - side)
            )
            units = packets[(int(index), 0)], packets[(int(index), 1)]
            scores[role].add(proposal, alternative, units)
            if max(d.pages_y, d.pages_z) <= 2 * min(d.pages_y, d.pages_z):
                scores[role + "_matched"].add(proposal, alternative, units)
            if min(d.pages_y, d.pages_z) >= 64:
                scores[role + "_full"].add(proposal, alternative, units)
            if any(" " in words[w] for w in (d.x, d.y, d.z)):
                scores[role + "_collection"].add(proposal, alternative, units)
    if opinions:
        raise ValueError("Unmatched responses")
    return (
        "\n".join(line for k, group in sorted(scores.items()) for line in group.rows(k))
        + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ballots", type=Path)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    names = (DATA / "train" / "centers").read_text(encoding="utf-8").splitlines()
    print(result(DATA / (args.split + ".panels"), args.ballots, names), end="")
