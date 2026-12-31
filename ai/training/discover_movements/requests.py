"""Assemble independently authored pairs and keep the judging material separate."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.discover_movements.mine import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.discover_movements.mine import Words

HERE = Path(__file__).parent
AUTHORS = OUT / "authors"
BLIND = OUT / "blind"
PROMPTS = HERE / "pairs.tsv"
VOTES = HERE / "votes.tsv"
type Pair = tuple[str, str]


def token(s: str) -> str:
    """Identify the displayed pair of strings."""
    return sha256(s.encode("utf-8")).hexdigest()[:14]


class Task(NamedTuple):
    """One side of a paired challenge."""

    panel: int
    pair: int
    source: Words
    prefix: Words
    full: Words
    answer: str
    pieces: tuple[Words, ...]

    def label(self) -> str:
        """Hide group, other side and proposed completion."""
        return token(self.text())

    def text(self) -> str:
        """Give a source and an opening only."""
        return " ".join(self.source) + "\t" + " ".join(self.prefix)


def unpack(n: int, line: str) -> list[Task]:
    """Validate a pair without hand-selecting test words."""
    p, v, w, b, c, d = (
        tuple(s.casefold().split()) for s in line.rstrip("\n").split("\t")
    )
    panel = n // 8
    lb, ub = ((1, 1), (2, 4), (1, 1), (2, 3))[panel // 2]
    lc, uc = ((1, 3), (2, 4), (2, 4), (2, 4))[panel // 2]
    ld, ud = ((1, 1), (1, 1), (2, 5), (2, 4))[panel // 2]
    if not (lb <= len(b) <= ub and lc <= len(c) <= uc and ld <= len(d) <= ud):
        raise ValueError(f"Bad widths on {n}")
    if not (p and len(v) == len(w) == 1 and v != w and d[-1] == "."):
        raise ValueError(f"Bad opening on {n}")
    if panel >= 2 and {v[0], w[0]} & {"buy", "give", "bought", "gave"}:
        raise ValueError(f"Excluded choice on {n}")
    pair = []
    for a, edit in ((p + v, "to"), (p + w, "for")):
        source = a + b + c + d
        if not (5 <= len(source) <= 15 and all(s.isalpha() for s in source[:-1])):
            raise ValueError(f"Bad word on {n}")
        pair.append(
            Task(panel, n, source, a + c, (*a, *c, edit, *b, *d), edit, (a, b, c, d))
        )
    return pair


def prepare() -> None:
    """Gather all packets unchanged when they meet the declared specification."""
    lines = []
    for i in range(8):
        part = (AUTHORS / f"{i}.tsv").read_text(encoding="utf-8").splitlines()
        if len(part) != 8:
            raise ValueError(f"Bad packet {i}")
        lines.extend(part)
    for i, s in enumerate(lines):
        unpack(i, s)
    PROMPTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def tasks() -> Iterator[Task]:
    """Present each of the matched requests exactly once."""
    for i, s in enumerate(PROMPTS.read_text(encoding="utf-8").splitlines()):
        yield from unpack(i, s)


def packets(items: Sequence[Task]) -> dict[str, list[Task]]:
    """Show just one side per reviewer, independently shuffled."""
    groups: dict[str, list[Task]] = defaultdict(list)
    for name in ("one", "two"):
        for i, t in enumerate(items):
            choice = int(token(f"{name}/{t.pair}"), 16) % 2
            groups[f"{name}-{(i + choice) % 2}"].append(t)
    for k, values in groups.items():
        values.sort(key=lambda t, seed=k: token(f"{seed}/{t.label()}"))
        if len(values) != len({t.pair for t in values}):
            raise ValueError("Repeated pair for a judge")
    return dict(groups)


def readers(*, collect: bool) -> None:
    """Send blinded text to readers or recover the fixed choices they reported."""
    BLIND.mkdir(exist_ok=True, parents=True)
    queries = list(tasks())
    if len({t.label() for t in queries}) != 128:
        raise ValueError("Repeated request")
    result: dict[str, dict[str, str]] = defaultdict(dict)
    for k, group in packets(queries).items():
        if collect:
            reply = (BLIND / f"{k}.answers").read_text(encoding="utf-8").splitlines()
            if len(reply) != len(group):
                raise ValueError(f"Incomplete {k}")
            available = {t.label() for t in group}
            for line in reply:
                uid, w = line.split()
                if uid not in available or not (w == "-" or w.isalpha()):
                    raise ValueError(f"Unexpected answer {line}")
                available.remove(uid)
                result[uid][k.split("-")[0]] = w.casefold()
        else:
            with (BLIND / f"{k}.tsv").open("w", encoding="utf-8") as f:
                for t in group:
                    print(t.label(), t.text(), sep="\t", file=f)
    if collect:
        with VOTES.open("w", encoding="utf-8") as f:
            for uid, j in sorted(result.items()):
                print(uid, j["one"], j["two"], sep="\t", file=f)


def responses(items: Sequence[Task]) -> dict[str, Pair]:
    """Verify identifiers and return both readers' choices."""
    votes = {}
    for line in VOTES.read_text(encoding="utf-8").splitlines():
        uid, a, b = line.split()
        votes[uid] = (a, b)
    if {t.label() for t in items} != votes.keys() or len(items) != len(votes):
        raise ValueError("Mismatch between inputs and judgments")
    return votes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    if parser.parse_args().collect:
        readers(collect=True)
    else:
        prepare()
        readers(collect=False)
