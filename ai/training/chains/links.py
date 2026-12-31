"""Follow one inferred Collection into another article and compare the return evidence."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.relations.checks import inside, segments
from ai.training.relations.transfer import align, cells, form, occurrences, spans

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from ai.training.relations.checks import Cut
    from ai.training.relations.transfer import Examples, Row, Table

type Scores = dict[str, int]
type Rankings = dict[str, Scores]
type Chain = dict[str, list[str]]
type Predictions = dict[str, list[Chain]]


def winners(scores: Scores) -> list[str]:
    """Keep all distinct positive maxima."""
    best = max(scores.values(), default=0)
    return sorted(w for w, score in scores.items() if best and score == best)


@dataclass
class Relation:
    """Keep the signed positions, forms, inner cuts and positions among forms."""

    table: Table
    cuts: set[Cut]
    ranks: Counter[int] = field(default_factory=Counter)

    def compatible(self, row: Row) -> Iterator[tuple[int, int, str]]:
        """Enumerate observed forms, including allowed parts of a wider Mass."""
        widths = sorted({len(pattern) for pattern in self.table.forms})
        for start, word in enumerate(row):
            for width in widths:
                end = start + width
                if end <= len(row) and form(row[start:end]) in self.table.forms:
                    yield start, end, " ".join(row[start:end])
            for piece in sorted({part for part, _ in segments(word, self.cuts)}):
                yield start, start + 1, piece

    def score(self, title: str, row: Row, *, open_width: bool = False) -> Rankings:
        """Retain weaker proposals too. Their second articles could matter."""
        result: Rankings = {
            m: {}
            for m in (
                "signed",
                "reflected",
                "bag",
                "unsigned",
                "form",
                "first",
                "ordinal",
                "present",
                "earliest",
            )
        }

        def add(name: str, value: str, count: int) -> None:
            if count > result[name].get(value, 0):
                result[name][value] = count

        if open_width:
            for i, j in spans(row):
                value = " ".join(row[i:j])
                result["present"][value] = 1
                add("earliest", value, len(row) - i)
                for name, count in self.table.compare(cells(row, i, j)).items():
                    add(name, value, count)
        heading = set(title.casefold().split())
        for k, (i, j, value) in enumerate(self.compatible(row)):
            scores = self.table.compare(cells(row, i, j))
            if not open_width:
                for name, count in scores.items():
                    add(name, value, count)
            add("form", value, scores["signed"])
            add("ordinal", value, self.ranks[k])
            if not heading.intersection(value.casefold().split()):
                add("first", value, len(row) - i)
        return result


def relation(
    pages: Mapping[str, Row], examples: Examples, *, letters: bool = False
) -> Relation:
    """Accept only visible examples. Count each compatible span from Start."""
    result = (
        Relation(*inside(pages, examples))
        if letters
        else Relation(align(pages, examples), set())
    )
    for title, answer in examples:
        for k, (_, _, text) in enumerate(result.compatible(pages.get(title, ()))):
            if text == answer:
                result.ranks[k] += 1
    return result


def mentions(title: str, row: Row) -> bool:
    """Also check for a title without its parenthesized disambiguation."""
    bare = title.partition(" ( ")[0]
    return bool(bare) and any(occurrences(row, bare))


def follow(
    title: str,
    first: Rankings,
    pages: Mapping[str, Row],
    second: Relation,
    *,
    controls: bool = False,
) -> Predictions:
    """Select possible bridges without seeing any hidden name or date."""
    result: Predictions = defaultdict(list)
    links = {
        name: second.score(name, pages[name])
        for name in sorted(first["present"])
        if name != title and name in pages
    }

    def propose(method: str, scores: Scores, rule: str = "signed") -> None:
        answer: Chain = {}
        for name in winners(scores):
            answer[name] = winners(links[name][rule]) if name in links else []
        result[method].append(answer)

    direct = second.score(title, pages.get(title, ()))
    result["single"].append({"": winners(direct["signed"])})
    scores = first["signed"]
    eligible = {name: scores[name] for name in links if name in scores}
    dated = {n for n, link in links.items() if link["first"]}
    if controls:
        # Change exactly one link at a time after the original comparison.
        for name, scores_for_rule in first.items():
            propose(
                "left_" + name, {n: v for n, v in scores_for_rule.items() if n in dated}
            )
        for name in ("first", "ordinal", "bag", "unsigned", "signed", "reflected"):
            propose(
                "right_" + name, {n: v for n, v in eligible.items() if n in dated}, name
            )
        valid = {n: v for n, v in eligible.items() if links[n]["signed"]}
        best = winners(valid)
        accepted = len(best) == 1 and best == winners(first["form"])
        propose("agree", valid if accepted else {})
        # Removing the winning second article cannot change any other score.
        propose("remove", {n: v for n, v in valid.items() if n not in best})
        return dict(result)
    propose("forward", scores)
    propose("forward_form", first["form"])
    propose("heading", eligible)
    propose("back", {n: v for n, v in eligible.items() if mentions(title, pages[n])})
    for rule in ("first", "ordinal"):
        propose(rule, first[rule], rule)
    for method, left, right in (
        ("joint", "signed", "signed"),
        ("joint_form", "form", "signed"),
        ("bag", "bag", "bag"),
        ("unsigned", "unsigned", "unsigned"),
        ("reverse_first", "reflected", "signed"),
        ("reverse_last", "signed", "reflected"),
    ):
        support = {
            name: first[left].get(name, 0) * max(link[right].values(), default=0)
            for name, link in links.items()
        }
        propose(method, support, right)

    confidence = {
        n: max(link["signed"].values(), default=0) for n, link in links.items()
    }
    propose("second_only", confidence)
    propose("dated", {n: v for n, v in eligible.items() if n in dated})
    propose("supported", {n: v for n, v in eligible.items() if confidence[n]})
    compatible = {n: v for n, v in first["form"].items() if n in links}
    propose("heading_form", compatible)
    propose("supported_form", {n: v for n, v in compatible.items() if confidence[n]})
    # Rotate the feedback among the same alternatives. After choosing a name,
    # always read the final answer from that name's *real* article.
    for method, names in (
        ("rotated", sorted(eligible)),
        ("rotated_positive", sorted(n for n in eligible if confidence[n])),
    ):
        for shift in range(max(1, len(names))):
            order = names[shift:] + names[:shift]
            mixed = {
                n: eligible[n] * confidence[m]
                for n, m in zip(names, order, strict=True)
            }
            propose(method, mixed)
    return dict(result)
