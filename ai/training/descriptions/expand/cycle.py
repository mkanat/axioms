"""Ask the paragraph-to-description writer what it can recover from our proposed prose."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, fields
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import cards, draft, inputs, judge, ledger, longer
from ai.training.descriptions.expand.effects import contains
from ai.training.descriptions.write import channel, run

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Words


SHORT = ("plain", "aligned", "reciprocal")
LONG = ("plain_once", "aligned_once", "reciprocal_once", "reciprocal_again")
STANDARD = ("shared", "repeated")
LINKED = ("linked_positions_raw", "linked_positions")
RULES = (*STANDARD, *LINKED)


class Reply(NamedTuple):
    """One short or long proposal with its supporting article IDs."""

    answer: cards.Answer
    donors: frozenset[int]


class Question(NamedTuple):
    """Available observations only."""

    n: int
    groups: list[str]
    d: Words
    p: Words
    offers: dict[str, Reply]

    def opening(self, name: str) -> Words:
        """Expose the paragraph formed from the proposal and its given prefix."""
        return self.p + self.offers[name].answer.tokens


def questions(folder: Path) -> Iterator[Question]:
    """Keep the same prompt sample and explicitly hide the description from the return path."""
    words = cards.vocabulary(inputs.index(pilot="pilot" in folder.parts), folder)
    results = draft.read(folder / "drafts")
    for (n, groups), row in zip(
        longer.origins(folder), cards.requests(folder / "selected"), strict=True
    ):
        if n != row.number:
            raise ValueError("Misaligned prompts")
        d = tuple(words[w] for w in row.description)
        p = tuple(words[w] for w in row.prefix)
        k = len(p)
        blank = cards.Answer(str(n), k, "limit", ())
        offers = {"prefix": Reply(blank, frozenset())}
        for name in draft.METHODS:
            for update in (False, True):
                passage = next(results)
                if (n, name, update) != (
                    passage.number,
                    passage.method,
                    passage.reopen,
                ):
                    raise ValueError("Unexpected passage order")
                if passage.name not in LONG and (update or name not in SHORT):
                    continue
                answer = cards.Answer(
                    str(n),
                    k,
                    ("limit", "end", "pass")[passage.halt],
                    tuple(words[w] for w in passage.words),
                )
                donors = frozenset(
                    s.donor for s in passage.steps if s.donor != ledger.MISSING
                )
                if passage.name in LONG:
                    offers[passage.name] = Reply(answer, donors)
                if name in SHORT and not update:
                    short = (
                        answer._replace(tokens=answer.tokens[:6], status="limit")
                        if len(answer.tokens) >= 6
                        else answer
                    )
                    offers[name] = Reply(short, donors)
        yield Question(n, groups, d, p, offers)
    if next(results, None):
        raise ValueError("Duplicate drafts")


class Recovery(NamedTuple):
    """One recovered short row from the other writer."""

    donor: int
    status: str
    words: Words

    def exact(self, given: Words) -> bool:
        """Require every Mass and End in the short row."""
        return self.status == "end" and self.words == given

    def order(self, given: Words) -> tuple[bool, int]:
        """Count matching positions measured from Start and from End."""
        n = min(len(self.words), len(given))
        left = sum(self.words[i] == given[i] for i in range(n))
        right = (
            sum(self.words[-1 - i] == given[-1 - i] for i in range(n))
            if self.status == "end"
            else 0
        )
        return self.exact(given), left + right


type Panel = dict[tuple[str, str], Recovery]


def expose(folder: Path) -> None:
    """Transfer only visible and proposed prose into the other writer's question file."""
    seen = set()
    with (folder / "return.prose").open("w", encoding="utf-8") as target:
        for q in questions(folder):
            for key in q.offers:
                p = q.opening(key)
                if p not in seen:
                    seen.add(p)
                    print(" ".join(p), file=target)
    print(folder, len(seen), "unique prose questions", flush=True)


def local(*, pilot: bool) -> Path:
    """Keep both compiled readers in this experiment's ignored work directory."""
    base = inputs.work(pilot=pilot) / "return"
    base.mkdir(exist_ok=True)
    article = inputs.index(pilot=pilot).resolve()
    shared = base / "index"
    if not shared.exists():
        shared.symlink_to(article, target_is_directory=True)
    if not shared.samefile(article):
        raise ValueError("Mismatched return-path index")
    return base


def issue(folder: Path, *, pilot: bool) -> None:
    """Supply deduplicated prose and no new labels to the independent writer."""
    expose(folder)
    base = local(pilot=pilot)
    with (
        (folder / "cycle.tsv").open("w", encoding="utf-8") as output,
        (folder / "return.prose").open(encoding="utf-8") as stream,
    ):
        for batch in batched(enumerate(stream), 8192):
            lines = run.live(
                base, (f"{i}\t0\t{text.rstrip()}\t\n" for i, text in batch)
            )
            for line in lines.splitlines():
                name, donor, i, k, how, words = line.split("\t")
                if name in STANDARD and k == "0":
                    print(i, name, donor, how, words, sep="\t", file=output)
            print(folder, "standard", batch[-1][0] + 1, flush=True)
        stream.seek(0)
        with channel.Reader(base, "breadth") as reader:
            for j, text in enumerate(stream):
                result = reader.ask(text.rstrip()).proposals
                for name in LINKED:
                    proposal = result[name]
                    print(
                        j,
                        name,
                        proposal.donor,
                        proposal.state,
                        proposal.words,
                        sep="\t",
                        file=output,
                    )
                if j % 5000 == 4999:
                    print(folder, "linked", j + 1, flush=True)


