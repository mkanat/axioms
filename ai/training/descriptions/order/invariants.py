"""Check algebraic identities on all saved replies, without opening any references."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.order.delete.prepare import DIRECTORY
from ai.training.descriptions.order.delete.reserve import OUT
from ai.training.descriptions.order.delete.write import read
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import RULES, endpoints, unpack
from ai.training.descriptions.order.write import STUDIES, data

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.order.delete.write import Proposal


def check_order(request: str, raw: str, *, restricted: bool) -> bool:
    """Test equivalent rankings and controls that must agree without a direction."""
    total, observed, *columns = raw.rstrip("\n").split("\t")
    ranks = dict(zip(RULES, columns, strict=True))
    if ranks["literal"] != ranks["direct"]:
        raise ValueError("Giving full counts first or last must be equivalent here")
    if not restricted and observed != "-":
        used = unpack(observed, int(total))
        if any(i not in used for i in unpack(ranks["direct"], int(total))):
            raise ValueError(
                "An unobserved order beat an observed one without directional votes"
            )
    positions = endpoints(request.split("\t")[1])
    if not any(0 < b < c for _, b in positions for c, _ in positions):
        if any(ranks[t] != ranks["joint"] for t in ("sign", "unsigned", "mirror")):
            raise ValueError("Equivalent direction profiles gave different answers")
        if ranks["source"] != ranks["direct"]:
            raise ValueError("No direction was available to favor one order")
        return True
    return False


def ordered(
    questions: Path, replies: Path, *, restricted: bool = False
) -> Iterator[tuple[str, str]]:
    """Visit all lines in the two files and require complete agreement in length."""
    n = ambiguous = 0
    with (
        questions.open(encoding="utf-8") as items,
        replies.open(encoding="utf-8") as results,
    ):
        if next(results).split() != ["count", "observed", *RULES]:
            raise ValueError("Unexpected response columns")
        for request, response in zip(items, results, strict=True):
            n += 1
            ambiguous += check_order(request, response, restricted=restricted)
            yield request, response
    print(replies.name, n, "orders", ambiguous, "without any strict direction")


def check_combined(item: Proposal) -> None:
    """Verify fallbacks on observed and unobserved supplied multisets."""
    choices = item.choices
    if item.observations:
        if (
            choices["backoff"] != choices["position"]
            or choices["combined"] != choices["inside"]
        ):
            raise ValueError("Unexpected broadening with an available remainder")
    else:
        if choices["literal"].word or choices["position"].word:
            raise ValueError("Filling without any witness")
        if (
            not choices["generic"]
            == choices["backoff"]
            == choices["combined"]
            == choices["exchange"]
        ):
            raise ValueError("Disagreement with the required broader rule")


def check_words(item: Proposal) -> bool:
    """Verify transfers stay in the input and fallbacks agree with their originals."""
    check_combined(item)
    choices = item.choices
    prose = item.paragraph.split()
    shown = set(prose)
    if item.licensed:
        first = prose.index(choices["position"].word) + 1
        if first not in item.licensed:
            raise ValueError("Signed proposal outside supported positions")
    elif choices["position"] != choices["presence"]:
        raise ValueError("A fallback changed the literal decision")
    for choice in choices.values():
        if choice.evidence[0] and choice.word not in shown:
            raise ValueError("Moved spelling not present in the supplied paragraph")
    if not shown.intersection(item.known):
        for key in (
            "position",
            "mirror",
            "generic",
            "unsigned",
            "generic_unsigned",
            "generic_mirror",
            "free",
            "pooled",
            "one",
        ):
            if choices[key] != choices["presence"]:
                raise ValueError("Placement made with no available origin")
        return True
    return False


def check(study: str) -> None:
    """Recheck every applicable control, including matched versus ordinary requests."""
    split = data(study)
    subset = dict(ordered(WORK / f"{split}.paired.asks", WORK / f"{study}.paired.open"))
    for _ in ordered(
        WORK / f"{split}.paired.asks", WORK / f"{study}.paired.two", restricted=True
    ):
        pass
    if study != "reserve":
        for request, reply in ordered(WORK / f"{split}.asks", WORK / f"{study}.open"):
            expected = subset.pop(request, None)
            if expected is not None and expected != reply:
                raise ValueError(
                    "One request received different replies in different batches"
                )
        if subset:
            raise ValueError("An open contrast is missing from ordinary ordering")
    folder = OUT if study == "reserve" else DIRECTORY
    n = missing = 0
    for item in read(study, folder):
        n += 1
        missing += check_words(item)
    print(study, n, "spelling proposals", missing, "without any shared origin")
    for _ in ordered(folder / f"{study}.orders", folder / f"{study}.ordered"):
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=STUDIES)
    check(parser.parse_args().study)
