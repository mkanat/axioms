"""Match held English occurrences to independent sense labels and form balanced tests."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] -- archive digest checked before parsing
from zipfile import ZipFile

from ai.training.voynich.construct.conditional.corpus import load
from ai.training.voynich.construct.data import MAIN, windows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.data import Line, Rows

SOURCE = Path("tmp/voynich/conditional/semcor.zip")
SHA = "126fa2e829ab63edd5b3fd9de45ef1d60d6880e01e25abc55b5ac7918a824655"
type Key = tuple[str, str, str]
type Frame = tuple[str, str]


@dataclass(frozen=True)
class Use:
    """Only the two adjacent Masses, center and document for matching."""

    doc: str
    word: str
    frame: Frame


@dataclass(frozen=True)
class Question:
    """Positions zero and one share a sense, as do two and three."""

    fold: str
    uses: tuple[Use, Use, Use, Use]

    @property
    def apart(self) -> bool:
        """No shared neighbors across the four uses."""
        sets = [set(u.frame) for u in self.uses]
        return all(x.isdisjoint(y) for x, y in combinations(sets, 2))


def tagged_windows(content: bytes) -> Iterator[tuple[Line, Key, str]]:
    """Read only unambiguous labels. Split compounds to check surrounding text."""
    root = ET.fromstring(content)  # ruff: ignore[suspicious-xml-element-tree-usage] -- checked archive digest
    for sentence in root.iter("s"):
        words: list[str] = []
        tagged = []
        for item in sentence:
            text = (item.text or "").casefold()
            att = item.attrib
            pos = att.get("pos", "")
            sense = att.get("wnsn", "")
            lemma = att.get("lemma", "")
            single = text.isalpha() and lemma.isalpha() and not att.get("pn")
            if single and pos in {"NN", "VB"} and sense.isdecimal() and int(sense) > 0:
                tagged.append((len(words), (text, lemma, pos), sense))
            words.extend(w for w in text.split("_") if w.isalpha())
        for i, key, tag in tagged:
            if i >= 2 and i + 2 < len(words):
                yield tuple(words[i - 2 : i + 3]), key, tag


def aligned(doc: str, rows: Rows, content: bytes) -> Iterator[tuple[Key, str, Use]]:
    """Require exactly one matching five-token window in this document."""
    brown = Counter(w for row in rows for w in windows(row, 5))
    tagged = list(tagged_windows(content))
    seen = Counter(w for w, _, _ in tagged)
    for window, key, sense in tagged:
        if seen[window] == brown[window] == 1:
            yield key, sense, Use(doc, key[0], (window[1], window[3]))


def balance(
    left: dict[str, Use], right: dict[str, Use]
) -> Iterator[tuple[Use, Use, Use, Use]]:
    """Prefer exclusive documents first. No reuse within a two-sense comparison."""
    x, y = left.copy(), right.copy()
    while min(len(x), len(y)) >= 2 and len(x.keys() | y.keys()) >= 4:
        a, b = sorted(x, key=lambda k: k in y)[:2]
        c, d = [k for k in sorted(y, key=lambda k: k in x) if k not in {a, b}][:2]
        yield x[a], x[b], y[c], y[d]
        for k in (a, b, c, d):
            x.pop(k, None)
            y.pop(k, None)


def questions() -> list[Question]:
    """Use one occurrence per document and reading, in a fixed hash order."""
    if sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unrecognized annotation archive")
    result = []
    with ZipFile(SOURCE) as archive:
        files = {
            "c" + Path(n).stem.removeprefix("br-"): n
            for n in archive.namelist()
            if n.endswith(".xml")
        }
        if len(files) != 352:
            raise ValueError("Missing Brown document")
        for fold in MAIN:
            _, docs = load("large", fold)
            groups: dict[Key, dict[str, dict[str, Use]]] = defaultdict(
                lambda: defaultdict[(str, dict[str, Use])](dict)
            )
            for doc in sorted(
                docs.keys() & files.keys(), key=lambda w: sha256(w.encode()).digest()
            ):
                for key, sense, use in aligned(
                    doc, docs[doc], archive.read(files[doc])
                ):
                    groups[key][sense].setdefault(doc, use)
            for senses in groups.values():
                for i, j in combinations(sorted(senses), 2):
                    result.extend(
                        Question(fold, uses) for uses in balance(senses[i], senses[j])
                    )
    return result
