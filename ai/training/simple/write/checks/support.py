"""Check for repeated inside words, repeated continuations and concentration of support."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import chain, groupby, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.checks.competition import DIR
from ai.training.simple.write.checks.effects import read
from ai.training.simple.write.checks.replay import (
    DATA,
    MAXIMUM,
    SPLITS,
    Align,
    Choices,
    load,
    rows,
    stamp,
)
from ai.training.simple.write.checks.report import (
    assess,
    digest,
    edge_kind,
    words,
    write,
)
from ai.training.simple.write.checks.returns import RULES, Group, standard

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.write.checks.effects import Proposal
    from ai.training.simple.write.checks.replay import (
        Claim,
        Key,
        Pair,
        Support,
        Votes,
        Words,
    )
    from ai.training.simple.write.checks.report import Result

PROOF = DIR / "positives.json"
FAMILIES = ("known", "known_nonmodal")
REQUIRED = (
    "all",
    "unseen",
    "modal",
    *FAMILIES,
    "known_nonmodal_both_inside",
    "known_nonmodal_new_gap_new_landing",
)


class Example(NamedTuple):
    """Keep the whole omitted sequence through both edges, and up to two later positions."""

    gap: Words
    after: Words


@dataclass(slots=True)
class Witnesses:
    """Recover the earlier positive exposures under their exact eligibility rule."""

    attempts: int = 0
    examples: list[Example] = field(default_factory=list)

    def verify(self, key: Key, vote: Votes) -> None:
        """Check modal tie order and landing spellings as well as the total."""
        sizes = Counter(len(item.gap) for item in self.examples)
        if (
            self.attempts != vote.attempted
            or list(sizes.items()) != list(vote.widths.items())
            or {x.after[0] for x in self.examples} != vote.landings
            or any((x.gap[0], x.gap[-1]) != key for x in self.examples)
        ):
            raise ValueError("Recovered examples do not match the original evidence")


type Evidence = dict[Key, Witnesses]


def recover(table: Support, data: Iterable[Pair]) -> Evidence:
    """Store each actual positive example in order of training articles."""
    items = {key: Witnesses() for key in table}
    ask = Choices(table)
    for _, s, t in data:
        index = Align(s)
        used: set[Key] = set()
        for n, u in index.walk(t):
            for key, d in ask.eligible(index, u):
                if key in used:
                    continue
                used.add(key)
                record = items[key]
                record.attempts += 1
                if s[d] != s[u] and s[d : d + 2] == t[n : n + 2]:
                    record.examples.append(Example(s[u:d], s[d : d + 2]))
    for key, examples in items.items():
        examples.verify(key, table[key])
    return items


def sealed(p: Path) -> str:
    """Reject local records differing from the preceding replay."""
    code = digest(p)
    if code != p.with_name(p.name + ".sha256").read_text(encoding="utf-8").split()[0]:
        raise ValueError(f"Altered evidence in {p}")
    return f"{code}  {p}"


def train() -> None:
    """Reconstruct the exact positives once from the two training introductions."""
    sealed(DIR / "rival2.json")
    table = load(DIR / "rival2.json")
    evidence = recover(table, rows("train"))
    packed = [[key, v.attempts, v.examples] for key, v in sorted(evidence.items())]
    PROOF.write_text(json.dumps(packed, ensure_ascii=False) + "\n", encoding="utf-8")
    stamp(PROOF)
    print(
        len(evidence),
        "keys",
        sum(len(v.examples) for v in evidence.values()),
        "positive examples",
    )


@dataclass(slots=True)
class Patterns:
    """Index only prior positive observations, never intervals from the evaluation pages."""

    table: Support
    gaps: dict[Key, set[Words]] = field(init=False)
    full: dict[Key, set[Example]] = field(init=False)

    def index(self, evidence: Evidence, strict: Support) -> None:
        """Confirm identical evidence for each earlier majority key."""
        if self.table.keys() != evidence.keys() or not strict.keys() <= evidence.keys():
            raise ValueError("Lost training key")
        self.gaps = {}
        self.full = {}
        for key, v in evidence.items():
            v.verify(key, self.table[key])
            if key in strict:
                v.verify(key, strict[key])
            self.full[key] = set(v.examples)
            self.gaps[key] = {x.gap for x in v.examples}

    def badges(self, pair: Pair, cl: Claim, *, clean: bool) -> tuple[str, ...]:
        """Describe a source-only opportunity and mark the separate duplicate screen."""
        s = pair.source
        u, d = cl.u, cl.d
        k = s[u], s[d - 1]
        vote = self.table[k]
        if vote.modal != cl.fixed or bool(cl.novel) != (s[d] not in vote.landings):
            raise ValueError("Inconsistent training marks")
        count = vote.widths[d - u]
        if not count:
            return ("all", "unseen")
        row = Example(s[u:d], s[d : d + 2])
        new = row.gap not in self.gaps[k]
        known = "modal" if d - u == cl.fixed else "known_nonmodal"
        labels = [
            "once" if count == 1 else "several",
            "new_gap" if new else "repeated_gap",
            "new_landing" if cl.novel else "repeated_landing",
            "repeated_pattern" if row in self.full[k] else "new_pattern",
            edge_kind(k),
        ]
        if new and cl.novel:
            labels.append("new_gap_new_landing")
        if max(d, u + cl.fixed) + 1 < len(s):
            labels.append("both_inside")
        if len(row.after) == 2 and all(
            w.isalpha() for w in (*s[u : u + 2], *row.after)
        ):
            labels.append("alphabetic_choices")
        if clean:
            labels.append("clean")
        names = ["all", "known", known]
        return (*names, *(f"{x}_{q}" for x in names if x in FAMILIES for q in labels))


def restore() -> Patterns:
    """Use the sealed examples only with the tables for which they were recovered."""
    packed = json.loads(PROOF.read_text(encoding="utf-8"))
    seen = {
        (a, b): Witnesses(n, [Example(tuple(x), tuple(y)) for x, y in contents])
        for (a, b), n, contents in packed
    }
    evidence = Patterns(load(DIR / "rival2.json"))
    evidence.index(seen, load(DIR / "all2.json"))
    return evidence


def first(key: Key, cut: int, s: Words, aligned: list[tuple[int, int]]) -> bool:
    """Check earlier opportunities directly, even if that key lost the competition."""
    return not any(
        n < cut
        and u + 2 < len(s)
        and s[u] == key[0]
        and key[1] in s[u + 1 : min(len(s) - 1, u + MAXIMUM)]
        for n, u in aligned
    )


class Case(NamedTuple):
    """Keep the proposed positions separate from the author-based novelty screen."""

    label: str
    page: int
    key: Key
    groups: tuple[str, ...]
    outcomes: dict[str, Result]
    two: Words
    six: Words

    def cases(self, seen: set[Words]) -> Iterator[str]:
        """Add groups defined only after writing."""
        yield from self.groups
        for name in FAMILIES:
            if name not in self.groups:
                continue
            if len(self.two) == 2:
                if all(x.isalpha() for x in self.two):
                    yield f"{name}_alphabetic_author"
                yield f"{name}_two_seen" if self.two in seen else f"{name}_two_absent"
            if len(self.six) == 6:
                yield f"{name}_six_seen" if self.six in seen else f"{name}_six_absent"


def select(
    pat: Patterns, data: Iterable[Pair], ledger: Iterable[Proposal], clean: set[int]
) -> Iterator[Case]:
    """Filter sealed proposals by a separate calculation of first exposure."""
    choices = (p for p in ledger if p.label in RULES)
    groups = groupby(choices, key=lambda p: p.claim.page)
    block = next(groups, None)
    for pair in data:
        page, s, t = pair
        if block is None or page != block[0]:
            continue
        aligned = list(Align(s).walk(t))
        for item in block[1]:
            cl = item.claim
            key = s[cl.u], s[cl.d - 1]
            if first(key, cl.cut, s, aligned):
                yield Case(
                    item.label,
                    page,
                    key,
                    pat.badges(pair, cl, clean=page in clean),
                    assess(pair, cl),
                    t[cl.cut : cl.cut + 2],
                    words(t, cl.cut),
                )
        block = next(groups, None)
    if block is not None:
        raise ValueError("Extra proposals")


def matching(cases: Iterable[Case], data: Iterable[Pair]) -> set[Words]:
    """Search for exact author spans in either training introduction, never across boundaries."""
    pairs: set[Words] = set()
    longer: set[Words] = set()
    for case in cases:
        if len(case.two) == 2:
            pairs.add(case.two)
        if len(case.six) == 6:
            longer.add(case.six)
    starts = {q[0] for q in longer}
    found: set[Words] = set()
    for _, s, t in data:
        for line in (s, t):
            found.update(pairs.intersection(pairwise(line)))
            if starts:
                stripped = tuple(w for w in line if any(map(str.isalnum, w)))
                for n, x in enumerate(stripped):
                    if x in starts and stripped[n : n + 6] in longer:
                        found.add(stripped[n : n + 6])
    return found


@dataclass(slots=True)
class Influence:
    """Keep the effect of deleting each single key and each right-edge spelling."""

    scores: Group = field(default_factory=Group)
    by_key: dict[str, Counter[Key]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    by_right: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )

    def record(self, row: Case) -> None:
        """Keep zero differences when both continuations are incorrect."""
        self.scores.add(row.page, row.outcomes)
        for ref in ("copy", "fixed"):
            delta = int(row.outcomes["move"].two) - int(row.outcomes[ref].two)
            self.by_key[ref][row.key] += delta
            self.by_right[ref][row.key[1]] += delta

    def publish(self) -> dict[str, int]:
        """Check the sum of effects and give extrema after removal."""
        out = self.scores.export()
        for k in ("n", "available_two", "move_two", "copy_two", "fixed_two"):
            out.setdefault(k, 0)
        for ref in ("copy", "fixed"):
            for part, counts in (
                ("key", self.by_key[ref]),
                ("right", self.by_right[ref]),
            ):
                total = counts.total()
                if total != out[f"net_{ref}"]:
                    raise ValueError("Inconsistent aggregate effect")
                out[part + "_count"] = len(counts)
                prefix = f"{part}_{ref}"
                out[prefix + "_up"] = sum(d > 0 for d in counts.values())
                out[prefix + "_down"] = sum(d < 0 for d in counts.values())
                out[prefix + "_min"] = total - max(counts.values(), default=0)
                out[prefix + "_max"] = total - min(counts.values(), default=0)
        return out


def gather(
    cases: Iterable[Case], seen: set[Words], prior: dict[str, dict[str, int]]
) -> dict[str, dict[str, int]]:
    """Require exact agreement with the full first-eligible and width subsets."""
    table: dict[str, Influence] = defaultdict(Influence)
    for case in cases:
        for name in case.cases(seen):
            table[f"{case.label}_{name}"].record(case)
    for label in RULES:
        for name in REQUIRED:
            table.setdefault(f"{label}_{name}", Influence())
        for now, then in (
            ("all", "first_eligible"),
            ("known", "first_eligible_known_width"),
            ("unseen", "first_eligible_unseen_width"),
        ):
            result = table[f"{label}_{now}"].scores.export()
            previous = prior.get(f"{label}_{then}", {})
            if any(v != previous.get(k, 0) for k, v in result.items()):
                raise ValueError(f"Disagreement on first exposure in {label} {now}")
    return {name: table[name].publish() for name in sorted(table)}


def questions(study: str, pat: Patterns) -> tuple[list[Case], list[str]]:
    """Record the clean list and input ledger before reading the corresponding texts."""
    split = study.removeprefix("different-")
    other = study != split
    clean = (DATA / "different" if other else DATA) / f"{split}.clean"
    ledger = DIR / f"{study}.tsv"
    marks = [sealed(ledger), f"{digest(clean)}  {clean}"]
    records = list(
        select(
            pat,
            rows(split, different=other),
            read(ledger),
            set(map(int, clean.read_text(encoding="utf-8").splitlines())),
        )
    )
    return records, marks


def evaluate(studies: list[str]) -> None:
    """Share only the pass over training paragraphs across explicitly listed cohorts."""
    marks = [sealed(p) for p in (PROOF, *(DIR / f"{k}.json" for k in RULES))]
    pat = restore()
    requests = {name: questions(name, pat) for name in studies}
    seen = matching(
        chain.from_iterable(items for items, _ in requests.values()), rows("train")
    )
    for name, (records, these) in requests.items():
        folder = DIR / name
        prior = folder / "returns.tsv"
        table = gather(records, seen, standard(prior))
        write(folder / "support.tsv", table)
        verified = [*marks, *these, f"{digest(prior)}  {prior}"]
        (folder / "support_verified.txt").write_text(
            "\n".join(verified) + "\n", encoding="utf-8"
        )
        for key in (
            "known_nonmodal",
            "known_nonmodal_both_inside",
            "known_nonmodal_new_gap_new_landing",
        ):
            print(
                name,
                key,
                *(
                    table[f"rival2_{key}"][k]
                    for k in (
                        "available_two",
                        "move_two",
                        "copy_two",
                        "fixed_two",
                        "key_fixed_min",
                    )
                ),
            )


def main() -> None:
    """Run only on named splits for which the earlier checks are complete."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "study",
        nargs="+",
        choices=("train", *SPLITS, *(f"different-{s}" for s in SPLITS)),
    )
    a = parser.parse_args()
    if a.study == ["train"]:
        train()
    elif "train" in a.study:
        parser.error("Recover training observations separately")
    else:
        evaluate(a.study)


if __name__ == "__main__":
    main()
