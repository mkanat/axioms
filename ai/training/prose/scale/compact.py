"""Rebuild small draws from raw lines without any vocabulary from outside the draw."""

from __future__ import annotations

import argparse
import filecmp
import shutil
import subprocess
from contextlib import ExitStack
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import build as index
from ai.training.prose import prepare
from ai.training.prose.free.continue_text import advance
from ai.training.prose.free.questions import Prompt, Surface
from ai.training.prose.free.sample import read
from ai.training.prose.live.names import Names
from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.build import ORDER
from ai.training.prose.scale.draw import publish
from ai.training.prose.scale.shared import folder, group, included, training
from ai.training.prose.scale.write.choices import DIRECT, FREE, Decisions, direct, issue
from ai.training.prose.scale.write.ledger import check, root
from ai.training.prose.scale.write.run import fresh, streams

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.run import Outputs
    from ai.training.prose.free.sample import Opening
    from ai.training.prose.live.names import Words
    from ai.training.prose.live.write import Draft


class Output(NamedTuple):
    """A training sample, numbered afresh from its first article."""

    text: TextIO
    pages: TextIO
    ids: TextIO


def raw(base: Path, work: Path, tags: tuple[str, ...], *, pilot: bool) -> None:
    """Select original training lines independently without consulting the projection."""
    counts = dict.fromkeys(tags, 0)
    choices = [[tag for tag in tags if included(tag, k)] for k in range(10)]
    with ExitStack() as stack:
        out = {}
        for tag in tags:
            dest = work / tag / "links"
            dest.mkdir(parents=True)
            out[tag] = Output(
                *(
                    stack.enter_context(
                        (dest / f"train.{ext}").open("w", encoding="utf-8")
                    )
                    for ext in ("txt", "pages", "ids")
                )
            )
        links = base / "links"
        meta = stack.enter_context((links / "train.pages").open(encoding="utf-8"))
        text = stack.enter_context((links / "train.txt").open("rb"))
        for page, page_id, n in prepare.page_rows(meta):
            chosen = choices[group(page_id, pilot=pilot)]
            rows = list(islice(text, n))
            if len(rows) != n:
                raise ValueError("Missing training rows")
            if not chosen:
                continue
            body = b"".join(rows).decode("utf-8")
            for tag in chosen:
                a = counts[tag]
                out[tag].text.write(body)
                out[tag].ids.write(f"{page_id}\n" * n)
                print(
                    page_id,
                    0,
                    0,
                    page,
                    a,
                    a + n,
                    "-",
                    "-",
                    sep="\t",
                    file=out[tag].pages,
                )
                counts[tag] += n
        if text.read(1):
            raise ValueError("Extra training rows")


def build(base: Path, *, pilot: bool) -> None:
    """Give spellings numbers in compact order. Use plain ballots without a catalog."""
    parent = folder(base) / "compact"
    parent.mkdir(parents=True, exist_ok=True)
    tags = ORDER if pilot else ("a4096", "b4096")
    if any((parent / k).exists() for k in tags):
        raise FileExistsError("Compact indexes already present")
    with TemporaryDirectory(dir=parent) as tmp:
        work = Path(tmp)
        raw(base, work, tags, pilot=pilot)
        previous = compile_program("returns/previous", work)
        binaries = [
            compile_program("live/" + name, work) for name in ("inspect", "joint")
        ]
        for tag in tags:
            dest = work / tag
            links = dest / "links"
            index(links / "train.txt", links / "index")
            prepare.build("train", links, dest / "prose")
            (dest / "prose" / "returns").mkdir()
            subprocess.run([previous, dest], check=True)
            live = dest / "prose" / "live"
            live.mkdir()
            for binary in binaries:
                shutil.copy2(binary, live)
            for name in (
                "prose/train/pages",
                "links/index/starts",
                "prose/returns/bits",
                "prose/returns/earlier",
                "prose/returns/offset",
            ):
                if not filecmp.cmp(
                    dest / name, training(base, tag) / name, shallow=False
                ):
                    raise ValueError((tag, name))
        for tag in tags:
            (work / tag).replace(parent / tag)


