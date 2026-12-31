"""Check how repeated sentence frames affect the matched construction results."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.construction.pairs.blind import direct
from ai.training.construction.pairs.score import LENGTH, read_results

if TYPE_CHECKING:
    from ai.training.construction.pairs.score import Result


def frame(request: str, text: str) -> str:
    """Replace the adjacent requested words with one blank, retaining the mark."""
    words = text[:-1].split()
    left, right = sorted(words.index(w) for w in request.split())
    if right != left + 1:
        raise ValueError(f"Separated pair in {text}")
    return " ".join((*words[:left], "[ ]", *words[right + 1 :])) + text[-1]


def compare(
    rule: dict[str, Result], control: dict[str, Result], clear: set[str]
) -> set[str]:
    """Report paired exclusions and return requests with no reused frame."""
    if rule.keys() != control.keys() or not clear <= rule.keys():
        raise ValueError("Mismatched requests")
    uses: dict[str, set[str]] = defaultdict(set)
    successes: Counter[str] = Counter()
    for q, answer in rule.items():
        chosen = frame(q, answer.text)
        uses[chosen].add(q)
        uses[frame(q, control[q].text)].add(q)
        if answer.coherent and answer.relation:
            successes[chosen] += 1

    def report(keep: set[str], label: str) -> None:
        for criterion, subset in (("coherent", keep), ("both", keep & clear)):
            chosen, matched = (
                {
                    q
                    for q in subset
                    if outputs[q].coherent
                    and (criterion == "coherent" or outputs[q].relation)
                }
                for outputs in (rule, control)
            )
            print(
                label,
                criterion,
                len(subset),
                len(chosen),
                len(matched),
                len(chosen - matched),
                len(matched - chosen),
                sep="\t",
            )

    keep = set(rule)
    report(keep, "All")
    for pattern, n in successes.most_common():
        if n > 1:
            keep.difference_update(uses[pattern])
            report(keep, f"Also exclude {pattern} ({n} joint successes)")

    # This separate filter depends only on the two outputs for each request.
    unique = set(rule)
    for requests in uses.values():
        if len(requests) > 1:
            unique.difference_update(requests)
    report(unique, "Neither frame used on another request")
    return unique


def main() -> None:
    """Recount the existing judgments against the position-matched controls."""
    *_, results = read_results("length_", LENGTH)
    clear = set(direct("length_"))
    shared = set(results["columns"])
    for name in ("columns", "runs"):
        print(name)
        print("Selection\tCriterion\tRequests\tRule\tControl\tGains\tLosses")
        shared &= compare(results[name], results[f"place_{name}"], clear)
    print("Retained by both frame filters", len(shared), "clear", len(shared & clear))


if __name__ == "__main__":
    main()
