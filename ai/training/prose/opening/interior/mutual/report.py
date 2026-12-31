"""After publication, count exact continuations and ceilings in both directions."""

from __future__ import annotations

import argparse
import tempfile
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.mutual.ledger import MISSING, NAMES, trials
from ai.training.prose.opening.interior.mutual.run import HERE, OUT
from ai.training.prose.opening.interior.report import score
from ai.training.prose.opening.interior.resolve.report import Evidence, total
from ai.training.prose.opening.interior.resolve.run import HERE as PREVIOUS
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.run import compile_cpp
from ai.training.recurrence.interior.report import Paired

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.mutual.ledger import Trial
    from ai.training.prose.opening.interior.resolve.report import Reference
    from ai.training.prose.opening.ledger import Tokens

PAIRS = (
    ("common", "common_edge"),
    ("common", "open_common"),
    ("common_one", "outside"),
    ("prefix", "common"),
    ("prefix", "prefix_edge"),
    ("prefix", "mass"),
    ("prefix", "reverse"),
    ("prefix", "open_prefix"),
    ("prefix_one", "mass_one"),
    ("prefix_one", "reverse_one"),
    ("prefix_one", "outside"),
    ("prefix_one", "open_prefix_one"),
)
FULL = {"all", "first_page", "external_exact", "external_partial", "clear", "new"}
BRIEF = (
    "one",
    "edge",
    "tie",
    "outside",
    "common",
    "common_one",
    "open_common",
    "prefix",
    "prefix_one",
    "mass",
    "reverse",
)


def base(name: str) -> str:
    """Keep the earlier procedure from the side supplying the words."""
    if name in {"outside", "one"} or name.endswith("_one"):
        return "one"
    if name.endswith("edge"):
        return "edge"
    return "tie"


class Possible(NamedTuple):
    """The author's words may be present on either side or both."""

    a: bool
    d: bool
    g: bool

    @classmethod
    def check(cls, t: Trial, r: Reference) -> Possible:
        """Inspect availability independently of the chosen witnesses."""
        m = t.menu
        a = d = g = False
        if r.n >= 6:
            for i in range(m.h.a):
                if m.words(i) == r.expected:
                    a = True
                    d = m.a[8 * i + 1] != MISSING
                    break
            g = any(m.words(m.h.a + j) == r.expected for j in range(m.h.g))
        return cls(a, d, g)


@dataclass
class Panel:
    """Availability and accuracy at fixed article and prompt addresses."""

    n: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    articles: set[int] = field(default_factory=set)
    a: int = 0
    d: int = 0
    g: int = 0
    ga: int = 0
    gd: int = 0
    results: dict[str, Paired] = field(default_factory=lambda: defaultdict(Paired))

    def add(
        self, r: Reference, choices: dict[str, Tokens], p: Possible, *, full: bool
    ) -> None:
        """Score the same original continuation after all decisions are fixed."""
        self.n += 1
        self.two += r.n >= 2
        self.three += r.n >= 3
        if r.n >= 6:
            self.six += 1
            self.articles.add(r.page)
            self.a += p.a
            self.d += p.d
            self.g += p.g
            self.ga += p.g and p.a
            self.gd += p.g and p.d
        for key in NAMES if full else BRIEF:
            self.results[key].add(
                r.page, r.n, r.expected, choices[key], choices[base(key)]
            )
        if full:
            for x, y in PAIRS:
                self.results[x + "-" + y].add(
                    r.page, r.n, r.expected, choices[x], choices[y]
                )

    def show(self, name: str) -> None:
        """Report all comparisons and both cross-set ceilings."""
        if self.results["tie"].six > self.g or self.results["one"].six > self.a:
            raise ValueError("Earlier answer unavailable")
        if name == "external_exact" and self.results["common"].six > self.gd:
            raise ValueError("Reply outside intersection")
        print(
            "panel",
            name,
            self.n,
            self.two,
            self.three,
            self.six,
            len(self.articles),
            self.a,
            self.d,
            self.g,
            self.ga,
            self.gd,
        )
        for k, s in self.results.items():
            print(k, *s.counts())


def panels(t: Trial, r: Reference, last: int) -> Iterator[str]:
    """Identify the first double tie per article before examining its outcome."""
    c = t.choices
    yield "all"
    if r.page != last:
        yield "first_page"
    yield "first_row" if r.first else "later_row"
    if r.clear:
        yield "clear"
    if r.unseen:
        yield "new"
    yield "outside_exists" if t.menu.h.d else "no_outside"
    if c.ordinary == 6:
        yield "any_exact"
        if c.outside < 6:
            yield "internal_exact_only"
    if c.outside == 6:
        yield "external_exact"
    elif c.outside:
        yield "external_partial"
    else:
        yield "external_zero"


def measure(split: str) -> dict[str, Panel]:
    """Compare against each side separately on the common eligibility set."""
    data = Evidence("full", split)
    rows: dict[str, Panel] = defaultdict(Panel)
    last = -1
    for t in trials(split):
        written = t.spellings()
        r = data.reference(t.old)
        p = Possible.check(t, r)
        for key in panels(t, r, last):
            rows[key].add(r, written, p, full=key in FULL)
        last = r.page
    return rows


def prior(split: str, summary: Panel) -> dict[str, Tokens]:
    """Verify the original scores against the completed fallback study."""
    previous = (PREVIOUS / f"{split}-report.txt").read_text(encoding="ascii")
    part = previous.split("panel both ", 1)[1].split("panel ", 1)[0]
    header, *body = part.splitlines()
    if list(map(int, header.split())) != [
        summary.n,
        summary.two,
        summary.three,
        summary.six,
        len(summary.articles),
    ]:
        raise ValueError("Earlier population differs")
    records = {x.split()[0]: tuple(map(int, x.split()[1:6])) for x in body}
    for original, choice in (("edge", "edge"), ("tie", "tie"), ("keep", "one")):
        if summary.results[choice].counts()[:5] != records[original]:
            raise ValueError("Earlier hits differ")
    base = {}
    for row in previous.splitlines():
        if row.startswith("all-cut "):
            _, key, rule, *v = row.split()
            if rule in {"keep", "both_tie", "both_edge"}:
                base[key + "-" + rule] = tuple(map(int, v))
    return base


def compare(split: str, rows: dict[str, Panel]) -> None:
    """Require the primary proposal table to account for the all-cut changes."""
    original = prior(split, rows["all"])
    source, _, _ = directories("full")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        exe = compile_cpp(HERE.parents[2] / "score.cpp", Path(tmp))
        observed = score(exe, source, split, OUT / f"{split}.common")
    print("all-cut group rule articles rows n n2 n3 n6 one two three six full")
    methods = {"one": "keep", "edge": "both_edge", "tie": "both_tie"}
    for group, raw in observed.items():
        r = rows[group].results
        for k, v in r.items():
            if "-" in k:
                continue
            b = base(k)
            full = total(original[group + "-" + methods[b]], v, r[b])
            if k == "common" and full != raw[:6] + raw[11:16]:
                raise ValueError((group, "Wrong complete primary score"))
            print("all-cut", group, k, *full)


def run(split: str) -> None:
    """Print availability, paired changes and all-cut effects."""
    groups = measure(split)
    compare(split, groups)
    print("panel name n n2 n3 n6 articles6 A6 D6 G6 GA6 GD6")
    print(
        "rule one two three six full changes6 gains6 losses6 up6 down6 changes1 gains1 losses1 up1 down1"
    )
    for k, g in groups.items():
        g.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
