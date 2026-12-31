# Can the same Mass have different partners in two uses?

This is a follow-up to [the lexical counts](../README.md). Those counts already
exposed many word pairs. We know the schema and the approximate
[inventory of examples](../../../corpus/entries/coverage.txt). This plan
precedes inspecting example text, running any of the new pair assignments or
seeing their answers. The sealed [word proposals](../before.sha256) and
[original open search](../../../meaning/open_transfer.md) came from positions
alone. The source of checks is English Wiktionary, as
[extracted](../../../corpus/entries/README.md) in October 2026. We will use it
to pose and score questions. We will never take observations for the position
table, origins for the open search or parameters of a ranking rule from this
dictionary.

[Similarity from Symbols](../../../../symbols.md) suggests comparing several
positions relative to an origin, changing the origin and testing further
positions. We want to know whether such observations can support different
readings of one spelling and select an origin for a continuation.

## Positions before meanings

Build a position table for **every** alphabetic spelling in the PG-19 training
books, excluding [likely reference works by title](../../opposites/screen.py).
Use its case-folded token order, counting punctuation as positions, and never
cross a paragraph. For each occurrence, record six positions each way. This
width follows the scale of the paper's example matrix. For a spelling with N
occurrences keep K = min(N, 65,536). Take zero-based occurrences
`floor((2j+1)N/(2K))` for j from zero through K−1, in order. This keeps every
rare occurrence while bounding the influence and computational cost of very
frequent words. Record frequencies before this cap too. Preserve zero as
padding, never as an observed word.

Keep the union of nominations from all [six earlier ledgers](../derive.py).

- Use each of the four open searches with its original direction and its ties.
- Keep reciprocal choices from either Tatoeba half. Use both directions on all
  unique quartet assignments and every alignment accepted on any pass of either
  Brown or Books, with and without the overlap restriction.
- Require exact case-folded alphabetic spellings of at least two letters for the
  sense tests. Pool identical directed nominations, preserving their separate
  provenance. The open continuation test uses the complete original Frame lists
  including single letters, with all five matched control lists.

## Examples

Check **two different senses of the same entry** of the same spelling x, holding
part of speech fixed. Require distinct nonempty gloss lists. Never use the gloss
text for a decision. Keep the following sources separate.

- Primary examples have type `example` with no extracted reference. Check the
  subset supported by
  [literal usage templates and exact offset agreement](../../../corpus/entries/markup/README.md).
  An absent reference does not establish authorship.
- Secondary examples are marked `quotation` with a nonempty reference. Require
  different reference strings in a pair. A single source can have more than one
  description.

Require an unmarked entry, one valid highlighted span equal to the head after
folding case, and exactly one occurrence of x as a PG-19 token in the text. Keep
at least four alphabetic tokens overall and at least two alphabetic context
positions within six places of x. Require different token sequences. For named
choices y and z, neither spelling may appear in either example.

Reject an example if **any** six consecutive alphabetic tokens occur in a
training book, counting across paragraphs within a book, or in a training row of
Tatoeba, Brown or Books. Count only alphabetic tokens in this copied-text check
and compare exact folded token IDs. For shorter examples check all four or five
words together. Include even the excluded books in this screen. Also report a
stricter subset with no repeated four alphabetic tokens covering x in any of
those materials. This can reject generic language. It can miss paraphrases,
modified tokenization and source overlap.

## Three questions

1. **A discovered partner.** Take a proposed x→y with an ordinary `synonyms`
   link from x to y attached to exactly one sense across x's entries. Require
   empty source markers on the link and its entry. Exclude y if x also lists it
   as an antonym under an unmarked link. Keep the broader near-synonyms grouped
   under synonyms by the extractor. Take a usage A from the supported sense and
   B from another sense of that same entry. Is the position table for y more
   consistent with A? B need not be impossible for y. Test the same comparison
   for x and a substitute z from the earlier nominations for x, nearest y in raw
   screened book occurrence count, without looking up z in the dictionary. Omit
   this last comparison when unavailable. Also test differences between y and
   these controls on the same A and B.
2. **Two distinct positive choices.** Take x with two different partners y and
   z, each exclusive to a different sense as above. Give the procedure the two
   alternatives without the assignment. Does the evidence favor y for A and z
   for B against the exchange? This uses both readings and both partner
   spellings once in each assignment. It also allows testing spellings
   unselected by the earlier studies. Separate cases where one or both were
   actually proposed, including any overlap with the first question. Giving
   alternatives is a diagnostic and says nothing by itself about whether the
   procedure could have proposed them.
3. **Open continuation.** Use two examples of x distinguished as above, with
   **no requirement for any synonym**. Require at least one alphabetic token
   among the six positions before x and an alphabetic token immediately after.
   Starting with the prefix through x, select a partner only from x's previously
   nominated Frame choices. Predict the actual next spelling with no
   alternatives supplied. Compare the original spelling, an equal choice among
   those partners and the five sets of replacements. Keep every token after x
   out of the request, including its distance to the end. The test material
   consists of actual examples chosen for analysis of ambiguous x. The open
   search gets no hint about the senses, any listed partners, or the pair
   assignment.

For questions 1 and 2 require x and named partners to occur in the screened
books. Score one eligible comparison per spelling per question and source.
Select the first by deterministic hash order, prioritizing the entry, senses and
named partner choices ahead of example identity. Do all matching and selection
before scoring any positional agreements. Keep direction explicit in the answer
key. Count all ties. A unique but erroneous assertion by an editor, incomplete
sense coverage, similar uses across two senses and an incorrect extraction can
all complicate the check.

## Decisions and controls

Let an example's alphabetic observations near x be (word, signed position)
pairs. Preserve the original offsets, including gaps for nonalphabetic tokens.
For a possible new origin y use two tests.

- Count the fraction of individual positions supported by the book table. A
  position (w,d) is supported when d occurs in M(w,y).
- Count the fraction of **pairs** of these positions that occur together in one
  row aligned on y with both offsets exact. This is the primary rule. Repeated
  observations of the same pair give one witness. When a prefix offers fewer
  than two positions give zero for the pair fraction.

In the two-choice comparison sum the two agreements for each assignment. Prefer
larger, counting ties as half for descriptive totals. For a single partner
compare its two fractions directly. Report wins, ties and losses separately.
Test direction by reflection and by allowing the same words anywhere within the
twelve columns, keeping multiplicity for repeated words. Repeat after omitting
training neighborhoods containing x for y or z. Repeat at 4,096 observations per
origin when both compared partners reach that count, using the same midpoint
procedure on the stored rows. Also compare ordinary and strict overlap
exclusions, similar counts in powers of two, exclusion of the twenty most
frequent alphabetic origins, [the spelling test](../details.md), literal source
links and a subset disjoint in head and partner spellings. Use paired changes on
the same items when comparing methods. These subsets can be small and overlap
heavily.

For the open search choose by the fraction of prefix pairs supported, breaking
ties by the fraction of single positions supported. Average any remaining ties.
From each chosen origin offer the most frequent immediately following alphabetic
spellings in the stored observations, including every tie at the cutoff for
fractional credit. Count exact recovery at one and five choices. Also try first
restricting those training rows to an exact match at −1, using the original
offers when none qualify. Use the same tests for x, for the equal choice and for
controls. Score zero for an unanswered prediction. Report changes across the two
uses within each spelling and how often transfer recovers something missed by x
alone.

The principal comparison is the signed joint rule on two positive choices in
unreferenced examples. The other questions test how much of that information
survives open discovery and whether a changed origin helps actual construction.
The widths, caps, quotients, selection and tie rules are experimental choices.
They do not follow uniquely from the paper.
