"""Use earlier positions to choose between writing a Mass and constructing one."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.initials.collect import LIMIT, compress, sign
from ai.training.initials.controls import marked, sets
from ai.training.initials.discover import WORK
from ai.training.initials.inventory import FAMILIES, LITERAL, omissions, project
from ai.training.initials.scan import END, MARK, examples

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.initials.collect import Words
    from ai.training.initials.controls import Markers

type Table = dict[str, Choice]
type Labels = dict[str, set[str]]


def keys(prefixes: Iterable[Words], skip: set[str]) -> Labels:
    """Limit memory use by looking up literal columns only for given openings."""
    result: Labels = defaultdict(set)
    for left in prefixes:
        view = project(left, skip)
        for name, col in zip(LITERAL, view[2:], strict=True):
            result[name].add(col)
    return result


class Choice(NamedTuple):
    """A column, its most frequent occupant and the number of witnesses."""

    total: int
    support: int
    text: str

    def beats(self, other: Choice) -> bool:
        """Check whether the most frequent occupant has a larger witness share."""
        return (
            self.support > 0 and self.support * other.total > other.support * self.total
        )


EMPTY = Choice(1, 0, "")


def load(path: Path, keep: set[str] | None) -> Table:
    """Load observations from training in a single pass."""
    out = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            label, values = line.split("\t", 1)
            if keep is not None and label not in keep:
                continue
            total, n, answer = values.rstrip("\n").split("\t")
            out[label] = Choice(int(total), int(n), answer)
    return out


class Lookup:
    """Access the separate column counts after each form of the opening."""

    def __init__(
        self, tables: dict[tuple[str, str], Table], skip: set[str], markers: Markers
    ) -> None:
        """Keep queries independent of the withheld labels."""
        self.tables = tables
        self.skip = skip
        self.markers = markers
        self.small = {x for x in skip if sign(x) == "l"}

    @classmethod
    def prepare(cls, prefixes: Iterable[Words]) -> Lookup:
        """Index training columns, restricting lookups to visible Masses."""
        skip = omissions()
        keep = keys(prefixes, skip)
        tables = {}
        for name in (*FAMILIES, *LITERAL):
            for target in ("z", "pair", "w", "mask"):
                tables[(name, target)] = load(WORK / f"{name}.{target}", keep.get(name))
        markers = sets()
        for name in (*markers, "revised"):
            tables[(name, "rules")] = load(WORK / f"{name}.rules", None)
        return cls(tables, skip, markers)


class Reading:
    """Use the same visible positions for all writers."""

    def __init__(self, prior: Words, archive: Lookup) -> None:
        """Keep the same opening parenthesis implicit."""
        self.prior = prior
        self.columns = project(prior, archive.skip).columns()
        self.archive = archive
        self.other: dict[str, Choice] = {}
        for name, selected in archive.markers.items():
            row = archive.tables[(name, "rules")].get(marked(prior, selected), EMPTY)
            candidate = compress(self.prior, row.text)
            self.other[name] = (
                Choice(row.total, row.support, candidate) if candidate else EMPTY
            )
        direct = archive.tables[("revised", "rules")].get(
            self.columns["revised"], EMPTY
        )
        known = self.find("revised", "mask")
        if (
            direct.text != known.text
            or direct.support != known.support
            or (direct.support and direct.total != self.find("revised", "z").total)
        ):
            raise ValueError("Mismatch between counts by rule and by spelling")

    def find(self, name: str, response: str) -> Choice:
        """Return an empty response if nothing in the column was observed."""
        return self.archive.tables[(name, response)].get(self.columns[name], EMPTY)

    def literal(self, response: str) -> Choice:
        """Use the largest repeated final Collection ending just before the mark."""
        for name in reversed(LITERAL):
            c = self.find(name, response)
            if c.support:
                return c
        return EMPTY

    def mask(self, name: str) -> Choice:
        """Convert positions contributing a letter back into a single spelling."""
        row = self.find(name, "mask")
        proposal = compress(self.prior, row.text)
        return (
            Choice(self.find(name, "z").total, row.support, proposal)
            if proposal
            else EMPTY
        )

    def consecutive(self, ignore: set[str] | None = None) -> str:
        """Use consecutive uppercase initials, optionally jumping over omissions."""
        n = 0
        bits = []
        for word in reversed(self.prior[-LIMIT:]):
            if n and ignore and word in ignore:
                bits.append("0")
            elif sign(word) == "U":
                bits.append("1")
                n += 1
            else:
                break
        if 2 <= n <= 7:
            return compress(self.prior, "".join(reversed(bits)).lstrip("0"))
        return ""

    def given_form(self) -> dict[str, str]:
        """Propose short forms even when the writer has no reason to expect one."""
        oriented = self.mask("revised")
        simple = self.mask("simple")
        raw = self.literal("w")
        best = self.find("revised", "w")
        capitals = self.consecutive()
        positions = self.find("revised", "mask").text
        fixed = compress(self.prior, "111")
        control = self.consecutive(self.archive.small)
        shared = Choice(best.total, oriented.support, oriented.text)
        direct = raw if raw.support else best
        return {
            "literal": raw.text or best.text,
            "lexical": raw.text if raw.support >= 2 else oriented.text,
            "common": raw.text if raw.support >= 2 else capitals,
            "case": capitals,
            "skip": self.consecutive(self.archive.skip),
            "small": control,
            **{name: row.text for name, row in self.other.items()},
            # The two most often omitted lowercase words in changes.tsv.
            "two": self.consecutive({"of", "and"}),
            "mix": oriented.text if shared.beats(direct) else direct.text,
            "three": fixed,
            "merged": self.mask("merged").text,
            "shorter": self.mask("shorter").text,
            "simple": simple.text,
            "revised": oriented.text,
            "backward": oriented.text[::-1],
            "final": endings(self.prior, positions),
        }

    def other_uses(
        self, response: str, full: Choice, baseline: Choice, ending: str, *, use: bool
    ) -> dict[str, str]:
        """Examine positions after the single preceding Mass on other rows."""
        exact = self.find("one", response)
        word = self.find("one", "mask")
        shares = word.support > 0 and word.text == self.find("revised", "mask").text
        possible = exact.support > 0 and word.support > 0 and word.total > exact.support
        same = compress(self.prior, word.text)
        return {
            "#use": "1" if use else "0",
            "#prefer": "1" if use and possible else "0",
            "seen": full.text + ending if use and word.support else baseline.text,
            "agree": full.text + ending if use and shares else baseline.text,
            "prefer": full.text + ending if use and possible else baseline.text,
            "prior": same + ending
            if same and word.support > exact.support and exact.support
            else baseline.text,
        }

    def open(self, response: str) -> dict[str, str]:
        """Choose a first token or pair without being told a short form follows."""
        if response not in {"z", "pair"}:
            raise ValueError("Invalid continuation length")
        ending = "" if response == "z" else " " + END
        exact = self.literal(response)
        direct = self.find("revised", response)
        baseline = exact if exact.support else direct
        full = self.mask("revised")
        basic = self.mask("simple")
        caps = self.consecutive()
        skipped = self.consecutive(self.archive.skip)
        small = self.consecutive(self.archive.small)
        use = full.beats(baseline)
        simple = basic.beats(baseline)
        dominant = full.support * 2 > full.total
        common = self.find("revised", "w")
        return {
            **{
                name: x.text + ending if x.beats(baseline) else baseline.text
                for name, x in self.other.items()
            },
            "shape": direct.text,
            "literal": baseline.text,
            "simple": basic.text + ending if simple else baseline.text,
            "revised": full.text + ending if use else baseline.text,
            "caps": caps + ending if use and caps else baseline.text,
            "skip": skipped + ending if use and skipped else baseline.text,
            "small": small + ending if use and small else baseline.text,
            "equal": basic.text + ending if use and basic.text else baseline.text,
            **self.other_uses(response, full, baseline, ending, use=use),
            "reverse": full.text[::-1] + ending if use else baseline.text,
            "rigid": full.text + ending if dominant and use else baseline.text,
            "typed": full.text + ending
            if use and 2 * common.total > direct.total
            else baseline.text,
            "override": full.text + ending if full.beats(direct) else baseline.text,
            "always": full.text + ending if full.text else baseline.text,
        }

    def answers(self) -> dict[str, str]:
        """Make all answers in the absence of future text."""
        out = self.given_form()
        for response in ("z", "pair"):
            out.update({f"{response}.{k}": v for k, v in self.open(response).items()})
        return out


def endings(prior: Words, mask: str) -> str:
    """Move each internal origin to the last letter of its word."""
    if not mask or len(mask) > len(prior):
        return ""
    x = "".join(
        w[-1] for bit, w in zip(mask, prior[-len(mask) :], strict=True) if bit == "1"
    )
    return x.upper() if x.isascii() and x.isalpha() else ""


def write(split: str) -> None:
    """Save a reproducible account of all outputs keyed only by row and position."""
    archive = Lookup.prepare(e.prior for e in examples(split))
    print("loaded", sum(map(len, archive.tables.values())), "columns", flush=True)
    n = 0
    with (WORK / f"{split}.choices").open("w", encoding="utf-8") as out:
        for n, e in enumerate(examples(split), 1):
            choices = Reading(e.prior, archive).answers()
            if n == 1:
                out.write("\t".join(("row", "col", *choices)) + "\n")
            out.write("\t".join((str(e.row), str(e.column), *choices.values())) + "\n")
    print(n, "openings", flush=True)


def trace(prefixes: list[str]) -> None:
    """Show the training counts and decisions for openings ending with (."""
    words = [tuple(tokenize(text).split()) for text in prefixes]
    if any(not w or w[-1] != MARK for w in words):
        raise ValueError("End each prompt at an open parenthesis")
    archive = Lookup.prepare(w[:-1] for w in words)
    for w in words:
        row = Reading(w[:-1], archive)
        print(" ".join(w))
        for family in ("simple", "revised", *LITERAL):
            print(family, repr(row.columns[family]), row.find(family, "pair"))
            if family in FAMILIES:
                print(row.find(family, "mask"), row.mask(family))
        print("short form", row.given_form())
        print("open next", row.open("z"))
        print("open first two", row.open("pair"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--prompt", action="append")
    args = parser.parse_args()
    if args.prompt:
        trace(args.prompt)
    else:
        write(args.split)
