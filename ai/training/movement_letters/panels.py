"""Project authenticated question references into words or letters for scoring."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.motions import HERE
from ai.training.movement_letters.sample import KEY, READERS, sample
from ai.training.questions import transfer
from ai.training.questions.panel import HERE as IDS
from ai.training.questions.panel import WORK as ORIGINAL
from ai.training.questions.panel import Item, fingerprint
from ai.training.questions.score import references as previous
from ai.training.wordspaces.run import letters

if TYPE_CHECKING:
    from ai.training.questions.panel import Words

PANELS = ("dev", "test", "fresh", "transfer", KEY)


def references(panel: str) -> dict[str, tuple[str, str]]:
    """Use directly recorded original writer decisions for each panel."""
    if panel == KEY:
        with (HERE / "writers.tsv").open(encoding="ascii") as data:
            return {uid: (a, b) for uid, a, b in map(str.split, data)}
    return previous(panel)


def project(tokens: Words) -> Words:
    """Keep terminal punctuation, remove all internal typography and fold case."""
    if not tokens or tokens[-1] not in {".", "?"}:
        raise ValueError("Require a final question mark or period")
    body = (letters(w.encode()).decode("ascii") for w in tokens[:-1])
    return (*filter(bool, body), tokens[-1])


def items(panel: str) -> dict[str, Item]:
    """Match the earlier writing panels by original input identifier."""
    if panel == KEY:
        ordered = list(sample())
    else:
        with (IDS / f"{panel}.tsv").open(encoding="ascii") as rows:
            ordered = [line.partition("\t")[0] for line in rows]
    ids = set(ordered)
    if panel == "transfer":
        samples = {q.uid: q for q in transfer.draw()}
    else:
        split = "dev" if panel == "dev" else "test"
        samples = {}
        with (
            (DEST / f"{split}.txt").open(encoding="utf-8") as rows,
            (DEST / f"{split}.ids").open(encoding="ascii") as uids,
            (DEST / f"{split}.owners").open(encoding="utf-8") as authors,
            (DEST / f"{split}.groups").open(encoding="ascii") as groups,
        ):
            for line, number, author, group in zip(
                rows, uids, authors, groups, strict=True
            ):
                uid = number.strip()
                if uid in ids:
                    samples[uid] = Item(
                        uid, tuple(line.split()), author.strip(), group.strip()
                    )
    if samples.keys() != ids:
        raise ValueError("Missing or extra IDs")
    return {uid: samples[uid] for uid in ordered}


class Reference(NamedTuple):
    """One agreed answer, an agreed rejection or an unresolved decision."""

    word: str
    string: str

    @classmethod
    def answer(cls, reply: Words) -> Reference:
        """Fingerprint both views of a nonempty projected response."""
        return cls(fingerprint(reply), fingerprint(("".join(reply),)))

    @property
    def accepted(self) -> bool:
        """Both writers agreed on the complete original wording."""
        return self.word not in {"-", "*"}

    @property
    def rejected(self) -> bool:
        """Both writers declined."""
        return self.word == "-"


def load(panel: str) -> dict[str, Reference]:
    """Check agreement and all identifiers against the original panel."""
    data: dict[str, Reference] = {}
    original = references(panel)
    with (HERE / f"{panel}.tsv").open(encoding="ascii") as records:
        for line in records:
            uid, word, string = line.split()
            result = Reference(word, string)
            a, b = original[uid]
            if (
                uid in data
                or result.accepted != (a == b and a != "-")
                or result.rejected != (a == b == "-")
            ):
                raise ValueError("Reference mismatch")
            data[uid] = result
    if data.keys() != original.keys():
        raise ValueError("Incomplete answers")
    return data


def collect(panel: str) -> None:
    """Require the original agents' saved replies when preparing new digests."""
    original = references(panel)
    readers = "a" if panel == "dev" else "ab"
    grades: dict[str, Reference] = {}
    for i, reader in enumerate(readers):
        seen: set[str] = set()
        base = READERS if panel == KEY else ORIGINAL
        for f in sorted(base.glob(f"{panel}-*-{reader}.tsv")):
            for line in f.read_text(encoding="utf-8").splitlines():
                uid, text = line.split("\t")
                output = tuple(tokenize(text).split())
                key = "-" if text == "-" else fingerprint(output)
                if key != original[uid][i] or uid in seen:
                    raise ValueError(f"Unauthenticated response for {uid}")
                seen.add(uid)
                if original[uid][0] != original[uid][1]:
                    value = Reference("*", "*")
                elif key == "-":
                    value = Reference("-", "-")
                else:
                    value = Reference.answer(project(output))
                if grades.setdefault(uid, value) != value:
                    raise ValueError(f"Projection changed agreement for {uid}")
        if seen != original.keys():
            raise ValueError("Incomplete original replies")
    with (HERE / f"{panel}.tsv").open("w", encoding="ascii") as out:
        for uid in original:
            print(uid, *grades[uid], sep="\t", file=out)
    load(panel)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="+", choices=PANELS)
    for name in parser.parse_args().panels:
        collect(name)
