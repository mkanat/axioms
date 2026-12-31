"""Compare frozen rewrites with held-out utterances, keeping strata separate."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.allpairs.construction.panel import DEST, targets
from ai.training.allpairs.construction.search import Search, differences
from ai.training.allpairs.construction.triples import decisions
from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.observe import DATA

if TYPE_CHECKING:
    from ai.training.utterances.observe import Words


INDICATORS = (
    "gain_vs_direct",
    "paired_gain",
    "won_paired_direct",
    "lost_paired_direct",
    "won_paired_pooled",
    "lost_paired_pooled",
)


def depth(writer: Search, source: Words, answer: Words) -> int:
    """Given a reachable row, find the minimum dependency depth to derive it."""
    levels = {0: 0}
    for i in differences(source, answer):
        levels[i] = 1 + min(
            level
            for j, level in levels.items()
            if writer.rules.get((source[j], answer[j], source[i])) == answer[i]
        )
    return max(levels.values())


def intervene(
    writer: Search, source: Words, goal: Words, answer: Words
) -> Counter[str]:
    """For scoring only, correct the first mistake and compare all later choices."""
    wrong = differences(goal, answer)
    if not wrong or wrong[0] == len(goal) - 1:
        return Counter()
    i = wrong[0]
    revised = writer.choose(source, goal[0], "recursive", forced=goal[1 : i + 1])
    old = set(wrong[1:])
    new = set(differences(goal, revised))
    return Counter(
        early=1,
        early_wrong_change=int(source[i] != answer[i]),
        later_positions=len(goal) - 1 - i,
        later_wrong=len(old),
        later_changed=int(revised[i + 1 :] != answer[i + 1 :]),
        later_fixed=len(old - new),
        later_spoiled=len(new - old),
        later_won=int(bool(old) and not new),
        later_lost=int(not old and bool(new)),
    )


def trial(writer: Search, source: Words, goal: Words) -> Counter[str]:
    """Score generated sets and their independent choices."""
    pools, picks = writer.write(source, goal[0])
    result: Counter[str] = Counter(n=1)
    for mode, pool in pools.items():
        result[f"pool_{mode}"] = len(pool)
        result[f"hit_{mode}"] = int(goal in pool)
    for mode, answer in picks.items():
        result[f"pick_{mode}"] = int(answer == goal)
        result[f"edits_{mode}"] = len(differences(source, answer))
    for mode in ("direct", "matched", "veto"):
        result[f"added_vs_{mode}"] = len(pools["recursive"] - pools[mode])
        result[f"gain_vs_{mode}"] = int(goal in pools["recursive"] - pools[mode])
        result[f"loss_vs_{mode}"] = int(goal in pools[mode] - pools["recursive"])
    result["paired_added"] = len(pools["paired"] - pools["recursive"])
    result["paired_gain"] = int(goal in pools["paired"] - pools["recursive"])
    result["paired_over_pooled"] = int(goal in pools["paired"] - pools["pooled"])
    result["pooled_over_paired"] = int(goal in pools["pooled"] - pools["paired"])
    result["depth_three"] = int(
        goal in pools["recursive"] and depth(writer, source, goal) == 3
    )
    for a, b in (
        ("recursive", "direct"),
        ("recursive", "veto"),
        ("priority", "direct"),
        ("paired", "priority"),
        ("paired", "direct"),
        ("recursive", "matched"),
        ("paired", "pooled"),
        ("paired", "flattened"),
    ):
        result[f"changed_{a}_{b}"] = int(picks[a] != picks[b])
        result[f"won_{a}_{b}"] = int(picks[a] == goal != picks[b])
        result[f"lost_{a}_{b}"] = int(picks[a] != goal == picks[b])
    result.update(intervene(writer, source, goal, picks["recursive"]))
    return result


def score(split: str) -> None:
    """Assess only after the writers have made their choices."""
    index = Index(DATA / "index")
    writer = Search(load("after"), *decisions())
    refs = {
        t.number: t.words for batch in targets(index, split).values() for t in batch
    }
    owners = (DATA / f"{split}.owners").read_text(encoding="utf-8").splitlines()
    owners_by_event: dict[str, Counter[str]] = {k: Counter() for k in INDICATORS}
    exchanges: dict[str, Counter[tuple[int, int]]] = {k: Counter() for k in INDICATORS}
    prompts: Counter[tuple[int, int]] = Counter()
    totals: dict[str, Counter[str]] = {
        f"{label}{n}": Counter() for label in ("all", "new") for n in range(4)
    }
    with (DEST / f"{split}.tsv").open(encoding="utf-8") as rows:
        for line in rows:
            target, donor, edits = map(int, line.split())
            source = tuple(
                index.text[index.starts[donor] : index.starts[donor + 1] - 2]
            )
            goal = refs[target][:-1]
            if len(differences(source, goal)) != edits:
                raise ValueError("Wrong stratum")
            result = trial(writer, source, goal)
            prompts[(donor, goal[0])] += 1
            for event in INDICATORS:
                if edits >= 2 and result[event]:
                    owners_by_event[event][owners[target]] += 1
                    exchanges[event][(source[0], goal[0])] += 1
            totals[f"all{edits}"].update(result)
            if not index.contains(goal[1:]):
                totals[f"new{edits}"].update(result)
    print("measure", *totals, sep="\t")
    for key in sorted(set().union(*totals.values())):
        print(key, *(total[key] for total in totals.values()), sep="\t")
    print(
        f"# {len(writer.paired)} joint, {len(writer.pooled)} pooled, {len(prompts)} distinct prompts"
    )
    for label, events in (("owner", owners_by_event), ("exchange", exchanges)):
        for name in INDICATORS:
            counts = events[name]
            print(
                f"# multi {label} {name} groups {len(counts)} top {sorted(counts.values(), reverse=True)[:5]}"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
