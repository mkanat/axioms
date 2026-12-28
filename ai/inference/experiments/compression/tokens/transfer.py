"""Test whether certified token-table deletions preserve the LLM's own choices."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.analyze import (
    TRIPLES,
    possible,
    read,
)
from ai.inference.experiments.behavior.failed.judgments.ask import ask
from ai.inference.experiments.behavior.failed.judgments.words import WORDS, questions
from ai.inference.experiments.compression.tokens.reduce import (
    distances,
    mismatches,
    remove_columns,
)

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.judgments.analyze import Displays
    from ai.inference.experiments.behavior.failed.judgments.ask import Measurement
    from ai.inference.experiments.behavior.failed.judgments.words import Question
    from torch import Tensor

type Run = dict[Question, Measurement]

# A narrow proxy for quality. Only score comparisons with one in-group choice.
GROUP = {word: i // 3 for i, word in enumerate(WORDS)}


def _omit(table: Tensor, ids: list[int], output: Tensor) -> None:
    # The forward pass retains the expected width. Set exactly the removed
    # terms to zero, only for the selected token rows. Respect weight tying.
    print(f"Shared input and output table: {table.data_ptr() == output.data_ptr()}")
    before: list[list[float]] = table[ids].numpy().tolist()
    reduction = remove_columns(before)
    kept = set(reduction.kept)
    drop = [i for i in range(table.shape[1]) if i not in kept]
    table[(torch.tensor(ids)[:, None], drop)] = 0
    after: list[list[float]] = table[ids].numpy().tolist()
    changed = mismatches(len(ids), distances(before), distances(after))
    if changed:
        raise AssertionError("The running model lost geometric comparisons")
    print(f"Zeroed {len(drop)} columns at {len(ids)} rows, {changed} changed judgments")


def _category(q: Question) -> str | None:
    a, b, c = q
    candidates = [x for x in (b, c) if GROUP[x] == GROUP[a]]
    return candidates[0] if len(candidates) == 1 else None


def displays(run: Run) -> Displays:
    """Regroup scores for both presentations under the same question."""
    return {
        (a, b, c): (run[(a, b, c)].choice, run[(a, c, b)].choice)
        for triple in TRIPLES
        for a, b, c in questions(*triple)
    }


def forced(before: Displays, after: Displays) -> Counter[str]:
    """Withhold A, keeping only unchanged stable premises from B and C."""
    result: Counter[str] = Counter()
    for triple in TRIPLES:
        group = questions(*triple)
        stable = {
            q[0]: x
            for q in group
            for x, y in [before[q]]
            if x != "abstain" and x == y and (x, y) == after[q]
        }
        for q in group:
            _, b, c = q
            if b not in stable or c not in stable:
                continue
            allowed = possible(q, stable[b], stable[c])
            if len(allowed) != 1:
                continue
            expected = allowed * 2
            result["forced"] += 1
            result["agreed_before"] += before[q] == expected
            result["agreed_after"] += after[q] == expected
            result["lost"] += before[q] == expected and after[q] != expected
            result["gained"] += before[q] != expected and after[q] == expected
    return result


def compare(before: Run, after: Run) -> Counter[str]:
    """Separate strict changes from abstentions and unrestricted outputs."""
    if before.keys() != after.keys():
        raise ValueError("Question sets must match")
    result: Counter[str] = Counter()
    for q, old in before.items():
        new = after[q]
        result["presentations"] += 1
        result["changed_scores"] += old.digest != new.digest
        if old.choice != new.choice:
            gap = min(old.margin, new.margin)
            result["strict" if gap > 0 else "abstention"] += 1
            result["over_0.01"] += gap > 0.01
        if old.winner != new.winner:
            strict = min(old.full_margin, new.full_margin) > 0
            result["full_strict" if strict else "full_abstention"] += 1
        target = _category(q)
        if target is not None:
            result["scorable"] += 1
            result["original_correct"] += old.choice == target
            result["edited_correct"] += new.choice == target
            result["improved"] += old.choice != target and new.choice == target
            result["worsened"] += old.choice == target and new.choice != target
    return result


def record(
    path: Path,
    mode: str,
    *,
    seed: int = 0,
    dtype: torch.dtype = torch.float32,
) -> Run:
    """Recreate the model on every pass and score each ordered prompt separately."""
    torch.manual_seed(seed)  # pyrefly: ignore[partially-unknown-type]
    run: Run = {}
    for (a, b, c), x, y in ask(
        path,
        edit=None if mode == "original" else _omit,
        input_only=mode == "input only",
        dtype=dtype,
    ):
        run[(a, b, c)], run[(a, c, b)] = x, y
    return run


def controls(path: Path, before: Run, after: Run) -> None:
    """Repeat unchanged and edited models under another seed and in binary64."""
    for mode, run in [("original", before), ("native", after)]:
        repeated = record(path, mode, seed=1)
        if repeated != run:
            raise AssertionError(f"Non-identical repeat for {mode}")
        print(mode, "identical logits on", len(run), "presentations")
    a, b = (
        record(path, "original", dtype=torch.float64),
        record(path, "native", dtype=torch.float64),
    )
    changed = [
        q
        for q in before
        if before[q].choice != after[q].choice
        and min(before[q].margin, after[q].margin) > 0
    ]
    confirmed = sum(
        (before[q].choice, after[q].choice) == (a[q].choice, b[q].choice)
        for q in changed
    )
    print("FP64", dict(compare(a, b)))
    print(confirmed, "of", len(changed), "FP32 strict switches identical in FP64")
    if changed:
        q = max(changed, key=lambda q: min(before[q].margin, after[q].margin))
        print("Largest minimum margin", q, before[q].scores, after[q].scores)


def main() -> None:
    """Check the original prompts, then repeat them with the columns omitted."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    original = read(
        Path(__file__).parents[2] / "behavior" / "failed" / "judgments" / "answers.csv"
    )
    for path in args.directories:
        baseline = record(path, "original")
        if displays(baseline) != original[path.name]:
            raise ValueError(f"Could not reproduce the saved answers for {path}")
        modes = ["native"] if path.name == "pythia" else ["native", "input only"]
        for mode in modes:
            edited = record(path, mode)
            print(path.name, mode, dict(compare(baseline, edited)), flush=True)
            print(
                "Preserved premises",
                dict(forced(displays(baseline), displays(edited))),
                flush=True,
            )
            if args.controls and mode == "native":
                controls(path, baseline, edited)


if __name__ == "__main__":
    main()
