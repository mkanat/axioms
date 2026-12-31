"""Compare both ledgers first. Group author agreements only after verifying all fields."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import islice, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.checks.replay import OUT, SPLITS, Align, Claim, load, rows

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.write.checks.replay import Key, Pair, Support, Votes, Words


def digest(path: Path) -> str:
    """Compare by content and verify the independently recorded commitment."""
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if path.parent == OUT:
        expected = (
            path.with_name(path.name + ".sha256").read_text(encoding="utf-8").split()[0]
        )
        if expected != actual:
            raise ValueError(f"Changed replay {path}")
    return actual


def ballots(path: Path) -> Iterator[Claim]:
    """Read named fields in their specified order."""
    with path.open("r", encoding="utf-8", newline="") as f:
        table = csv.DictReader(f, delimiter="\t")
        if not set(Claim._fields) <= set(table.fieldnames or []):
            raise ValueError(f"Missing fields from {path}")
        for row in table:
            yield Claim(*(int(row[k]) for k in Claim._fields))


type Ballots = dict[tuple[int, int], Claim]


def verify(replay: Path, writer: Path) -> Ballots:
    """Require exactly the same issuance order, with unique questions and no extras."""
    verified: Ballots = {}
    for a, b in zip(ballots(replay), ballots(writer), strict=True):
        if a != b or (a.page, a.cut) in verified:
            raise ValueError((a, b))
        verified[(a.page, a.cut)] = a
    return verified


class Result(NamedTuple):
    """Boolean outcomes in the same order for every candidate continuation."""

    next: bool
    two: bool
    through: bool
    six: bool


def words(text: Words, pos: int) -> Words:
    """Take six spellings with at least one alphanumeric character."""
    return tuple(
        islice((token for token in text[pos:] if any(map(str.isalnum, token))), 6)
    )


def assess(pair: Pair, claim: Claim) -> dict[str, Result]:
    """Score a fresh right edge, a fixed width and no movement on the same cut."""
    n = claim.cut
    src = pair.source
    expected = pair.target[n : n + 2]
    lexical = words(pair.target, n)
    fixed = claim.u + claim.fixed

    def score(at: int) -> Result:
        if at > len(src):
            return Result(next=False, two=False, through=False, six=False)
        proposal = src[at : at + 2]
        exact = proposal == expected
        return Result(
            proposal[:1] == expected[:1],
            len(expected) == 2 and exact,
            exact,
            len(lexical) == 6 and lexical == words(src, at),
        )

    return {
        "available": Result(
            next=True, two=len(expected) == 2, through=True, six=len(lexical) == 6
        ),
        "move": score(claim.d),
        "copy": score(claim.u),
        "fixed": score(fixed),
        "fallback": score(fixed if fixed <= len(src) else claim.u),
    }


@dataclass(slots=True)
class Comparison:
    """Keep signed page effects in addition to overlapping opening counts."""

    total: Counter[str] = field(default_factory=Counter)
    signs: Counter[int] = field(default_factory=Counter)

    def count(self, page: int, scores: dict[str, Result]) -> None:
        """Add the matched observations for one question."""
        self.total["n"] += 1
        self.signs[page] += int(scores["move"].two) - int(scores["fixed"].two)
        for key, answer in scores.items():
            for label, hit in zip(Result._fields, answer, strict=True):
                self.total[f"{key}_{label}"] += hit
            if key in {"fixed", "copy"}:
                self.total[f"won_{key}"] += scores["move"].two and not answer.two
                self.total[f"lost_{key}"] += answer.two and not scores["move"].two

    def summarize(self) -> dict[str, int]:
        """Verify paired identities before reporting gains and losses."""
        t = self.total
        for k in ("fixed", "copy"):
            if t[f"{k}_two"] + t[f"won_{k}"] != t["move_two"] + t[f"lost_{k}"]:
                raise ValueError("Counts do not partition the matched questions")
        if self.signs.total() != t["move_two"] - t["fixed_two"]:
            raise ValueError("Page and opening effects disagree")
        return {
            "pages": len(self.signs),
            "up": sum(x > 0 for x in self.signs.values()),
            "down": sum(x < 0 for x in self.signs.values()),
            **t,
            "net_fixed": self.signs.total(),
            "net_copy": t["move_two"] - t["copy_two"],
        }


def edge_kind(key: Key) -> str:
    """Describe surface spelling after all choices."""
    if all(x.isalpha() for x in key):
        return "alpha_edges"
    if not any(map(str.isalnum, "".join(key))):
        return "punctuation_edges"
    if any(map(str.isnumeric, "".join(key))):
        return "digit_edge"
    return "mixed_edges"


def bin_width(w: int) -> str:
    """Keep narrow widths separate."""
    if w <= 6:
        return f"width_{w}"
    if w <= 12:
        return "width_7_12"
    if w <= 24:
        return "width_13_24"
    return "width_25_64"


def strata(pair: Pair, cl: Claim, key: Key, e: Votes) -> Iterator[str]:
    """All overlap or availability labels are used in scoring only."""
    s, t = pair.source, pair.target
    u, d, n = cl.u, cl.d, cl.cut
    width = d - u
    yield "all"
    yield edge_kind(key)
    yield bin_width(width)
    yield "novel_landing" if cl.novel else "seen_landing"
    yield "seen_width" if width in e.widths else "novel_width"
    yield "modal" if width == cl.fixed else "nonmodal"
    yield "first_change_visible" if t[:n] != s[:n] else "identical_opening"
    if u + cl.fixed > len(s):
        yield "fixed_overshoot"
    elif u + cl.fixed == len(s):
        yield "fixed_end"
    else:
        yield "fixed_inside"
    if s[u] != s[d]:
        yield "new_first"
    else:
        yield "same_first"
    if n == len(t):
        yield "author_end"
    elif s[u] == t[n]:
        yield "author_kept_first"
    else:
        yield "author_changed_first"
    if d + 1 < len(s) and s[d].isalpha() and s[d + 1].isalpha():
        yield "two_letters_landed"


@dataclass(slots=True)
class Panel:
    """Count every eligible issue and both first-per-subject and first-per-edge cases."""

    table: Support
    groups: dict[str, Comparison] = field(
        default_factory=lambda: defaultdict(Comparison)
    )
    keys: dict[Key, Comparison] = field(default_factory=lambda: defaultdict(Comparison))
    broad: dict[str, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))
    rows: Counter[str] = field(default_factory=Counter)
    largest: Key | None = field(init=False)

    def __post_init__(self) -> None:
        """Most supporting training articles, then lexicographic order."""
        self.largest = min(
            self.table, key=lambda k: (-self.table[k].positive, k), default=None
        )

    def pages(self, pair: Pair, claim: Claim, used: set[Key]) -> None:
        """Process one proposal in article order."""
        s = pair.source
        key = s[claim.u], s[claim.d - 1]
        groups = set(strata(pair, claim, key, self.table[key]))
        if not used:
            groups.add("first_page")
        if key not in used:
            groups.add("first_key_on_page")
        if key not in self.keys:
            groups.add("first_key")
        if key != self.largest:
            groups.add("without_largest")
        used.add(key)
        outcome = assess(pair, claim)
        self.keys[key].count(pair.page, outcome)
        for g in groups:
            self.groups[g].count(pair.page, outcome)

    def observe(self, pair: Pair, answers: Ballots) -> None:
        """Check which source readings are possible at every prefix before counting gains."""
        page, s, t = pair
        self.rows["all"] += 1
        self.rows["empty_source"] += not s
        self.rows["empty_target"] += not t
        if not s or not t:
            return
        self.rows["paired"] += 1
        singles = set(s)
        sequences = set(pairwise(s))
        prior: set[Key] = set()
        aligned = dict(Align(s).walk(t))
        used: set[Key] = set()
        for n in range(1, len(t) + 1):
            if n > 1:
                prior.add((t[n - 2], t[n - 1]))
            labels = ["all"]
            if n in aligned:
                labels.append("aligned")
            if (item := answers.pop((page, n), None)) is not None:
                if item.u != aligned[n]:
                    raise ValueError("Disagreement about source position")
                labels.append("issued")
                if not used:
                    labels.append("first_page")
                self.pages(pair, item, used)
            for label in labels:
                self.cover(label, singles, sequences, prior, t[n : n + 2])

    def cover(
        self,
        label: str,
        singles: set[str],
        sequences: set[Key],
        prior: set[Key],
        future: Words,
    ) -> None:
        """Separate missing words from words which never shared the required positions."""
        score = self.broad[label]
        score["cuts"] += 1
        if not future:
            score["immediate_end"] += 1
            return
        score["next_real"] += 1
        score["next_absent"] += future[0] not in singles
        if len(future) == 2:
            score["two_real"] += 1
            k = future[0], future[1]
            score["two_absent"] += k not in sequences
            score["two_unsupplied"] += k not in sequences and k not in prior
            score["apart"] += k not in sequences and all(x in singles for x in k)


def write(path: Path, table: dict[str, dict[str, int]]) -> None:
    """Use a fixed column for each measurement present in any row."""
    fields = list(dict.fromkeys(k for row in table.values() for k in row))
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(["group", *fields])
        for label, row in sorted(table.items()):
            out.writerow([label, *(row.get(k, 0) for k in fields)])


def summarize(
    votes: Support, claims: Ballots, pairs: Iterable[Pair], folder: Path
) -> None:
    """Publish signed effects and availability on all questions."""
    panel = Panel(votes)
    for pair in pairs:
        panel.observe(pair, claims)
    if claims:
        raise ValueError("Surplus issues")
    if (
        "all" in panel.groups
        and panel.groups["all"].total["n"] != panel.broad["issued"]["cuts"]
    ):
        raise ValueError("Coverage count mismatch")
    write(folder / "coverage.tsv", {k: dict(v) for k, v in panel.broad.items()})
    write(folder / "groups.tsv", {k: v.summarize() for k, v in panel.groups.items()})
    keys = {k: str(i) for i, k in enumerate(sorted(votes))}
    write(
        folder / "keys.tsv",
        {
            keys[k]: {
                "positive": votes[k].positive,
                "attempts": votes[k].attempted,
                **v.summarize(),
            }
            for k, v in panel.keys.items()
        },
    )
    write(folder / "articles.tsv", {"articles": dict(panel.rows)})
    print(panel.rows)
    if "all" in panel.groups:
        print(panel.groups["all"].summarize())


def main() -> None:
    """Read only the specified evaluation split after independent issuance."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    name = ("different-" if args.different else "") + args.split
    ours = OUT / f"{name}.tsv"
    theirs = OUT.parent / f"{name}.land.tsv"
    evidence = OUT / "evidence.json"
    printed = [f"{digest(p)}  {p}" for p in (evidence, ours, theirs)]
    verified = verify(ours, theirs)
    folder = OUT / name
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "verified.txt").write_text(
        "\n".join([*printed, f"{len(verified)} issues agree exactly"]) + "\n",
        encoding="utf-8",
    )
    summarize(
        load(evidence), verified, rows(args.split, different=args.different), folder
    )


if __name__ == "__main__":
    main()
