"""Summarize recorded word relationships while keeping conflicting labels."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.simple.mobility.answers import discovery_counts, latest, lexical
from ai.training.simple.mobility.corroborate import (
    HERE,
    assignments,
    lexicons,
    spelling,
)
from ai.training.simple.mobility.positions import entries
from ai.training.simple.mobility.prefer import PREFER
from ai.training.simple.mobility.train import OUT
from ai.training.simple.mobility.words import DEST, Fact

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.mobility.corroborate import Key
    from ai.training.simple.mobility.positions import Entry

LABELS = (
    "synonym",
    "antonym",
    "near",
    "conflict",
    "alternative",
    "inflection",
    "broader",
    "narrower",
    "coordinate",
    "direct",
    "inverse",
    "any_main",
    "any_link",
)
COVER = ("both_heads", "one_head", "no_head")
FACTS = {
    "synonyms": "synonym",
    "antonyms": "antonym",
    "near": "near",
    "alt_of": "alternative",
    "form_of": "inflection",
    "coordinate_terms": "coordinate",
}


@dataclass
class Reference:
    """Separate headword coverage, spelling, direction, and each relationship label."""

    heads: set[str] = field(default_factory=set)
    links: defaultdict[Key, set[str]] = field(default_factory=lambda: defaultdict(set))

    def flags(self, key: Key) -> set[str]:
        """Read every label attached to the offered terms in either direction."""
        x, y = key
        coverage = COVER[int(x not in self.heads) + int(y not in self.heads)]
        forward = self.links.get((x, y), set())
        backward = self.links.get((y, x), set())
        labels = forward | backward
        result = {FACTS[k] for k in labels if k in FACTS}
        if "synonyms" in forward:
            result.add("direct")
        if "synonyms" in backward:
            result.add("inverse")
        if "hypernyms" in forward or "hyponyms" in backward:
            result.add("broader")
        if "hyponyms" in forward or "hypernyms" in backward:
            result.add("narrower")
        if {"synonym", "antonym"} <= result:
            result.add("conflict")
        if result:
            result.add("any_main")
        if labels:
            result.add("any_link")
        result.add(coverage)
        return result


def inventory(folder: Path) -> dict[str, Reference]:
    """Keep source-marked and folded matches apart from exact sense-level records."""
    local = Reference()
    broad = Reference()
    literal = Reference()
    with (folder / "heads.tsv").open(encoding="utf-8") as f:
        for line in f:
            word, strict, loose = line.rstrip("\n").split("\t")
            if strict == "1":
                local.heads.add(word)
                literal.heads.add(word)
            if loose == "1":
                broad.heads.add(word)
    with (folder / "relations.tsv").open(encoding="utf-8") as f:
        for line in f:
            h, t, k, *rest = line.rstrip("\n").split("\t")
            r = Fact(h, t, k, *map(int, rest))
            broad.links[(h.casefold(), t.casefold())].add(k)
            if (
                (h, t) == (h.casefold(), t.casefold())
                and r.sense >= 0
                and not r.source
                and not r.entry_source
            ):
                local.links[(h, t)].add(k)
    with (folder / "literal.tsv").open(encoding="utf-8") as f:
        for line in f:
            h, t, k, *_ = line.rstrip("\n").split("\t")
            literal.links[(h, t)].add(k)
    return {"local": local, "broad": broad, "literal": literal}


def groups(tables: dict[str, list[Entry]]) -> Iterator[tuple[str, str, list[Entry]]]:
    """Separate new discoveries from prior repeated cases across all procedures."""
    main = tables["paired"]
    original = {spelling(e) for e in main}
    hits = discovery_counts(main)
    for method, lexicon in tables.items():
        yield method, "all", lexicon
        for r in range(1, 4):
            yield method, f"round-{r}", [e for e in lexicon if e.round == r]
        yield method, "later", [e for e in lexicon if e.round > 1]
        if method != "paired":
            yield method, "extra", [e for e in lexicon if spelling(e) not in original]
    for r in (2, 3):
        yield (
            "paired",
            f"new-{r}",
            [
                e
                for e, h in zip(main, hits, strict=True)
                if e.round == r and latest(e, h)
            ],
        )
    for r in range(1, 4):
        within = [e for e in main if e.round == r]
        yield "paired", f"single-{r}", [e for e in within if len(e.x) + len(e.y) == 2]
        yield (
            "paired",
            f"collection-{r}",
            [e for e in within if len(e.x) + len(e.y) > 2],
        )
        yield "paired", f"distinct-{r}", [e for e in within if lexical(e)]
    for kind, folder in [("strong", OUT / "strong"), ("prefer", PREFER)]:
        for path in sorted(folder.glob("*.tsv")):
            yield kind, path.stem, entries(path)


def summarize(
    folder: Path, tables: dict[str, list[Entry]], sources: dict[str, Reference]
) -> None:
    """Use proposal counts as denominators, including missing headwords and links."""
    original = {spelling(e) for e in tables["paired"]}
    with (folder / "counts.tsv").open("w", encoding="utf-8") as out:
        print(
            "reference",
            "table",
            "group",
            "entries",
            "in_primary",
            *COVER,
            *LABELS,
            sep="\t",
            file=out,
        )
        for name, group, lexicon in groups(tables):
            if not lexicon:
                continue
            keys = {spelling(e) for e in lexicon}
            if len(keys) != len(lexicon):
                raise ValueError("A proposal appeared more than once")
            for level, source in sources.items():
                counts = Counter(label for key in keys for label in source.flags(key))
                print(
                    level,
                    name,
                    group,
                    len(keys),
                    len(keys & original),
                    *(counts[t] for t in (*COVER, *LABELS)),
                    sep="\t",
                    file=out,
                )


@dataclass
class Matched:
    """Use the two paired original and two switched links as one matched question."""

    original: int = 0
    switched: int = 0
    wins: int = 0
    ties: int = 0
    losses: int = 0

    def add(self, a: int, b: int) -> None:
        """Count both link-level and assignment-level differences."""
        self.original += a
        self.switched += b
        self.wins += a > b
        self.ties += a == b
        self.losses += a < b


def rival_checks(source: Reference) -> dict[tuple[str, str, str], Matched]:
    """Check switched pairings with full or restricted head coverage."""
    groups_seen: defaultdict[tuple[str, str, str], Matched] = defaultdict(Matched)
    for trial in assignments(HERE / "rivals.tsv"):
        a, b, c, d = (
            source.flags(key) for key in (trial.a, trial.b, *trial.switches())
        )
        samples = ["all"]
        if "both_heads" in a & b:
            samples.append("covered")
        for sample in samples:
            for relation in LABELS:
                original = (relation in a) + (relation in b)
                switched = (relation in c) + (relation in d)
                groups_seen[(trial.kind, sample, relation)].add(original, switched)
    return dict(groups_seen)


def matched(folder: Path, sources: dict[str, Reference]) -> None:
    """Keep full-coverage comparisons distinct and retain matching ties."""
    with (folder / "matched.tsv").open("w", encoding="utf-8") as f:
        print(
            "level",
            "allocation",
            "sample",
            "relation",
            "questions",
            "original",
            "switched",
            "wins",
            "ties",
            "losses",
            sep="\t",
            file=f,
        )
        for level, ref in sources.items():
            for key, c in sorted(rival_checks(ref).items()):
                print(
                    level,
                    *key,
                    c.wins + c.ties + c.losses,
                    c.original,
                    c.switched,
                    c.wins,
                    c.ties,
                    c.losses,
                    sep="\t",
                    file=f,
                )


def report() -> None:
    """Write the lexical assessment without changing any proposal."""
    refs = inventory(DEST)
    tables = lexicons()
    summarize(DEST, tables, refs)
    matched(DEST, refs)
    with (DEST / "proposals.tsv").open("w", encoding="utf-8") as f:
        print("x", "y", "round", "support", *refs, sep="\t", file=f)
        for e in tables["paired"]:
            key = spelling(e)
            labels = [",".join(sorted(ref.flags(key))) for ref in refs.values()]
            print(*key, e.round, e.support, *labels, sep="\t", file=f)


if __name__ == "__main__":
    report()
