"""Compare original and anonymous choices after both sets of replies are sealed."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.order.delete.aliases.write import (
    NAMES,
    OUT,
    PATTERN,
    masked,
)
from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.score import cases
from ai.training.descriptions.order.delete.write import METHODS, read
from ai.training.descriptions.order.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.order.delete.score import Case
    from ai.training.descriptions.order.delete.write import Proposal


FIELDS = (
    "questions",
    "available",
    "aliases",
    "ties",
    "changed",
    "original_mass",
    "original_order",
    "correct_mass",
    "correct_order",
    "alias_mass",
    "alias_order",
    "mass_gain",
    "mass_loss",
    "order_gain",
    "order_loss",
)


def verify(
    original: Proposal, hidden: Proposal, shown: Proposal, *, reverse: bool
) -> None:
    """Verify all translations without consulting any omitted words."""
    if original.known != shown.known or original.paragraph != shown.paragraph:
        raise ValueError("Different underlying question")
    if any(
        q.observations != original.observations
        or q.alternatives != original.alternatives
        or q.licensed != original.licensed
        or q.known != original.known
        for q in (shown, hidden)
    ):
        raise ValueError("Different alternatives or positions")
    row = " ".join(original.known) + "\t" + original.paragraph
    expected, names = masked(row, reverse=reverse)
    if expected != " ".join(hidden.known) + "\t" + hidden.paragraph + "\n":
        raise ValueError("Wrong transformed paragraph")
    for method in METHODS:
        anonymous = hidden.choices[method]
        value = anonymous.word
        restore = names[value] if PATTERN.fullmatch(value) else value
        if shown.choices[method] != anonymous._replace(word=restore):
            raise ValueError("Different translation")
    if shown.choices["literal"] != original.choices["literal"]:
        raise ValueError("Literal choice used the concealed names")
    prior = original.choices["generic"]
    now = shown.choices["generic"]
    if prior.evidence[:2] != now.evidence[:2]:
        raise ValueError("Different displacement evidence")
    if not original.observations and (
        prior[1:] != now[1:] or (prior.ties <= 1 and prior.word != now.word)
    ):
        raise ValueError("Lexical information changed an unsupported decision")


def groups(x: Case, prior: Proposal) -> Iterator[str]:
    """Keep the same article exclusions for all controls and both naming orders."""
    yield "all"
    if len(set(x.prior.bag)) != len(x.prior.bag):
        yield "repeated"
        yield "still_visible" if x.word in prior.known else "other_repeated"
        return
    yield "distinct"
    yield "local" if x.local else "absent"
    if x.prior.seen:
        yield "known_bag"
    else:
        yield "new_bag"
        yield "new_local" if x.local else "new_absent"
    if prior.observations:
        yield "known_remainder"
    else:
        yield "new_remainder"
        if prior.choices["generic"].ties == 1:
            yield "new_remainder_unique"


def decision(method: str, x: Case, prior: Proposal, hidden: Proposal) -> Counter[str]:
    """Count whether the missing Mass was selected by name or by alias."""
    old = prior.choices[method].word
    selected = x.given.choices[method]
    encoded = bool(PATTERN.fullmatch(hidden.choices[method].word))
    correct = selected.word == x.word
    previous = old == x.word
    order = x.prior.winners["joint"][0] == x.prior.truth
    if encoded and (selected.word in prior.known or (correct and not x.local)):
        raise ValueError("Used an unavailable position")
    return Counter(
        questions=1,
        available=bool(selected.word),
        aliases=encoded,
        ties=selected.ties > 1,
        changed=selected.word != old,
        original_mass=previous,
        original_order=previous and order,
        correct_mass=correct,
        correct_order=correct and order,
        alias_mass=encoded and correct,
        alias_order=encoded and correct and order,
        mass_gain=correct and not previous,
        mass_loss=previous and not correct,
        order_gain=correct and not previous and order,
        order_loss=previous and not correct and order,
    )


def measure(folder: Path, source: Path, training: Path, *, reverse: bool) -> None:
    """Use a private scoring directory for the first join with the omitted words."""
    results: dict[str, dict[str, Counter[str]]] = defaultdict(
        lambda: {method: Counter[str]() for method in METHODS}
    )
    with TemporaryDirectory(dir=folder) as tmp:
        scoring = Path(tmp)
        for suffix in ("asks", "proposed", "orders", "ordered", "pointers"):
            path = folder / "restore" / f"dev.{suffix}"
            (scoring / path.name).hardlink_to(path)
        (scoring / "dev.gold").hardlink_to(source / "dev.gold")
        for item, original, hidden in zip(
            cases("dev", scoring, training),
            read("dev", source),
            read("dev", folder),
            strict=True,
        ):
            verify(original, hidden, item.given, reverse=reverse)
            names = list(groups(item, original))
            for method in METHODS:
                counts = decision(method, item, original, hidden)
                for name in names:
                    results[name][method].update(counts)
    with (folder / "dev.score.tsv").open("w", encoding="utf-8") as output:
        print("group", "method", *FIELDS, sep="\t", file=output)
        for name, table in sorted(results.items()):
            for method in METHODS:
                row = table[method]
                print(
                    name, method, *(row[key] for key in FIELDS), sep="\t", file=output
                )
                if method == "generic" and name in {"distinct", "new_remainder_unique"}:
                    print(folder.name, name, *(row[k] for k in FIELDS))


if __name__ == "__main__":
    for setting in NAMES:
        measure(OUT / setting, DIRECTORY, WORK, reverse=setting == "descending")
