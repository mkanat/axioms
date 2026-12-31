# Can an exchange of letters reveal a contrast between other words?

[Similarity from Symbols](../../../symbols.md) allows a Mass to be made of
letters, a Collection to be an origin, and the same row to be aligned on
multiple origins. We try these in a particular order. Look for the same letter
addition in many pairs of words. Look for positions that these pairs share in
prose. Then take **other** pairs that can occupy the same position in the same
utterance. Can we tell which are opposite in Meaning? Does this distinction help
us put a second word after a first one in new prose?

These are our experimental choices, including the minimum counts and thresholds.
The [earlier study](../../opposition/README.md) suggested the first letter
change, its possible interpretation and the reversal control. The
[short utterance study](../../bridges/README.md) suggested which exchanges to
examine. These studies already used some of the same books and utterances. This
plan comes after exploring **training** inventories, examples and position
counts, including agreement with the authors in those same books. We have
received general information about dictionary coverage and source quality. The
dictionary comparisons, external passage results and reading judgments remain
unseen. Freeze the plan, code, packets and forecast tables at this point.

## From words to letters and back

1. Use all [PG-19 training books](../../corpus/README.md) after a
   [title screen](screen.py). A first scan found such positions as
   `adj . X ' , not Y`. The books include several actual dictionaries. Remove
   all books matched by a deliberately broad pattern for dictionaries,
   thesauruses, words, language and related topics. This excludes entire works,
   including some unrelated ones, and could miss others. Recount every Mass and
   every eligible use from scratch without the 210 removed books. Use none of
   the excluded positions to choose words. Keep case-folded paragraphs as rows.
   Require a candidate spelling to have at least three ASCII letters, nothing
   else, and 20 through 2,000,000 uses in the retained books.
2. In the [Tatoeba training text](../../corpus/tatoeba.md) use the
   [whole utterance frames](../../bridges/frames.py) with 2 to 24 distinct
   observed fillers, counting before the book vocabulary screen. Keep the entire
   rest of the utterance fixed, including punctuation and both boundaries. A
   pair of eligible spellings sharing even one such position belongs to the
   examination set. There are 282,704 pairs of 17,986 spellings. We make a
   forecast for every pair.
3. In the book vocabulary align right and left edges. Collect pairs that differ
   only by one to four additional letters at one end of a base with four or more
   letters. Remove every pair in the examination set from this discovery
   process, including 1,043 overlapping pairs. An individual word may still
   participate.
4. Count different bases for each addition with the two forms exactly two
   positions apart in a paragraph and an alphabetic word between them. Keep
   either order. Pick the initial addition with the most such bases. This is
   `un` (1,122 bases). Compare with the second one, `re` (482), and the most
   common final addition, `s` (2,868). Our interpretation of the first group as
   potential opposites is a hypothesis suggested by the earlier study. Counting
   the bases cannot itself name the relationship.
5. For the same spelling changes, including those at other distances, take every
   occurrence of `U X M Y` where X and Y are the two forms in either order. M is
   the entire interval of one through five positions, including at least one
   alphabetic token. U takes zero, one or two immediately preceding positions.
   Match the full spellings in U and M, leaving X and Y free. Count distinct
   `un` pairs, distinct books showing them and all distinct spelling pairs in
   this alignment. One occurrence may appear in several alignments. A pair
   counts once per alignment, regardless of how often it appeared.
6. Retain alignments with an alphabetic word in U, at least twenty `un` pairs
   and twenty supporting books, and at least one third of the spelling pairs
   from that change. This leaves **29 different alignments** and **seven
   different interiors M**. We chose these cutoffs after inspecting inventories
   in the books. No connective or part of speech was supplied.

## From positions to a proposed Meaning

For each pair in the examination set count books with an occurrence at one or
more retained alignments in either order. Count one book once. This is the
primary prediction **Joint**. Examples near the top include consecutive numbers
as well as opposites. Other words often seen in the same positions need not have
the same relationship.

The main alternative **Gap** (called `inside` in the writer) drops U from
exactly these alignments. A second alternative **Earlier** keeps U and the
required distances but ignores the spelling inside M. Take the smaller of these
two counts to test whether separate evidence suffices (`split`). Also put U
after the second word, reflected at the two endpoints (`after`), and count the
same distances without either requirement. Count nearby pairs anywhere one
through six places apart, matching the same source and paragraph boundaries.

Other checks in [the counts](count.cpp), [choice of positions](forms.py) and
[comparison code](dictionary.py) include the following.

- Use the more selective half-share rule with ten bases and ten books, keep
  punctuation-only earlier origins too, remove the share cutoff, change which
  letter addition supplied the signs, or use each of the two most common
  single-word interiors alone. These choices yield different numbers of
  positions. Also measure unrestricted occurrences and proportions of all books
  with the two words nearby.
- Compare the numbers of different alphabetic midpoints, midpoints observed on
  at least two books and midpoints permitting **both orders**. Try the number of
  alternative uses in Tatoeba, favoring fewer such shared positions for an
  opposite, and the raw frequency of the candidate in the books.
- **Realign through a third word**. Mark an exchange as a possible contrast when
  Joint has at least two books. Mark a narrow exchange when these two words were
  the only two occupants of some Tatoeba frame. A third word earns a mixed vote
  if it has a marked contrast with one endpoint and a narrow exchange, without
  the contrast mark, with the other. Count distinct such words. Compare with the
  number of third words marked in both directions, the fraction mixed among
  these two possibilities (one half when neither), unconstrained common
  partners, and the same step with Gap or Earlier instead. The main recursive
  test is whether the mixed count can distinguish the choices **when neither
  pair ever occurred at Joint**. Also compare using this count after ties, or
  trusting Joint only at two books or more before switching to mixed votes.

### Independent dictionary check

