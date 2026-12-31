"""Check the sampled decisions against their original ledgers, then score both counts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.completion.run import LIMIT
from ai.training.long_origins.audit import records
from ai.training.long_origins.exhaustive.measure import CORPORA, RULES, WORK, read
from ai.training.long_origins.passages import groups as passage_groups
from ai.training.long_origins.study import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.long_origins.exhaustive.measure import Choices, Comparison

HERE = Path(__file__).parent
FIELDS = (
    "cases",
    "answered",
    "alpha",
    "capped",
    *RULES,
    "switches",
    "wins",
    "losses",
    "alpha_wins",
    "alpha_losses",
    "local_alpha",
    "run_alpha",
    "veto_alpha",
    "reverse_alpha",
    "rotate_alpha",
    "veto_vs_run",
    "retain_wins",
    "retain_losses",
    "better",
    "tied",
    "worse",
    "omit_min",
    "omit_max",
    "local_changes",
    "run_changes",
    "veto_changes",
    "deeper",
)
type Row = dict[str, str]


def guesses(words: list[str], result: Choices) -> tuple[str | None, ...]:
    """Read -1 as abstention, leaving 0 as a literal End."""
    return tuple(words[v] if v >= 0 else None for v in result[:-1])


def verify(words: list[str], source: Row, ordinary: Comparison) -> None:
    """Require all predictions made with the 1,024 cap to match the original study."""
    old = tuple(
        source[k].rsplit("|", 2)[0] if source[k] != "-" else None for k in RULES
    )
    if guesses(words, ordinary.capped) != old:
        raise ValueError(f"Original predictions differ on {source['prompt']!r}")


@dataclass
class Counts:
    """Document and prompt counts with a common denominator for all five methods."""

    values: Counter[str] = field(default_factory=Counter)
    books: Counter[str] = field(default_factory=Counter)

    def record(
        self, words: list[str], row: Row, results: Comparison, result: Choices
    ) -> None:
        """Count a hit only for the exact withheld spelling or End."""
        total = self.values
        target = row["target"]
        alpha = target.isalpha()
        answers = guesses(words, result)
        local, run, veto, reverse, rotate = answers
        if veto not in {local, run}:
            raise ValueError(
                "Selective retention must return a local or extended choice"
            )
        if any((answer is None) != (local is None) for answer in answers):
            raise ValueError("Rules differ in coverage")
        win = veto == target != local
        loss = local == target != veto
        total["cases"] += 1
        total["answered"] += local is not None
        total["alpha"] += alpha
        total["capped"] += results.size > LIMIT
        for rule, answer in zip(RULES, answers, strict=True):
            total[rule] += answer == target
        total["switches"] += local != veto
        total["wins"] += win
        total["losses"] += loss
        total["alpha_wins"] += win and alpha
        total["alpha_losses"] += loss and alpha
        total["local_alpha"] += local == target and alpha
        total["run_alpha"] += run == target and alpha
        total["veto_alpha"] += veto == target and alpha
        total["reverse_alpha"] += reverse == target and alpha
        total["rotate_alpha"] += rotate == target and alpha
        total["veto_vs_run"] += veto != run
        total["retain_wins"] += veto == target != run
        total["retain_losses"] += run == target != veto
        self.books[row["doc"]] += int(win) - int(loss)
        total["local_changes"] += results.capped.nearest != result.nearest
        total["run_changes"] += results.capped.run != result.run
        total["veto_changes"] += results.capped.veto != result.veto
        total["deeper"] += result.extra > results.capped.extra

    def summary(self) -> Counter[str]:
        """Give each document a direction and check the effect of omitting any one."""
        totals = self.values.copy()
        diffs = self.books.values()
        totals["better"] = sum(x > 0 for x in diffs)
        totals["tied"] = sum(x == 0 for x in diffs)
        totals["worse"] = sum(x < 0 for x in diffs)
        totals["omit_min"] = sum(diffs) - max(diffs)
        totals["omit_max"] = sum(diffs) - min(diffs)
        return totals


def check_totals(totals: Counter[str], reference: Row) -> None:
    """Check the screen and withdrawal calculations, including wins and losses."""
    for k in FIELDS:
        field_name = "local" if k == "nearest" else k
        if field_name in reference and totals[k] != int(reference[field_name]):
            raise ValueError(
                f"Incorrect {k} for {reference['sample']} {reference['group']}"
            )


def transition(comparison: Comparison) -> str:
    """Separate a missing witness at fixed width from choosing a different width."""
    old, new = comparison.capped, comparison.full
    if old.nearest != new.nearest:
        return "new_local"
    if old.extra != new.extra:
        return "longer"
    if old.veto == new.veto:
        return "same"
    if old.veto == old.nearest:
        raise ValueError("More observations removed an existing witness at fixed width")
    return "restored" if new.veto == new.nearest else "new_alternative"


def groups(
    screen: Row, ordinary: Comparison, withdrawn: Comparison
) -> Iterator[tuple[str, Comparison]]:
    """Keep every prompt, then report diagnostic subsets."""
    yield (
        "triple_only",
        (ordinary if ordinary.width == 3 else ordinary._replace(full=ordinary.capped)),
    )
    yield f"width{ordinary.width}" if ordinary.size else "unknown", ordinary
    yield transition(ordinary), ordinary
    for group in passage_groups(screen):
        yield group, ordinary
        if group in {"match8", "clear8"}:
            yield "withdrawn_" + group, withdrawn
    yield "withdrawn", withdrawn


def table(corpus: str) -> Iterator[str]:
    """Join predictions to the withheld words only after both runs are complete."""
    folder = WORK / corpus
    words = (ROOT / corpus / "index" / "words").read_text(encoding="utf-8").splitlines()
    reference = {
        (r["sample"], r["group"]): r for r in records(HERE.parent / "passages.tsv")
    }
    retained = read(folder / "ordinary")
    removed = read(folder / "withdrawn")
    for sample in CORPORA[corpus]:
        totals: dict[tuple[str, str], Counts] = defaultdict(Counts)
        trials = records(OUT / f"{sample}.txt")
        masks = records(OUT / f"{sample}.overlap")
        for row, mask in zip(trials, masks, strict=True):
            if row["doc"] != mask["doc"] or row["prompt"] != mask["prompt"]:
                raise ValueError("Different prompts in overlap check")
            ordinary, withdrawn = next(retained), next(removed)
            verify(words, row, ordinary)
            if ordinary[:2] != withdrawn[:2]:
                raise ValueError("Withdrawal changed the available positions")
            for group, comparison in groups(mask, ordinary, withdrawn):
                if comparison.full.extra < comparison.capped.extra:
                    raise ValueError("More witnesses lost an attested extension")
                for limit, result in (
                    ("1024", comparison.capped),
                    ("all", comparison.full),
                ):
                    totals[(group, limit)].record(words, row, comparison, result)
        for (group, limit), data in sorted(totals.items()):
            counts = data.summary()
            if limit == "1024" and (sample, group) in reference:
                check_totals(counts, reference[(sample, group)])
            yield "\t".join([sample, group, limit, *(str(counts[k]) for k in FIELDS)])
    if next(retained, None) or next(removed, None):
        raise ValueError("More outputs than original prompts")


def report(*, save: bool) -> None:
    """Reconstruct or verify the table for all three prompt sets."""
    rows: list[str] = ["\t".join(("sample", "group", "limit", *FIELDS))]
    for corpus in CORPORA:
        rows.extend(table(corpus))
    text = "\n".join(rows) + "\n"
    path = HERE / "results.tsv"
    if save:
        path.write_text(text, encoding="utf-8")
    elif path.read_text(encoding="utf-8") != text:
        raise ValueError("Result table differs")
    print(text, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    report(save=parser.parse_args().save)
