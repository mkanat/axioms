# Can repeated words become new origins for one another?

The [earlier check](../../corpus/revisions/location-plan.md) used a single Mass
or a triple seen once in each version of the same article. Where a hidden
spelling survives, many of these origins recover its exact new position. But a
visible word such as `the` can occur several times. How can we use it as an
origin when we do not yet know which instance to align? We try a reciprocal step
from [the paper](../../../symbols.md).

## Ask without checking the later spelling

Use all shared pages with paragraphs on both sides of the
[Wikipedia comparison](../../corpus/revisions/README.md) in development and
test. Work page by page, with no associations carried over from earlier pages.
The earlier development sample motivated this design. Freeze the final procedure
before the shared test release.

As in the audit, conceal one eighth of case-folded word forms and punctuation,
all occurrences in both articles at once. Use a different opaque sentinel per
version, so the concealed locations can never match. First choose a paragraph by
the largest number of disjoint three-position Collections occurring once in each
article and matching in order. Ties take the first later paragraph. No
qualifying triple means abstention. Record whether the stringent retention
conditions also hold. Keep the choice of paragraph fixed.

Ask about the positions of the hidden alphabetic spellings seen just once in the
**earlier** article, even if that spelling has disappeared in the later article.
Write all the answers before comparing them with the new text. The primary
counts use one queried word per original paragraph, chosen by the audit
priority, and include failure to assign the paragraph. The writer receives a
position in the earlier paragraph. It can project to **any** position in the
later paragraph, with no use of the desired spelling and no restriction to
hidden slots. Success means the same exact spelling is there. Spelling agreement
cannot by itself certify the same Meaning.

## Give a repeated Mass a particular position

1. Start with pairs `(a,b)` for each visible spelling unique in both full
   articles, where `a` is in this old paragraph and `b` in the chosen new one.
2. For each remaining visible position `p` in the old paragraph, use the nearest
   paired origin in that paragraph. Break ties by earlier position. The
   corresponding new position would be `q = b + p - a`. Require an unassigned
   visible `q`, the same Mass at `p` and `q`, and a return to `p` on applying
   the same test from `q` with old and new interchanged.
3. Add all passing pairs simultaneously and repeat with the additional origins.
   Existing pairs stay fixed. No assignments carry over from one paragraph to
   the next. Every successful round reduces the number of free positions. Stop
   at the first round with no addition.
4. At the initial stage, after one round, after two and at completion, project
   each query from its nearest earlier origin by the same arithmetic. The
   primary comparison uses the last stage against the first. A secondary
   comparison asks whether a second or later pass improves the first. Also
   demand agreement of the nearest origin on each side of the query. Keep
   abstentions explicit.

## Competing explanations

Use the same question, same later paragraph and same actual positions.

- For a simpler agreement test retain corresponding first occurrences, second
  occurrences and so on whenever the count of the visible Mass is the same in
  the paired paragraphs. Separately, use the nearest exact triple center or keep
  the original position from Start or End.
- Skip the return requirement while still requiring equal spelling. A clash for
  the same later position goes to the closer origin and then the earlier
  claimant. Also try using the new paragraph as the source of proposals.
- Keep reciprocal displacement but dispense with equal spelling. Independently,
  rotate the visible, initially unassigned later Masses by one position among
  themselves for expansion only, preserving the inventory and all initial pairs.
  These controls show the effects of adding more origins even when their
  identity carries little or no information.
- Let both the closest left and closest right origins make proposals. Require
  the same Mass, a reciprocal proposal from either direction, and just one
  admissible partner at both ends. A word at the start or end can use the one
  side available. This is a distinct experimental variant.
- Run the main method with the reverse direction of ties in both versions.
  Follow at least one second-pass change to an individual necessary earlier
  assignment if such a case exists. Check the count of cases where the same
  improvement was already available from ordinals or triples.

Retain paired wins and losses, affected pages, a single request per page, the
unfiltered lead comparison, the strictly matched subset, the subset with a
surviving unique answer at a different distance from **both** boundaries and the
subset where the answer disappeared. The last two conditions use evidence
available only for scoring. Report displacement and abstention separately from
complete preservation of the article.