Use [English Wiktionary](../../corpus/entries/README.md) only for scoring.
Require exact lowercase spelling. Accept an explicit `antonyms` or `synonyms`
record at a particular sense in either direction, with empty external source
fields on both the head entry and the relation. Exclude blank or identical
targets. Exclude a pair that has both labels in these unmarked records, even if
one label is at entry level. Distinct senses can still cause mistakes. Also
check the choices including whole-entry relations, then allowing external
relation sources. Repeat with direct matching
[markup](../../corpus/entries/markup/README.md), dropping near-synonym templates
and treating a revision and definition line as one source. These last checks
reuse dictionary content.

For each head X with both kinds of links among its eligible partners compare
**every stated opposite against every stated synonym**. Prefer the word with
more Joint support as the opposite. Award a tie half credit. Primary score
weights all heads equally, averaging over the choices at each head. Report raw
wins and ties, gains and losses against controls, and how many heads favor
either rule. Compare the following subgroups, which can overlap.

- Same actual utterance frame for all three words, or both relations stated
  under the same head in the same sense, or reciprocal attestation of both.
- No two words with common first or last three letters or one inside the other.
  Separately exclude every member of a discovery `un` pair. Keep another panel
  of disjoint spellings, selected by hash of the head and unordered
  alternatives.
- Both alternatives observed with the head at Joint, neither observed, both at
  Gap, or both nearby.
- Match candidate book frequencies and nearby book counts within a factor of
  two, requiring positive evidence. Add Gap counts and then the number of shared
  Tatoeba frames under the same restriction.

Also have the writer select a single partner for each X from **all** its
eligible alternatives. Count explicit opposed, synonymous and unresolved
choices. Include the subset with evidence for both kinds of relationship. An
absent link is unknown. A reported synonym need not be interchangeable in a
particular use.

### Independent readings in actual utterances

[Draw](blind.py) 235 disjoint sets of three words. Each set shares one Tatoeba
frame. Joint supports X and one alternative on at least two books. There is no
such observation even once for X and the control. Gap and midpoint reversal must
support the control at least as strongly as the proposed contrast. No two words
share the first or last three letters or include one another. Match alternative
word frequencies in the books, Gap, nearby book counts and the number of shared
utterance frames within a factor of two, then four. Choose in hash order in each
band, avoiding reused words and carrier rows. There are 118 tighter and 117
wider matches. A separate high-support panel takes the first 200 nonoverlapping
pairs by descending Joint count and then hash, keeping distinct spellings under
the same letter screen. Select one shared utterance per pair by a separate hash.
Its members can recur in the matched panel.

Have two new AI sessions judge each item by the [same instructions](rubric.md).
Each reads a small packet of up to 40 items. Never show both alternatives for
the same matched case in a session. Use separate hash orders for selection,
which comparison goes into which packet, display order and which word appears
first. Primary outcome is **both readers identifying opposites**. Also count
near-equivalence, conventional counterparts, different alternatives, other,
uncertain and disagreement. Include the tighter matches and report paired
differences. These are judgments by agents in one model family on the utterances
which established exchangeability.

## From the relationship back to positions

[Write](write.py) an actual next word after U X M in another collection of
English. Independently count all matching X M openings without the earlier
origins. Every X belongs to the original Tatoeba inventory. The seven M's cannot
end at the same cut. Choose the longest observed U for that M when more than one
applies. A period, other punctuation and End all count as possible actual
answers. Forecasts are fixed for all 647,496 possible combinations of 17,986
spellings with the 29 earlier origins and seven bare interiors. No held-out
prefix, label, following word, distance to End or answer list is available to
the writer. The same pair forecasts as above apply everywhere. Ties between
partners use more shared utterance frames, then greater word frequency in the
books and earlier spelling ID. The `retry` rule uses mixed evidence first to
settle its ties, then frequency and earlier ID.

Use the
[full 2023 English Wikipedia training articles](../../corpus/articles/README.md)
as the external corpus. Use the
[2015–20 ParlaMint turns](../../corpus/speech/README.md) as a second corpus,
counting one uninterrupted turn as a document. Neither source entered the word
or letter counts. The sources are large reused corpora. They can quote earlier
language or repeat phrases and passages. Numbered turns can belong to the same
meeting. These are descriptive counts.

1. **Is the position more likely?** Keep X, M and the proposed Joint partner
   fixed. Compare the rate at which that partner is the next token after X M
   with and without a qualifying U. Keep just the first X M on each document
   before labeling either side, and require a document on each side. Weight the
   control rates by their numbers of observations with U. Also report unweighted
   means across X M and counts favoring either side. Repeat for Gap and the
   other controls. A stricter pair of writers excludes the **entire present
   interior M** from their supporting Joint or Gap books, retaining only books
   with a match at some different interior. They still use the whole Tatoeba
   exchange inventory.
2. **Can we supply the next word?** Count exact first tokens on **all** matching
   U X M openings. The unrestricted literal control takes the most frequent
   training answer after the whole U X M, then any shorter qualifying U, then X
   M, then M among eligible Xs. Break ties by first occurrence. This can write
   words outside the exchange set. Compare with dropping U, dropping X or both,
   limiting the direct vote to eligible alternatives and falling back to shared
   Tatoeba slots, or using partner votes alone. The primary change `use` keeps
   every direct match through the U stage. Only where none exists and the
   strongest Joint partner has at least two books does that partner displace the
   ordinary suffix answer.
3. Report paired changes, documents helped and harmed, the first invocation per
   document, availability of direct matches, and the diagnostic subset where the
   answer is one of X's eligible partners. Of these, report answers absent at
   the complete U X M Y or even X M Y in all retained books. The diagnostics use
   the reference after generation. All forecasts carry their actual evidence
   counts and the reference text stays local.
