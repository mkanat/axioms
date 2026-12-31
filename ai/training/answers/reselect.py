"""Disable or reverse the signed changes before searching for an answer position."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.answers.carry import orders, parts, training
from ai.training.answers.dialogue import TEXTS, writer
from ai.training.answers.dialogue_report import agreement, tally
from ai.training.answers.discover import OUT, fold
from ai.training.answers.displays import collect, divide, prepare, unique
from ai.training.answers.readings import Exchange
from ai.training.answers.study import HERE

if TYPE_CHECKING:
    from ai.training.answers.carry import Changes, Writer
    from ai.training.answers.discover import Words
    from ai.training.answers.displays import Allocation
    from ai.training.answers.readings import Panel

RESULTS = OUT / "reselect.json"
FOLDER = OUT / "reselect"
SCORES = HERE / "reselect_scores.tsv"
METHODS = ("original", "absent", "reverse")
type Replies = dict[str, dict[str, str]]


def revise(w: Writer, questions: list[Words], changes: Changes) -> None:
    """Rebuild all orders and support counts without modifying the corpora."""
    source = w.evidence
    source.changes = changes
    source.rows.clear()
    source.support.clear()
    eligible = {edge for q in questions for edge, _ in parts(q)}
    for i, item in enumerate(training("both")):
        q, a = fold(item.question[:-1]), fold(item.answer)
        for loc, order in orders(q, a, i, changes):
            if loc in eligible:
                source.rows[loc].append(order)
                source.support[(loc, order.left, order.right)].add(order.old)


def save() -> None:
    """Repeat selection for every distinct question, including prior abstentions."""
    observed = {
        c.record["question"]: c.record["choices"].get("trusted", "")
        for text in TEXTS
        for c in unique(text)
    }
    prompts = {q: tuple(q.split()[:-1]) for q in observed}
    w = writer("both", prompts.values())
    old = w.evidence.changes
    reverse = {(-d, x): y for (d, x), y in old.items()}
    results: Replies = {}
    empty: Changes = {}
    for method, changes in zip(METHODS, (old, empty, reverse), strict=True):
        revise(w, list(prompts.values()), changes)
        proposal = {
            q: " ".join(p.source().answer)
            if (p := w.select(tokens).get("trusted"))
            else ""
            for q, tokens in prompts.items()
        }
        if method == "original" and proposal != observed:
            raise ValueError("Reconstructed selection differs from first run")
        results[method] = proposal
        print(
            method,
            "distinct",
            len(proposal),
            "transferred",
            sum(map(bool, proposal.values())),
            flush=True,
        )
    OUT.mkdir(exist_ok=True, parents=True)
    RESULTS.write_text(json.dumps(results, sort_keys=True) + "\n", encoding="utf-8")


def choices(text: str, results: Replies) -> Panel:
    """Read every changed decision with and without the common reply fallback."""
    items = unique(text)
    changed: Panel = {}
    for item in items:
        q = item.record["question"]
        common = item.record["choices"]["common"]
        selected = {m: r[q] for m, r in results.items()}
        if len(set(selected.values())) < 2:
            continue
        options = {m: Exchange(q, a, "") for m, a in selected.items() if a}
        options.update(
            {m + "_back": Exchange(q, a or common, "") for m, a in selected.items()}
        )
        options["recorded"] = Exchange(q, item.recorded, "")
        options["common"] = Exchange(q, common, "")
        changed[q] = options
    print(
        text,
        len(items),
        "changed",
        len(changed),
        {
            m: sum(bool(results[m][x.record["question"]]) for x in items)
            for m in METHODS
        },
    )
    return changed


def allocate(panels: dict[str, Panel]) -> Allocation:
    """Keep both corpora together for display deduplication."""
    pool: dict[str, set[Exchange]] = defaultdict(set)
    for panel in panels.values():
        for q, g in panel.items():
            pool[q].update(g.values())
    return divide(pool, 6)


def main() -> None:
    """Score only changed decisions. All other paired outcomes cancel exactly."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["run", "prepare", "collect", "report"])
    step = parser.parse_args().step
    if step == "run":
        save()
        return
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    panels = {text: choices(text, results) for text in TEXTS}
    sheets = allocate(panels)
    if step == "prepare":
        prepare(sheets, FOLDER)
    elif step == "collect":
        collect(sheets, FOLDER, SCORES)
    else:
        scores = agreement(SCORES, sheets)
        for text, items in panels.items():
            tally(text + " strict", items, (*METHODS, "common", "recorded"), scores)
            tally(
                text + " fallback", items, tuple(m + "_back" for m in METHODS), scores
            )


if __name__ == "__main__":
    main()
