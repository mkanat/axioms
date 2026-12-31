"""Recompute the enrolled pages and the single-word variations from raw ledgers."""

from __future__ import annotations

from collections import defaultdict
from contextlib import ExitStack
from hashlib import sha256
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from pathlib import Path

WRITERS = {
    "shared": "write",
    "donor": "write",
    "repeated": "write",
    "selected": "write",
    "selected_raw": "write",
    "meaning": "meaning",
    "meaning_raw": "meaning",
}
STRATA = (
    ("ordinary", 320),
    ("changes", 192),
    ("novel", 128),
    ("meaning", 96),
    ("missing", 80),
)
EXPOSURE = (
    "ordinal\tcut\ttrain_description\tinside_description\tprose\tlocal\t"
    "truth_train_description\ttruth_inside_description\ttruth_prose\ttruth_local"
)
type Outputs = dict[str, tuple[str, str]]


class Source(NamedTuple):
    """One row from the aligned split tables. Store original case only in the prompt."""

    page: int
    qid: str
    prompt: str
    reference: str
    outputs: Outputs
    missing: bool
    novel: bool


class Case(NamedTuple):
    """Retain the origin of a changed control and all answer states, even when blank."""

    source: Source
    cohort: str
    answers: Outputs
    swap: int


type Sample = dict[int, Case]


def require(condition: object, context: str) -> None:
    """Stop at a discrepancy without echoing source text."""
    if not condition:
        raise ValueError(context)


def digest(*values: str | int) -> str:
    """Compute the order key in one concatenation."""
    names = "\0".join(map(str, values))
    return sha256(f"article description readings, 2026\n{names}\0".encode()).hexdigest()


def _writer_rows(i: int, methods: list[str]) -> Outputs:
    context = f"Bad input row {i}"
    outputs = {}
    for role, line in zip(WRITERS, methods, strict=True):
        key, cut, state, value = line.split("\t")
        require(
            (key, cut) == (str(i), "0") and state in {"pass", "end", "limit"}, context
        )
        require(state != "pass" or value == "", context)
        require(" ".join(value.split()) == value, context)
        outputs[role] = state, value.casefold()
    return outputs


def _novel(
    i: int, counts: str, prompt: str, label: str, output: tuple[str, str]
) -> bool:
    context = f"Bad exposure row {i}"
    state, proposal = output
    fields = tuple(map(int, counts.split("\t")))
    require(len(fields) == 10 and fields[:2] == (i, 0) and min(fields) >= 0, context)
    for offset, answer in ((2, proposal), (6, label.casefold())):
        exact, inside, _, visible = fields[offset : offset + 4]
        found = bool(answer) and f" {answer} " in f" {prompt.casefold()} "
        require((not exact or inside > 0) and found == visible, context)
    return state == "end" and " " in proposal and sum(fields[2:6]) == 0


def selected_novel(base: Path, split: str, sample: Sample) -> set[int]:
    """Inspect selected exposure only at ordinary ordinals after enrollment."""
    path = base / "checks" / f"{split}.selected.exposure.tsv"
    novel: set[int] = set()
    with path.open(encoding="utf-8") as stream:
        require(next(stream, "") == EXPOSURE + "\n", "Wrong selected exposure columns")
        cursor = 0
        for i in sorted(i for i, case in sample.items() if case.cohort == "ordinary"):
            counts = next(islice(stream, i - cursor, None), "")
            require(counts, f"Missing selected exposure row {i}")
            cursor = i + 1
            row = sample[i].source
            if _novel(
                i, counts, row.prompt, row.reference, sample[i].answers["selected"]
            ):
                novel.add(i)
    return novel


def _decode(i: int, row: tuple[str, ...]) -> Source:
    meta, prompt, label, counts, *methods = row
    page, _, qid, status = meta.split("\t")
    context = f"Bad input row {i}"
    require(
        status in {"present", "cleaned", "held", "removed", "null", "empty"}, context
    )
    require((status in {"present", "cleaned"}) == bool(label), context)
    require(status != "held" or not prompt, context)
    for text in prompt, label:
        require(" ".join(text.split()) == text, context)
    outputs = _writer_rows(i, methods)
    return Source(
        int(page),
        qid,
        prompt,
        label.casefold(),
        outputs,
        status in {"empty", "null"},
        _novel(i, counts, prompt, label, outputs["repeated"]),
    )


