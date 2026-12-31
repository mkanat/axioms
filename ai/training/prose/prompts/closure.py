"""Trace the observed difference in echo closure after seeing the scores."""

from __future__ import annotations

from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.prepare import roles
from ai.training.prose.prompts.tables import REPORTS, Table


def trace() -> None:
    """Count decision sources on exact echoes from one-position writers."""
    echoes = {q.text.code(): q for q in roles() if "/echo/" in q.tag}
    counts = Table("method", "spelling", "placement", "first", "period", "End")
    for item, answer in bundle().rows():
        if item.track != "roles" or not answer.method.startswith("word_"):
            continue
        q = echoes.get(answer.code)
        if q is None or q.expected != answer.response:
            continue
        spelling, _, placement, *_ = q.tag.split("/")
        if len(answer.via) != len(q.expected.words) + 1:
            raise ValueError("Missing decisions on an exact closure")
        name, period, last = answer.via[:-2], answer.via[-2], answer.via[-1]
        counts.add(
            (answer.method, spelling, placement, name[0], period, last),
            n=1,
            name_same_source=len(set(name)) == 1,
        )
    counts.save(REPORTS, "closure")


if __name__ == "__main__":
    trace()
