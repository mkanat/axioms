"""Score the blinded choices without adjudicating any disagreement."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import generation, number, panels, relation, votes
from ai.training.simple.reading.corpus import COHORTS
from ai.training.simple.reading.record import report, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.reading.number import Exchange
    from ai.training.simple.reading.packets import Judgment, Ratings
    from ai.training.simple.reading.votes import Panel

type Indicators = dict[str, bool]
type Scores = dict[str, Indicators]
type Reports = dict[str, str]


def yes(pair: Ratings | None, index: int, code: str) -> bool:
    """Require both readers to assign the indicated category."""
    return pair is not None and all(answer[index] == code for answer in pair)


def totals(fields: str, rows: list[Indicators]) -> Iterator[int]:
    """Count each indicator separately, without adding overlapping categories."""
    for field in fields.split():
        yield sum(row[field] for row in rows)


def paired(
    trials: list[Judgment], outcomes: list[Scores], a: str, b: str, field: str
) -> tuple[int, ...]:
    """Keep gains, losses, both ties and exact-display ties."""
    same = 0
    counts: Counter[tuple[bool, bool]] = Counter()
    for case, scores in zip(trials, outcomes, strict=True):
        x, y = scores[a][field], scores[b][field]
        counts[(x, y)] += 1
        shown = case.trial.alternatives
        if shown[a] is not None and shown[a] == shown[b]:
            if x != y:
                raise ValueError("Identical material ought to receive the same ratings")
            same += 1
    return (
        len(trials),
        counts[(True, False)],
        counts[(False, True)],
        counts[(True, True)],
        counts[(False, False)],
        same,
    )


CHANGES = "n first_only second_only both neither identical"


def writing_quality(flow: Ratings | None, source: Ratings | None) -> Indicators:
    """Separate natural wording, plausible sense and support from the given source."""
    if (source is None) != (flow is None):
        raise ValueError("Abstention differed across views")
    clean = source is not None and all(a[:3] == ("1", "0", "0") for a in source)
    fluent = yes(flow, 0, "2")
    sense = yes(flow, 1, "P")
    simpler = yes(source, 3, "E")
    return {
        "pass": source is None,
        "fluent": fluent,
        "plausible": sense,
        "implausible": yes(flow, 1, "X"),
        "flow_unknown": yes(flow, 1, "U"),
        "repair": yes(flow, 0, "0"),
        "supported": yes(source, 0, "1"),
        "unsupported": yes(source, 1, "1"),
        "conflict": yes(source, 2, "1"),
        "any_unsupported": source is not None and any(a[1] == "1" for a in source),
        "any_conflict": source is not None and any(a[2] == "1" for a in source),
        "clean": clean,
        "fluent_clean": fluent and clean,
        "all_three": fluent and clean and sense,
        "easier": simpler,
        "similar": yes(source, 3, "S"),
        "harder": yes(source, 3, "H"),
        "fluent_clean_easier": fluent and clean and simpler,
    }


QUALITY = (
    "pass fluent plausible implausible flow_unknown repair supported unsupported "
    "conflict any_unsupported any_conflict clean fluent_clean all_three "
    "easier similar harder fluent_clean_easier"
)
WRITING_FIELDS = (
    "clean",
    "fluent",
    "plausible",
    "fluent_clean",
    "all_three",
    "easier",
    "fluent_clean_easier",
    "unsupported",
    "conflict",
)


def written_sets(event: generation.Event, name: str) -> set[str]:
    """Count exact identity to each comparator and distinct departures separately."""
    reply = event.replies[name]
    labels = {"all"}
    if reply.stop == "pass":
        return labels
    matches = event.replies["author"] == reply
    copied = generation.contained(event.page.source, reply.text)
    labels.add("author" if matches else "different_author")
    labels.add("copied" if copied else "not_copied")
    if not matches and not copied and reply.text:
        labels.add("new")
    return labels


class Essay(NamedTuple):
    """Keep article, original text, two views and measured decisions together."""

    event: generation.Event
    flow: Judgment
    scores: Scores


def writing_scores(essays: list[Essay]) -> Iterator[Iterable[object]]:
    """Report denominators and deduplicated displays for every relevant subset."""
    for group in sorted({q.flow.trial.group for q in essays}):
        selected = [q for q in essays if q.flow.trial.group == group]
        for name in generation.LABELS:
            sets = [written_sets(q.event, name) for q in selected]
            for subset in sorted(set().union(*sets)):
                cases = [
                    q for q, bins in zip(selected, sets, strict=True) if subset in bins
                ]
                shown = {q.flow.trial.alternatives[name] for q in cases} - {None}
                quality = [q.scores[name] for q in cases]
                yield (
                    group,
                    subset,
                    name,
                    len(cases),
                    len(shown),
                    *totals(QUALITY, quality),
                )


def writing_changes(essays: list[Essay]) -> Iterator[Iterable[object]]:
    """Compare the paired writer to the other three methods and the author."""
    for group in sorted({q.flow.trial.group for q in essays}):
        selected = [q for q in essays if q.flow.trial.group == group]
        cases = [q.flow for q in selected]
        outcomes = [q.scores for q in selected]
        for name in generation.LABELS:
            if name == "paired":
                continue
            for field in WRITING_FIELDS:
                yield (
                    group,
                    "paired",
                    name,
                    field,
                    *paired(cases, outcomes, "paired", name, field),
                )


def writing(events: list[generation.Event], flow: Panel, source: Panel) -> Reports:
    """Join the two independent panels after enforcing identical article keys."""
    combined = []
    for event, a, b in zip(events, flow.judgments, source.judgments, strict=True):
        if a.trial != event.trial("flow") or b.trial != event.trial("grounding"):
            raise ValueError("Writing trial changed between views")
        quality = {
            name: writing_quality(a.by_method[name], b.by_method[name])
            for name in generation.LABELS
        }
        combined.append(Essay(event, a, quality))
    return {
        "writing": tsv(
            f"group subset writer n distinct_flow {QUALITY}", writing_scores(combined)
        ),
        "writing_changes": tsv(
            f"group first second measure {CHANGES}", writing_changes(combined)
        ),
    }


RELATION = "S D U K T N uncertain related"


def understanding(pair: Ratings | None) -> Indicators:
    """Separate evidence of identity from the shared kind and broad topic."""
    if pair is None:
        raise ValueError("Missing relationship reading")
    return {
        **{code: yes(pair, 0, code) for code in "SDU"},
        **{code: yes(pair, 1, code) for code in "KTN"},
        "uncertain": yes(pair, 1, "U"),
        "related": all(x[1] in {"K", "T"} for x in pair),
    }


def relation_groups(
    origins: list[relation.Pair],
) -> Iterator[tuple[str, str, list[int]]]:
    """Keep size-matched and order-matched choices apart from ordinary disagreements."""
    for cohort in COHORTS:
        groups: dict[str, list[int]] = {"all": []}
        for i, p in enumerate(origins):
            if p.who.cohort != cohort:
                continue
            groups["all"].append(i)
            if not p.tied:
                groups.setdefault("unique_votes", []).append(i)
            similar = p.overlap()
            if similar["hidden"].types == similar["bag"].types:
                groups.setdefault("equal_shared", []).append(i)
        for name, index in groups.items():
            if index:
                yield cohort, name, index


def geometry_table(
    chosen: list[relation.Pair], rates: list[Scores]
) -> Iterator[Iterable[object]]:
    """Cross preferred order with the article-level kind or identity difference."""
    for criterion in relation.Match._fields:
        for measure in ("K", "S"):
            counts: Counter[tuple[int, int]] = Counter()
            for query, row in zip(chosen, rates, strict=True):
                detail = query.overlap()
                x = getattr(detail["hidden"], criterion)
                y = getattr(detail["bag"], criterion)
                sign = (x > y) - (x < y)
                verdict = int(row["hidden"][measure]) - int(row["bag"][measure])
                counts[(sign, verdict)] += 1
            yield (
                criterion,
                measure,
                len(chosen),
                *(counts[(i, j)] for i in (1, 0, -1) for j in (1, 0, -1)),
            )


def subjects(queries: list[relation.Pair], views: list[Panel]) -> Reports:
    """Compare the two misses and the actual counterpart within both title cohorts."""
    rows = []
    changes = []
    geometry = []
    for view in views:
        if [q.trial(view.view) for q in queries] != [j.trial for j in view.judgments]:
            raise ValueError("Alignment trials changed")
        for cohort, subset, index in relation_groups(queries):
            label = (view.view, cohort, subset)
            trials = [view.judgments[i] for i in index]
            data = [
                {
                    method: understanding(t.by_method[method])
                    for method in relation.CANDIDATES
                }
                for t in trials
            ]
            for name in relation.CANDIDATES:
                values = [d[name] for d in data]
                rows.append((*label, name, len(values), *totals(RELATION, values)))
            for a, b in (("hidden", "bag"), ("pair", "hidden"), ("pair", "bag")):
                for category in ("K", "S", "D", "related"):
                    changes.append(
                        (*label, a, b, category, *paired(trials, data, a, b, category))
                    )
            geometry.extend(
                (*label, *line)
                for line in geometry_table([queries[i] for i in index], data)
            )
    header = "view title subset"
    return {
        "relation": tsv(f"{header} method n {RELATION}", rows),
        "relation_changes": tsv(f"{header} first second measure {CHANGES}", changes),
        "geometry": tsv(
            f"{header} criterion measure n hh ht hb th tt tb bh bt bb", geometry
        ),
    }


IDEAL = {
    "original_x": "S",
    "original_y": "C",
    "exchange_x": "C",
    "exchange_y": "S",
    "withhold_x": "U",
    "withhold_y": "U",
}
SWITCHES = (
    "original aligned_supports both_conflicts all_four missing_both all_six inverted"
)


def movement(q: Judgment) -> Indicators:
    """Require the corresponding two-reader verdict separately for all six controls."""
    if q.by_method.keys() != IDEAL.keys():
        raise ValueError("Missing intervention")
    correct = {m: yes(q.by_method[m], 0, code) for m, code in IDEAL.items()}
    support = correct["original_x"] and correct["exchange_y"]
    conflicts = correct["original_y"] and correct["exchange_x"]
    withheld = correct["withhold_x"] and correct["withhold_y"]
    return {
        "original": correct["original_x"],
        "aligned_supports": support,
        "both_conflicts": conflicts,
        "all_four": support and conflicts,
        "missing_both": withheld,
        "all_six": support and conflicts and withheld,
        "inverted": yes(q.by_method["original_y"], 0, "S")
        and yes(q.by_method["exchange_x"], 0, "S"),
    }


def number_sets(item: Exchange, judgment: Judgment) -> list[str]:
    """Print both the overall test and the condition on the original role."""
    early, small = number.cell(item)
    orientation = "earlier" if early else "later"
    relation_order = "smaller" if small else "larger"
    groups = [
        "all",
        item.strength,
        orientation,
        relation_order,
        orientation + "_" + relation_order,
    ]
    if movement(judgment)["original"]:
        groups.append("original_supported")
    return groups


def numbers(cases: list[Exchange], panel: Panel) -> Reports:
    """Keep each arm's conflict, uncertainty and disagreement in full."""
    subsets: dict[str, list[Judgment]] = {}
    for q, j in zip(cases, panel.judgments, strict=True):
        if q.trial() != j.trial:
            raise ValueError("Intervention panel changed")
        for name in number_sets(q, j):
            subsets.setdefault(name, []).append(j)
    all_options = []
    joint = []
    for label in sorted(subsets):
        trials = subsets[label]
        size = len(trials)
        joint.append((label, size, *totals(SWITCHES, [movement(x) for x in trials])))
        for key in IDEAL:
            counts = [sum(yes(x.by_method[key], 0, v) for x in trials) for v in "SCU"]
            all_options.append((label, key, size, *counts, size - sum(counts)))
    return {
        panel.view: tsv("group condition n S C U disagree", all_options),
        panel.view + "_changes": tsv(f"group n {SWITCHES}", joint),
    }


def process(part: str, task: str, *, verify: bool) -> None:
    """Reconstruct every sampled reading and audit the observed categorical votes."""
    if not panels.offered(part, task):
        print("Not required", task)
        return
    loaded = [
        votes.Panel.load(part, view, trials)
        for view, trials in panels.build(part, task).items()
    ]
    if task == "relation":
        tables = subjects(relation.sample(part), loaded)
    elif task == "writing":
        tables = writing(generation.sample(part), loaded[0], loaded[1])
    else:
        tables = numbers(panels.numbers(part, task), loaded[0])
    votes.publish(part, task, loaded, verify=verify)
    for name, text in tables.items():
        report(part, f"{name}.tsv", text, verify=verify)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("part", choices=("test", "reserve"))
    cli.add_argument("tasks", nargs="+", choices=tuple(panels.PANELS))
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    for study in args.tasks:
        process(args.part, study, verify=args.verify)