class Renumber:
    """Switch from the outside identifiers to an isolated spelling inventory."""

    def __init__(self, source: Surface, target: Names) -> None:
        """Present fresh IDs in first observation order within a question."""
        self.source = source
        self.target = target
        self.reverse: dict[int, int] = {0: 0}
        self.common: dict[int, int] = {0: 0}
        self.translated = 0
        self.unseen = 0
        self.received = 0

    def show(self, o: Opening) -> Prompt:
        """Map only the visible earlier rows and supplied prefix."""
        q = fresh(self.source, o)
        for w in self.target.unknown:
            del self.reverse[w]
        self.target.new.clear()
        self.target.unknown.clear()
        external: dict[int, int] = {}

        def number(w: int) -> int:
            if w in self.common:
                return self.common[w]
            if w in external:
                return external[w]
            k = self.target.number(self.source.names.spelling(w))
            if k < self.target.known:
                self.common[w] = k
            else:
                external[w] = k
            self.reverse[k] = w
            return k

        older = tuple(tuple(map(number, seq)) for seq in q.earlier)
        visible = tuple(map(number, q.prefix))
        self.unseen += bool(external)
        self.translated += any(k < self.source.names.known for k in external)
        self.received += 1
        return Prompt(older, visible)

    def original(self, words: Words) -> Words:
        """Report the same source spellings for supplied and generated IDs."""
        answer = []
        for w in words:
            if w not in self.reverse:
                if w >= self.target.known:
                    raise ValueError("Unseen word was never supplied")
                other = self.source.names.number(self.target.spelling(w))
                if other >= self.source.names.known:
                    raise ValueError("Different spelling in subset")
                self.reverse[w] = other
            answer.append(self.reverse[w])
        return self.source.original(tuple(answer))


def record(out: Outputs, n: int, d: Draft, ids: Renumber) -> None:
    """Record the same decisions in evaluation IDs without changing either reader."""
    print(
        n, d.stop, " ".join(map(str, ids.original(d.words))), file=out.words, sep="\t"
    )
    offset = 0
    for step in d.steps:
        choice = step.decision
        e = step.evidence.one
        print(
            n,
            offset,
            choice.via,
            choice.origin,
            e.width,
            e.sites,
            e.pages,
            len(step.taken),
            " ".join(map(str, ids.original(choice.reply))),
            file=out.steps,
            sep="\t",
        )
        offset += len(step.taken)


def replay(folder_out: Path, r: Decisions, ids: Renumber, *, longer: bool) -> int:
    """Require identical answers and all evidence fields, including every chosen site."""
    total = 0
    names = tuple(w.name for w in FREE) if longer else DIRECT
    with TemporaryDirectory(dir=r.base) as tmp:
        dest = Path(tmp)
        with ExitStack() as stack:
            sink = streams(stack, dest, names)
            for o in read(folder_out / "openings.tsv"):
                q = ids.show(o)
                if longer:
                    drafts = advance(r, q, list(FREE))
                else:
                    b = issue(r, q)
                    drafts = {
                        tag: direct(b.evidence, d) for tag, d in b.answers.items()
                    }
                for name, draft in drafts.items():
                    record(sink[name], o.n, draft, ids)
                    total += 1
        for p in dest.glob("*.tsv"):
            if not filecmp.cmp(p, folder_out / p.name, shallow=False):
                raise ValueError(("Reindex mismatch", folder_out, p.name))
    return total


def compare(base: Path, split: str, *, pilot: bool) -> None:
    """Compare sealed direct and long answers, without consulting the author."""
    parent = folder(base) / "compact"
    tags = ORDER if pilot else ("a4096", "b4096")
    with TemporaryDirectory(dir=parent) as tmp:
        out = Path(tmp) / (split + ".tsv")
        with out.open("w", encoding="ascii") as f:
            print(
                "tag",
                "prompts",
                "with_unseen",
                "with_absent",
                "direct",
                "free",
                sep="\t",
                file=f,
            )
            for tag in tags:
                chosen = root(base, split) / tag
                check(chosen)
                with Decisions(prepared=parent / tag) as r:
                    source = Surface(base / "prose" / split, Names(training(base, tag)))
                    ids = Renumber(source, r.names)
                    short = replay(chosen, r, ids, longer=False) + replay(
                        chosen / "dense", r, ids, longer=False
                    )
                    long = replay(chosen / "free", r, ids, longer=True)
                    print(
                        tag,
                        ids.received,
                        ids.unseen,
                        ids.translated,
                        short,
                        long,
                        sep="\t",
                        file=f,
                    )
                    print(tag, short, long, "matched", flush=True)
        publish([out], parent)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("train", "dev", "test"))
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    if args.pilot and args.split == "test":
        p.error("No pilot test")
    where = home(pilot=args.pilot)
    if args.split == "train":
        build(where, pilot=args.pilot)
    else:
        compare(where, args.split, pilot=args.pilot)
