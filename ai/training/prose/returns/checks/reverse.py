"""Reverse the precedence of all eligible One donors and check both ballot paths."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.returns.checks.coalitions import Scorer, Verifier, decode
from ai.training.prose.returns.checks.direct import find
from ai.training.prose.returns.checks.grouping import (
    DEST,
    METHODS,
    SIZE,
    ledger,
    verify,
)
from ai.training.prose.returns.checks.measure import Corpus, Panel
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.replay import DIVISORS, Tables, Text

if TYPE_CHECKING:
    from ai.training.prose.returns.checks.coalitions import Author
    from ai.training.prose.returns.checks.direct import Words

WIDTH = SIZE.size // 4


def reversed_ledger(data: str, split: str) -> Path:
    """Keep the issued reverse decisions beside the original file."""
    return ledger(data, split).with_suffix(".reverse")


def issue(data: str, split: str) -> None:
    """Check the complete original vote, then write the reversed ballot."""
    with TemporaryDirectory(dir=DEST) as tmp:
        exe = Path(tmp) / "reverse"
        path = Path(tmp) / "new"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, BASES[data], split, ledger(data, split), path], check=True)
        path.replace(reversed_ledger(data, split))


def replay(data: str, split: str) -> None:
    """Reconstruct each reverse reply on the original direct-check sample."""
    base = BASES[data]
    text = Text(base, split)
    tables = Tables(base, split, "one")
    backwards = mapped(reversed_ledger(data, split))
    decisions = visits = 0
    for q in tables.requests(DIVISORS[data]):
        if q.low == q.high:
            continue
        prompt = text.prefix(q.number)
        sites = text.sites(q, prompt, 1)
        offers = {
            d.origin: list(find(text.vocab, prompt[: -q.choice[0]], d)) for d in sites
        }
        part = backwards[q.output * WIDTH : (q.output + 1) * WIDTH]
        verify(part, sites[::-1], offers, prompt)
        decisions += 1
        visits += len(sites)
    print(data, split, decisions, "reverse records checked at", visits, "sites")


def measure(data: str, split: str) -> None:
    """Compare reversed rules with the correspondingly reversed literal rule."""
    corpus = Corpus(BASES[data], split)
    whole = Panel()
    columns = Panel()
    for record in SIZE.iter_unpack(mapped(reversed_ledger(data, split))):
        r = corpus.ref(record[0])
        whole.add(record[1:61], r)
        columns.add(record[61:], r)
    print(data, split, "openings", len(corpus.seen), "six", corpus.n6)
    print("voice indicator count")
    print(
        "voice before after changed1 gained1 lost1 changed6 gained6 lost6 clear+ clear- new+ new- first6 first+ first- pages+ pages-"
    )
    whole.show("whole")
    columns.show("columns")


def net(answers: dict[str, Words], reference: Words, mode: str) -> int:
    """Return the paired change in exact sixes on this cut."""
    return int(answers[mode + "written"] == reference) - int(
        answers[mode + "position"] == reference
    )


class Sensitivity:
    """Track gains and losses that survive a reversal of the site order."""

    def __init__(self) -> None:
        """Count both the original whole comparison and the ungated comparison."""
        self.signs: Counter[tuple[str, int, int]] = Counter()

    def observe(self, r: Author, ordinary: Words, backwards: Words) -> None:
        """Check strict whole votes, then measure the change at the same opening."""
        fv, forward = decode(ordinary)
        rv, reverse = decode(backwards)
        for key in METHODS:
            if (
                key != "offset"
                and fv[key].flags & 4 == 0
                and fv[key].reply != rv[key].reply
            ):
                raise ValueError(("Strict winner changed", r.request, key))
        if r.six:
            for mode in ("", "raw_"):
                self.signs[
                    (
                        mode or "gated",
                        net(forward, r.six, mode),
                        net(reverse, r.six, mode),
                    )
                ] += 1

    def show(self) -> None:
        """Include all eligible unchanged and jointly missed sixes in the neutral cell."""
        print("grouping forward reverse affected_sixes")
        for key, count in sorted(self.signs.items()):
            print(*key, count)


def compare(data: str, split: str, score: Path) -> None:
    """Recount reverse scores and pair the two orders without changing the winner."""
    scorer = Scorer(BASES[data], split)
    checker = Verifier()
    sensitivity = Sensitivity()
    original = mapped(ledger(data, split))
    backwards = mapped(reversed_ledger(data, split))
    if len(original) != len(backwards):
        raise ValueError("Different ballot lengths")
    for j, (r, record) in enumerate(scorer.read(backwards)):
        if original[j * WIDTH] != r.request:
            raise ValueError("Different ballot order")
        checker.record("whole", r, record[:60])
        checker.record("columns", r, record[60:])
        sensitivity.observe(
            r, tuple(original[j * WIDTH + 1 : j * WIDTH + 61]), record[:60]
        )
    checker.compare(score, scorer)
    sensitivity.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["issue", "replay", "measure", "compare"])
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--score", type=Path)
    args = parser.parse_args()
    if args.split == "test" and args.data != "full":
        parser.error("The pilot and introductions use development only")
    if args.action == "compare":
        if args.score is None:
            parser.error("Comparison needs --score with the reversed report")
        compare(args.data, args.split, args.score)
    else:
        actions = {"issue": issue, "replay": replay, "measure": measure}
        actions[args.action](args.data, args.split)
