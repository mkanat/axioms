"""Check repeated article material and complete continuations after all decisions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import (
    carry,
    generation,
    judgments,
    panels,
    relation,
    votes,
)
from ai.training.simple.reading.corpus import COHORTS, fold, path, words
from ai.training.simple.reading.record import report, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.reading.corpus import Key, Words
    from ai.training.simple.reading.generation import Event
    from ai.training.simple.reading.packets import Trial


class Label(NamedTuple):
    """Describe the opening screen without releasing any article-level metadata."""

    clean: bool
    same_words: bool
    prior: bool
    disambiguation: bool


def labels(part: str, cohort: str) -> list[Label]:
    """Check the exact-repeat and later flags supplied by the corpus builder."""
    with (
        path(part, cohort, "overlap").open(encoding="utf-8") as overlap,
        path(part, cohort, "legacy").open(encoding="ascii") as legacy,
        path(part, cohort, "marks").open(encoding="ascii") as marks,
    ):
        result = []
        for record, matched, flag in zip(overlap, legacy, marks, strict=True):
            cells = record.strip().split("\t")
            if len(cells) != 9:
                raise ValueError("Unexpected repetition ledger")
            result.append(
                Label(
                    clean=cells[8] == "1",
                    same_words=cells[6] == "1",
                    prior=int(matched) > 0,
                    disambiguation=bool(int(flag)),
                )
            )
    return result


def introductions(
    part: str,
    trials: list[Trial],
    early: dict[Key, bool],
) -> str:
    """Keep the original strata even when few pages share their entire wording."""
    meta = {cohort: labels(part, cohort) for cohort in {q.who.cohort for q in trials}}
    result = []
    for group in sorted({q.group for q in trials}):
        ids = [q.who for q in trials if q.group == group]
        eligible = [meta[key.cohort][key.row] for key in ids]
        if not all(row.clean for row in eligible):
            raise ValueError("Question failed the complete introduction screen")
        possible = [early[key] for key in ids if key in early]
        result.append(
            (
                group,
                len(ids),
                *(sum(col) for col in zip(*eligible, strict=True)),
                len(possible),
                sum(possible),
            )
        )
    return tsv(
        "group n clean same_pair prior_ordinary disambiguation early new_four", result
    )


def candidates(queries: list[relation.Pair]) -> str:
    """Check the source of each alternative and whether it repeats the query."""
    rows = []
    for cohort in COHORTS:
        selected = [q for q in queries if q.who.cohort == cohort]
        for name in relation.CANDIDATES:
            matched = Counter[str]()
            for q in selected:
                for view in ("visible", "hidden"):
                    shown = q.trial(view).alternatives[name]
                    if shown is None:
                        raise ValueError("Missing answer")
                    matched[view] += shown[0] == shown[1]
                matched["train"] += q.proposals[name].part == "train"
                matched["tied"] += q.tied
                matched["different"] += q.proposals[name].cohort == "different"
            rows.append(
                (
                    cohort,
                    name,
                    len(selected),
                    *(
                        matched[k]
                        for k in ("train", "different", "tied", "visible", "hidden")
                    ),
                )
            )
    return tsv(
        "title method n training different_title_candidate either_tied identical_visible identical_hidden",
        rows,
    )


def occurrences(lines: Iterable[str], targets: set[Words]) -> set[Words]:
    """Look for whole runs in individual introductions, never across their boundary."""
    kind: set[str] = set()
    pairs: dict[Words, list[Words]] = {}
    hits: set[Words] = set()
    for text in targets:
        if len(text) == 1:
            kind.add(text[0])
        elif text:
            pairs.setdefault(text[:2], []).append(text)
    for line in lines:
        row = fold(words(line))
        if kind:
            hits.update((w,) for w in kind.intersection(row))
        for i in range(len(row) - 1):
            for text in pairs.get(row[i : i + 2], ()):
                if text not in hits and row[i : i + len(text)] == text:
                    hits.add(text)
    return hits


def training(material: set[Words], edition: str) -> set[Words]:
    """Count the whole equal-title paired training set including duplicate openings."""
    with path("train", "same", f"{edition}.txt").open(encoding="utf-8") as f:
        return occurrences(f, material)


RUNS = (
    "nonempty short author source training_en training_simple source_or_train "
    "new_run different_author_new_run clean_new_different fluent_clean_new_different"
)


def flag(
    event: Event,
    name: str,
    quality: judgments.Indicators,
    en: set[Words],
    simple: set[Words],
) -> tuple[bool, ...]:
    """Separate an exact copy of a known passage from exact author agreement."""
    reply = event.replies[name]
    text = reply.text
    hit_source = generation.contained(event.page.source, text)
    author = reply == event.replies["author"]
    known = hit_source or text in en or text in simple
    new = bool(text) and not known
    return (
        bool(text),
        0 < len(text) <= 3,
        author,
        hit_source,
        text in en,
        text in simple,
        known,
        new,
        new and not author,
        new and not author and quality["clean"],
        new and not author and quality["fluent_clean"],
    )


def outcomes(
    items: list[Event],
    flow: votes.Panel,
    source: votes.Panel,
    en: set[Words],
    simple: set[Words],
) -> Iterator[Iterable[object]]:
    """Use one vote per article and expose the number of distinct nonempty runs."""
    for group in sorted({row.trial.group for row in flow.judgments}):
        for name in generation.LABELS:
            flags = []
            seen = set()
            for event, a, b in zip(
                items, flow.judgments, source.judgments, strict=True
            ):
                if a.trial.group != group:
                    continue
                if (
                    event.trial("flow") != a.trial
                    or event.trial("grounding") != b.trial
                ):
                    raise ValueError("Different reading selection")
                quality = judgments.writing_quality(
                    a.by_method[name], b.by_method[name]
                )
                text = event.replies[name].text
                if text:
                    seen.add(text)
                flags.append(flag(event, name, quality, en, simple))
            yield (
                group,
                name,
                len(flags),
                len(seen),
                *(sum(x) for x in zip(*flags, strict=True)),
            )


def writing(items: list[Event], part: str) -> str:
    """Read the assessed material before inspecting training text for overlaps."""
    flow = votes.Panel.load(part, "flow", [q.trial("flow") for q in items])
    source = votes.Panel.load(part, "grounding", [q.trial("grounding") for q in items])
    runs = {v.text for item in items for v in item.replies.values() if v.text}
    rows = outcomes(items, flow, source, training(runs, "en"), training(runs, "simple"))
    return tsv(f"group method n distinct_replies {RUNS}", rows)


def publish(part: str, study: str, *, verify: bool) -> None:
    """Publish diagnostics for each panel used in this partition."""
    if not panels.offered(part, study):
        return
    early: dict[Key, bool] = {}
    if study == "relation":
        proposals = relation.sample(part)
        trials = [q.trial("visible") for q in proposals]
        report(part, "relation_candidates.tsv", candidates(proposals), verify=verify)
    elif study == "writing":
        stories = generation.sample(part)
        trials = [q.trial("flow") for q in stories]
        report(part, "writing_exposure.tsv", writing(stories, part), verify=verify)
    else:
        cases = panels.numbers(part, study)
        trials = [q.trial() for q in cases]
        early = {q.who: carry.unseen_run(q, 3) for q in cases if q.site.pivot >= 3}
    report(
        part,
        f"{study}_introductions.tsv",
        introductions(part, trials, early),
        verify=verify,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("test", "reserve"))
    parser.add_argument("studies", nargs="+", choices=tuple(panels.PANELS))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for task in args.studies:
        publish(args.part, task, verify=args.verify)
