# Choosing and finishing a Collection

Freeze this protocol, the code and the development results before preparing any
test prompts. See [Similarity from Symbols](../../symbols.md), especially
**Analyzing a Sentence as Collections**, **Changing the Origin** and **Using
Sentence Matrixes to Construct Sentences**.

A string of Masses occupying a recurrent position might function as a single
reference. The reference may start before the word we are reading, and its last
word may still be ahead. Test three questions.

1. With all the words in view, where does that Collection begin and end?
2. With only a prefix, how much of that Collection is missing, and what should
   we write?
3. Once we have proposed the missing words, can other uses of the resulting
   Collection tell us what comes next?

An editor's hyperlink supplies one external choice of extent. Editors can link a
narrower or broader concept than a reader would choose. Neither an unlinked word
nor an excluded link is a negative example. We infer no identity from a
destination, and use no titles, destinations or links to propose anything. We
retain multiplicities and the sources of observed positions. The finite widths,
tie rules and comparisons below are experimental choices building on the paper.

## Material and separation

- Observe only
  [2023 Wikipedia training paragraphs](../corpus/articles/README.md). A page
  boundary marks the article Start. A row boundary delimits one paragraph. Page
  boundaries group repeated observations. Page rank means article order in the
  source. Page IDs serve only to check for overlap and trace provenance. Keep
  case for controls, fold it for literal equality. End is a separate position.
  Never join paragraphs.
- Reuse the [opening procedure](../boundaries/README.md) on every sixteenth
  training introduction. In article columns 2–4, rank pivots by number of
  distinct immediate left neighbors minus number of distinct immediate right
  neighbors. Take four. Skip the modal first word if another follows. In each
  training introduction take the next one to eight tokens before the first of
  those pivots. A pivot must follow at least one word. Call that interval an
  opening.
- Apply the same deterministic sampling rule to development and test in the
  [separate 2026 source](../corpus/links/README.md). Keep a paragraph if the
  first SHA-256 byte of `mentions/{row}` is divisible by 16. Row numbers start
  at zero. Retain every occurrence. Pass only the sampled text and case to the
  predictors. Hash the test decisions before using references or repetition
  flags.
- The counting pass batches all spans for efficiency. Only training occurrences
  can support an answer. At a writing cut, consult only suffixes ending at or
  before the visible token. The full spelling of an unseen word gets its own ID.
  Future and repeated prompts cannot add evidence. Verify with changed futures,
  independent posting lookups, a separate replay of ballots and a page-ID
  disjointness check.
- Score every extracted reference with any alphabetic token. Choose one
  alphabetic anchor per reference by the lowest SHA-256 of
  `interior/{row}/{position}`. Do this after predicting at every eligible
  position. Also score cuts after the first or last token of a reference if that
  very token is alphabetic. The writer never receives these roles.
- Report the complete set and the effect of removing whole paragraphs repeated
  in either training release or in development when scoring test. For reading,
  the **clear** panel also rejects any training match to a nine-token window
  covering the anchor, or the entire paragraph if shorter. For writing, **fresh
  prefix** excludes whole-row repeats and any match to the last nine visible
  tokens. The stronger clear criterion can mechanically eliminate long
  continuations copied from training. Show it separately.
- Keep one-word labels, longer labels, anchors strictly inside, all-lowercase
  and all-initial-capital labels separate. Among clear longer labels report
  previously observed whole spellings, unseen combinations of observed words,
  presence of an unseen word, and over eight tokens. Keep over-length references
  as misses for exact two-edge agreement.

## Reading both ways

For each anchor take the longest admitted span of at most eight tokens
containing it. Ties prefer the earliest left edge. Default to the anchor alone.
Except for the raw longest recurrence and case-run controls, require alphabetic
endpoints for text recurrence.

- **Shared** requires the entire candidate as a prefix of an opening and as a
  suffix of an opening. These can be different witnesses. **Lead** requires one
  complete opening. Compare either edge alone, any prefix of any article from
  the same start (**Raw**), and the openings obtained by rotating accepted
  widths by one article among accepted openings, skipping those that no longer
  fit. Include both complete and prefix versions of that rotation.
- **Capital** requires every token to begin in uppercase. **SharedCase**,
  **LeadCase** and **RawCase** take the longer of the corresponding proposal and
  Capital. Ties retain Capital. **Fuse** uses just opening prefixes in this
  comparison. **Mixed** prefers a multiple-token Lead, then a multiple-token
  Capital, then Move.
- Compare singleton, any literal recurrence, alphabetic endpoints, recurrence on
  two pages, then also requiring each immediate flank to vary. A stronger test
  requires the full span on two pages and its count to reach a quarter of the
  smaller side's frequency at every binary split. Vary that fraction to one half
  and one tenth. **Move** adds flank variation to the quarter rule. **Pairs**
  instead tests each adjacent pair independently at one quarter. **Join** admits
  any split whose two parts recursively pass and whose union passes the two-page
  and quarter requirements. Single tokens start the recursion.
