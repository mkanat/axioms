"""Replay decisions from live training-only inputs and remapped unknowns."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.live.engine import Reader, short
from ai.training.prose.returns.shorter.audit import ledger, words
from ai.training.prose.returns.shorter.run import directory
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Names, Words


def link(base: Path, source: Path) -> None:
    """Make the training inputs available in a private directory."""
    files = [
        "links/index",
        "prose/train/pages",
        "prose/train/letters",
        "prose/returns/bits",
        "prose/returns/offset",
        "prose/returns/earlier",
    ]
    catalog = "prose/literal/catalog"
    if (source / catalog / "info").exists():
        files.append(catalog)
    for entry in files:
        path = base / entry
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to((source / entry).resolve())


class Replay:
    """Compare every eligible pilot opening or a deterministic full-size sample."""

    def __init__(self, split: str, *, pilot: bool) -> None:
        """Open the evaluation ledgers on the comparison side only."""
        self.output = directory(pilot=pilot)
        self.source = home(pilot=pilot)
        self.pilot = pilot
        data = self.source / "prose"
        self.expected = {
            entry[0]: entry for entry in ledger(self.output / f"{split}.additions", 15)
        }
        self.replies = {
            entry[0]: entry[1:] for entry in ledger(self.output / f"{split}.replies", 7)
        }
        self.traces = {
            entry[0]: entry for entry in ledger(self.output / f"{split}.trace", 60)
        }
        self.extended = Counter[int]()
        self.starts = words(data / split / "starts")
        self.rows = [x - i - 2 for i, x in enumerate(self.starts)]
        self.tokens = words(data / split / "text")
        self.unknown = (data / split / "new").read_text(encoding="utf-8").splitlines()
        self.one = words(data / "literal" / f"{split}.one")

    def convert(self, names: Names, items: Words) -> Words:
        """Exercise new live IDs independently of the evaluation vocabulary order."""
        return tuple(
            x if x < names.known else names.number(self.unknown[x - names.known])
            for x in items
        )

    def compare_tail(self, reader: Reader, i: int, e: Evidence) -> None:
        """Confirm the witness checks and each variable-length commitment."""
        for through in (3, 12):
            answer = reader.shorter.offer(e, through=through)
            present = False
            if i in self.expected:
                item = self.expected[i]
                w, _, h, _ = item[6].to_bytes(4, "little")
                n = max(6, h + w + 3) if through == 3 else 12
                trace = self.traces[i]
                earlier = self.one[8 * i + 3]
                original = short(tuple(reader.text[earlier + 1 : earlier + 7]))
                different = self.convert(reader.names, short(item[7:13])) != original
                if different and trace[1] >= n:
                    present = True
                    wanted = self.convert(reader.names, short(trace[12 : 12 + n]))
                    if (
                        answer is None
                        or answer.reply != wanted
                        or answer.origin != item[1]
                    ):
                        raise ValueError(
                            f"Wrong continuation at {i}, through {through}"
                        )
                    self.extended[through] += 1
            if not present and answer is not None:
                raise ValueError(f"Unexpected continuation at {i}, through {through}")

    def check(self, reader: Reader, i: int) -> str:
        """Compare the whole public decision including literal fallbacks."""
        r = bisect_right(self.rows, i) - 1
        prefix = tuple(self.tokens[self.starts[r] : i + r + 3])
        e = reader.inspect(self.convert(reader.names, prefix))
        decision = reader.decide(e, "shorter")
        if i in self.replies:
            expected = short(self.convert(reader.names, self.replies[i]))
            method = "shorter" if i in self.expected else "confirmed"
            origin = self.expected[i][1] if i in self.expected else decision.origin
        else:
            origin = self.one[8 * i + 3]
            expected = (
                short(tuple(reader.text[origin + 1 : origin + 7])) if origin else ()
            )
            method = "one" if origin else "abstain"
        if (decision.reply, decision.via, decision.origin) != (
            expected,
            method,
            origin,
        ):
            raise ValueError(f"Different live reply at {i}")
        self.compare_tail(reader, i, e)
        return method

    def run(self) -> None:
        """Compare exact new replies and donor addresses, including refusals."""
        checked = Counter[str]()
        queries = (
            range(len(self.one) // 8)
            if self.pilot
            else sorted(
                set(range(0, len(self.one) // 8, 50021))
                | {i for i in self.expected if i % 53 == 0}
                | {i for i in self.replies if i % 211 == 0}
            )
        )
        with TemporaryDirectory(dir=self.output) as temp:
            base = Path(temp)
            link(base, self.source)
            with Reader(prepared=base) as reader:
                for i in queries:
                    checked[self.check(reader, i)] += 1
        print(dict(sorted(self.extended.items())), "verified continuations")
        print(checked.total(), "openings replayed,", dict(sorted(checked.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    options = parser.parse_args()
    Replay(options.split, pilot=options.pilot).run()