def load(base: Path, split: str) -> list[Source]:
    """Join the split in lockstep. Each input file contributes one row per ordinal."""
    paths = (
        f"{split}.clean.meta",
        f"{split}.first.txt",
        f"{split}.clean.txt",
        f"checks/{split}.repeated.exposure.tsv",
        *(f"{folder}/{split}.{name}.blank.tsv" for name, folder in WRITERS.items()),
    )
    with ExitStack() as stack:
        files = [
            stack.enter_context((base / path).open(encoding="utf-8")) for path in paths
        ]
        require(next(files[3], "") == EXPOSURE + "\n", "Wrong exposure columns")
        sources = [
            _decode(i, tuple(line.removesuffix("\n") for line in row))
            for i, row in enumerate(zip(*files, strict=True))
        ]
    require(
        len({s.page for s in sources}) == len(sources) > 0,
        "Duplicate page or empty split",
    )
    return sources


def _eligible(s: Source, panel: str) -> bool:
    if panel == "missing":
        return bool(s.prompt) and s.missing
    if not s.prompt or not s.reference:
        return False
    if panel == "ordinary":
        return True
    if panel == "novel":
        return s.novel
    x, y = {"changes": ("donor", "repeated"), "meaning": ("meaning_raw", "meaning")}[
        panel
    ]
    a, first = s.outputs[x]
    b, second = s.outputs[y]
    return a == b == "end" and bool(first and second) and first != second


def _changed(old: list[str], new: list[str], visible: set[str]) -> bool:
    substitutions = [(x, y) for x, y in zip(old, new, strict=True) if x != y]
    if len(substitutions) != 1:
        return False
    x, y = substitutions[0]
    return x.isalpha() and y.isalpha() and x in visible and y not in visible


def _index(sources: list[Source]) -> dict[tuple[int, int, str], set[int]]:
    # Two strings differing at one position must share a first or last word.
    edges: dict[tuple[int, int, str], set[int]] = defaultdict(set)
    for i, s in enumerate(sources):
        words = s.reference.split()
        if s.prompt and len(words) >= 2:
            for pos in (0, -1):
                edges[(len(words), pos, words[pos])].add(i)
    return edges


def select(
    sources: list[Source],
    split: str,
    strata: tuple[tuple[str, int], ...] = STRATA,
) -> tuple[Sample, bytes]:
    """Apply the quotas before looking for a matching page to supply a control."""
    selected: dict[int, str] = {}
    entities: set[str] = set()
    prompts: set[str] = set()

    def free(s: Source) -> bool:
        return s.qid not in entities and s.prompt.casefold() not in prompts

    def take(s: Source) -> None:
        if s.qid != "-":
            entities.add(s.qid)
        prompts.add(s.prompt.casefold())

    pools = ["cohort\trequested\teligible\tavailable\tenrolled\n"]
    for panel, cap in strata:
        eligible = [i for i, s in enumerate(sources) if _eligible(s, panel)]
        available = [i for i in eligible if free(sources[i])]
        before = len(selected)
        for i in sorted(
            available, key=lambda j: digest("select", panel, split, sources[j].page)
        ):
            if len(selected) == before + cap:
                break
            if free(sources[i]):
                take(sources[i])
                selected[i] = panel
        pools.append(
            f"{panel}\t{cap}\t{len(eligible)}\t{len(available)}\t{len(selected) - before}\n"
        )

    edges = _index(sources)
    sample: Sample = {}
    for i, panel in selected.items():
        source = sources[i]
        answers = source.outputs.copy()
        donor = None
        if source.reference:
            answers["publisher"] = "end", source.reference
        words = source.reference.split()
        if len(words) >= 2:
            visible = set(source.prompt.casefold().split())
            choices = (
                edges[(len(words), 0, words[0])] | edges[(len(words), -1, words[-1])]
            )
            donor = min(
                (
                    s
                    for s in (sources[j] for j in choices)
                    if _changed(words, s.reference.split(), visible) and free(s)
                ),
                key=lambda s: digest("swap", split, source.page, s.page),
                default=None,
            )
            if donor:
                take(donor)
                answers["swap"] = "end", donor.reference
        sample[i] = Case(source, panel, answers, donor.page if donor else -1)
    return sample, "".join(pools).encode()
