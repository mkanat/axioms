# Replicating composition on PG-19

Before inventory or reading, freeze the 606 reciprocal pairs from
[the scale experiment](../../scale/mutual.tsv). Use them in both directions with
exact case and no sentence cues. The training boundary includes the entire
paragraph reaching 100 million supplied tokens. Check the new positions against
the same paragraphs, with no crossing between them.

Use PG-19 book IDs ordered by the SHA-256 digest of `next-book/` plus ID after
the first 200 million training tokens. Take positions 5000 through 6999,
zero-based. Each book ID represents a title. Count only whole supplied
paragraphs with 6 to 45 tokens, initial uppercase character and final token
period, exclamation point or question mark. Omit paragraphs occurring in
training or more than once in the held slice. Require three distinct mapped
source words, with each pair of replacements unseen in training at that signed
separation. Start with at least one adjacent pair of changes. If fewer than 600
books qualify, increase the permitted minimum gap one token at a time until 600
books qualify or no further titles are possible. Take the first 600 eligible
titles in the fixed order, or all if fewer. Within a title minimize the closest
gap, then the total span, then the SHA-256 digest of the book, paragraph and
indices. This deliberately stresses close changes.

The primary question is whether the triple is grammatical on **all** assigned
titles before any knowledge of singles. Use exact originals and judge all seven
other variants under the [grammar rubric](../plan.md#reader-instructions).
Record every outcome and compare the three singles, three doubles and triple.
The secondary question is how often at least one combined change fails despite
three passing singles. Also count triple failures despite passing doubles. Blind
paired GPT-6.2 Sol readers at high effort to related variants, methods and
answers. Resolve splits and uncertainties independently with GPT-6.3 Astra at
medium effort, also blinded to votes. Count uncertainties separately and show
bounds. Keep assignments irrespective of results.

The target is the complete finite set of up to 600 designated title
opportunities. Report exact counts for this census without extrapolating to
other books. With complete judgments, a rate above 5% or below 5% is detected
without sampling error, for example 60 or six in 600. Unresolved labels and
reader disagreement can still prevent a conclusion. As a planning check only,
also calculate exact binomial power against a 5% benchmark at 10% and 1% failure
rates with 2.5% per tail under hypothetical independent titles. As in the prior
plan, 320 qualifying titles would give over 90% power at both alternatives. Do
not assume independent titles for the reported census.

## Inventory locked before grading

1,063 titles contain an eligible adjacent pair of edits. The first 600
constitute the designated panel. For the planning calculation on 600
hypothetically independent books the exact critical counts are at most 19 or at
least 42, with power 0.999996 at 1% and 0.99575 at 10%.