def read(folder: Path) -> Iterator[tuple[Question, Panel]]:
    """Pair the answers for each distinct passage with the corresponding proposals."""
    with (folder / "return.prose").open(encoding="utf-8") as texts:
        addresses = {tuple(line.split()): i for i, line in enumerate(texts)}
    table: dict[tuple[int, str], Recovery] = {}
    with (folder / "cycle.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            j, name, donor, status, text = line.rstrip("\n").split("\t")
            i = int(j)
            if (i, name) in table or name not in RULES or not 0 <= i < len(addresses):
                raise ValueError("Unknown or duplicate return")
            table[(i, name)] = Recovery(int(donor), status, tuple(text.split()))
    if len(table) != len(addresses) * len(RULES):
        raise ValueError("Missing replies")
    for q in questions(folder):
        panel = {}
        for tag in q.offers:
            i = addresses[q.opening(tag)]
            for method in RULES:
                panel[(tag, method)] = table[(i, method)]
        yield q, panel


def votes(q: Question, panel: Panel, base: str) -> dict[str, str]:
    """Prefer the exchange only on stronger evidence under the given comparison."""
    main = "reciprocal"
    out = {"base": base, "always": main}
    direct = {key: contains(q.opening(key), q.d) for key in (main, base)}
    out["direct"] = main if direct[main] and not direct[base] else base
    for label in RULES:
        a = panel[(main, label)]
        b = panel[(base, label)]
        obtained = a.exact(q.d) and not b.exact(q.d)
        out[label] = main if obtained else base
        if label in {"repeated", "linked_positions"}:
            suffix = "" if label == "repeated" else "_linked"
            out["positions" + suffix] = main if a.order(q.d) > b.order(q.d) else base
            out["independent" + suffix] = (
                main
                if obtained
                and not direct[main]
                and a.donor != ledger.MISSING
                and a.donor not in q.offers[main].donors
                else base
            )
            out["unless_lost" + suffix] = (
                base if b.exact(q.d) and not a.exact(q.d) else main
            )
    return out


@dataclass(slots=True)
class Totals:
    """Contrast return of the supplied description with simple readback."""

    n: int = 0
    direct: int = 0
    recovered: int = 0
    gain: int = 0
    loss: int = 0
    same_donor: int = 0
    not_copied: int = 0
    other_donor: int = 0
    new_other: int = 0

    def add(self, q: Question, panel: Panel, name: str, method: str) -> None:
        """Also flag exact recovery without borrowing the same support."""
        answer = panel[(name, method)]
        original = panel[("prefix", method)].exact(q.d)
        hit = answer.exact(q.d)
        literal = contains(q.opening(name), q.d)
        donor = answer.donor in q.offers[name].donors
        self.n += 1
        self.direct += literal
        self.recovered += hit
        self.gain += hit and not original
        self.loss += not hit and original
        self.same_donor += hit and donor
        self.not_copied += hit and not literal
        self.other_donor += (
            hit and not literal and answer.donor != ledger.MISSING and not donor
        )
        self.new_other += (
            hit
            and not literal
            and answer.donor != ledger.MISSING
            and not donor
            and not original
        )


def score(part: str, cut: int, folder: Path, *, pilot: bool) -> None:
    """Compare first the round trip and then the elected prose."""
    totals: dict[tuple[str, str, str], Totals] = defaultdict(Totals)
    counts = judge.Panels()
    cases = read(folder)
    pair = next(cases, None)
    for i, article in enumerate(judge.articles(part, cut, pilot=pilot)):
        if not pair or i != pair[0].n:
            continue
        q, panel = pair
        if q.d != article.d or q.p != article.body[:cut]:
            raise ValueError("Incorrect visible evidence")
        for group in q.groups:
            for name, rule in panel:
                totals[(group, name, rule)].add(q, panel, name, rule)
            for base in ("plain", "aligned"):
                selection = votes(q, panel, base)
                states = {
                    key: judge.grade(q.offers[chosen].answer, article.body[cut:])
                    for key, chosen in selection.items()
                }
                for key in states:
                    counts.compare(group + "_" + base, key, "base", states)
                    if key not in {"base", "always"}:
                        counts.compare(group + "_" + base, key, "always", states)
                        counts.compare(group + "_" + base, key, "direct", states)
        pair = next(cases, None)
    if pair:
        raise ValueError("Unmatched prompts")
    counts.save(folder / "decisions.tsv")
    with (folder / "recovery.tsv").open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        keys = [x.name for x in fields(Totals)]
        writer.writerow(("group", "prose", "short", *keys))
        for key, t in sorted(totals.items()):
            writer.writerow((*key, *(getattr(t, k) for k in keys)))


def main() -> None:
    """Complete the writing in both directions before looking at held-out prose."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test"))
    parser.add_argument("--cut", choices=(2, 8), type=int, default=8)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part != "dev":
        parser.error("Pilot uses only dev")
    folder = inputs.work(pilot=args.pilot) / args.part / str(args.cut)
    issue(folder, pilot=args.pilot)
    score(args.part, args.cut, folder, pilot=args.pilot)


if __name__ == "__main__":
    main()