- **Across** joins two fragments on one interior word. The left fragment must
  start at least two longer openings and the right must end at least two longer
  openings. **Glue** bridges capital runs using alphabetic lowercase words of at
  most three letters each. **Internal** allows an alphabetic gap that occurs
  strictly within openings twice. **Inside** also requires this to exceed its
  number of uses at either edge combined. **Guide** takes the longer of Inside
  and the prefix proposal, retaining Inside at a tie.

Primary contrasts chosen on development are **SharedCase against Capital and
RawCase** for exact joint edges over all eligible links, and **Lead against
rotated widths** for the contribution of marking a closing position. Report left
and right separately, paired gains and losses, and numbers of pages improving
and worsening after netting changes on that page. The other rules and panels
diagnose the results.

For the clear panel, pair a singleton with a longer label centered on the
identical case-sensitive anchor on another page. Select once per anchor
spelling, first by the lowest hash of the longer label's start position under
the same interior key, then the single word. Repeat with identical Capital
decisions. Separately take one linked occurrence per distinct two- through
eight-token exact spelling and copy its hypothetical extent and relative anchor
to an identical sequence on a different page with no extracted link touching it.
Use the same hash ordering on each side. Report both judgments and the number of
pairs where both agree. The second judgment tests transfer of a proposed
boundary. Its correctness as a reference remains unknown.

## Writing from the left

At every alphabetic cut, choose the longest visible suffix D of one to eight
tokens observed on at least three training pages. Abstain when none exists. In
article order select the midpoint page of each of up to 64 equal intervals of
its supporting pages. Use the first occurrence on each selected page. For each
training witness, record its first seven following tokens, the longest complete
opening found anywhere around the aligned word by Lead, and its Capital run. End
pads the remaining positions. Votes use plurality, with earliest training
occurrence breaking ties.

**Direct** chooses the next token, retains only agreeing witnesses and repeats
up to six tokens or End. **Whole** chooses the most frequent entire six-token
continuation. For **Lead**, take the longest alphabetic-starting suffix X within
D that starts an opening, defaulting to the last token. Keep witnesses whose
inferred interval starts at the same relative position. Let them propose the
sequence Y between the visible word and their inferred right edge, including the
empty sequence. A singleton or failure to find a longer opening gives the empty
sequence. Require two votes for the winner and real tokens through its end. On
failure use Direct and guess zero remaining words. With agreement, continue
Direct among the agreeing witnesses. **Words** instead keeps all D witnesses
matching the proposed words, even with different boundaries.

Compare assuming the visible word starts the Collection, allowing all inferred
starts, using capitalization on both sides, and cyclically giving each witness
the following witness's boundaries within its pool. Also test requiring a
multiple-token training Collection and its rotated control. These restrictions
can affect both stop decisions and later words.

Primary comparisons are **Lead against Direct** for exact next token across all
cuts and separately after the first token of a multiple-token reference. Count
abstentions as misses. Report exact three and six tokens where that many real
tokens remain, and exact through six or the first End. Score right length, exact
remaining words including length, and joint extent at random and first linked
positions. An always-stop decision and a fixed one-token extension with Direct's
next word are additional controls. Report paired margins for next token and
first three, with page signs for next token.

For longer references with donors, also separate random anchors by whether X
recovered the left edge. Each comparison reuses the original answers and has
access to the same visible words. These conditional groups are diagnostics.

## Changing origin again

When Lead proposes one to five words, look for more positions after XY. Exclude
all earlier donor pages of D. Keep first uses on up to 64 fresh pages ordered by
a fixed permutation of page rank, multiplication by 2654435761 modulo two to the
power 32. Retain 128 before exclusions to guarantee this sample. Use the same
column rule within that pool, breaking ties by source order. A missing pool
abstains.

Primary contrasts count correct Y **and** the next token, including End.

- With at least two new XY witnesses, compare **XY against just its last word**,
  using equal numbers of fresh pages.
- Where X is shorter than D and there are at least two new D followed by Y
  witnesses, compare **XY against D followed by Y**, also at equal page counts.

Keep incorrect proposed Y sequences in these denominators. Also measure through
three real further tokens when they fit the six-token horizon. Show earlier
choices on the same prompts. Show a separate diagnostic restricted to references
whose entire extent and ending the proposal actually recovered. These
restrictions on the evaluation set give no extra information to the writer.

Among proposals that shorten D to X and have at least two fresh XY witnesses,
check whether a correct continuation can be a new construction. Require a real
next token. When the proposed length is k, seek the visible D plus the next k+1
actual tokens in training. If this exceeds nine tokens, an absent final
nine-token window still certifies novelty. Keep uncertain cases out of this
diagnostic. Report the subset starting at a link separately. Also report cases
with an alphabetic next token and count distinct joined spellings, proposed
Collections and following tokens among successful new joins. The literal D
witnesses cannot recover this particular join.

All evidence is from one genre across snapshots. Repetitions, shared subjects
and different editorial conventions can affect even the clear sets. Report
counts and paired changes descriptively. The tests concern the usefulness of a
proposed Collection as an origin. They cannot establish that two complete
phrases have the same Meaning.

Select examples from clear references by the lowest anchor hash per stated
outcome. The novel continuation example uses a clear alphabetic first token, an
alphabetic word following the proposed extension and an exact new join. These
examples illustrate behavior and give no estimate of error rates.
