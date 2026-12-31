"""Three teaching rows for a fully local demonstration."""

from __future__ import annotations

from ai.training.inquiries.data import Example, Prompt, tokenize

EXAMPLES = (
    ("The workshop was founded in 1907.", "When was the workshop founded?", "1907"),
    ("A replacement was built in 1938.", "When was a replacement built?", "1938"),
    ("The old bridge was moved in 1967.", "When was the old bridge moved?", "1967"),
)


def small() -> tuple[Example, ...]:
    """Use only invented sentences, omitting all answer coordinates."""
    return tuple(
        Example(Prompt(tokenize(p), tokenize(q)), tokenize(a)) for p, q, a in EXAMPLES
    )


EASY = Prompt(
    tokenize("The little convent was reopened in 1918."),
    tokenize("When was the little convent reopened?"),
)
BRIDGE = Prompt(
    tokenize("The new bridge in Elvus was completed in 1850 and opened in 1851."),
    tokenize("When was the new bridge in Elvus opened?"),
)
