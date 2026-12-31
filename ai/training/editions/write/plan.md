# Can one way of saying something help us finish another?

This is a test of the [paper's](../../../symbols.md) proposal that a supplied
Meaning relationship can give us new Mobility information, which may in turn
suggest other relationships. One edition supplies a whole numbered passage.
Another supplies an opening. The task is to write the rest in that second
edition. The writer receives the complete source in addition to the opening.
There are no answer choices, target length, book name or verse number.

The [earlier restatement study](../../linked/continuation/README.md) discovered
exchanges without seeing which English utterances went together. Here we supply
the correspondence between two English renderings of a **whole** passage in
training. Can a series of changes of origin teach us which smaller parts go
together? Will changing more than one such part preserve what is being said?

## Scope fixed before the held-out run

Use the
[six English editions and common book split](../../corpus/editions/README.md).
One writer gets exactly two of the renderings of 22,875 earlier passages. We run
each ordered pair separately. In particular, no writer pools all six texts or
receives a third wording at the same test position. The pairings are initial
hypotheses of similar Meaning, including some very free translations. These
books contain closely related renderings and parallel retellings. Repeated
positions, passages, pairs of editions and books are dependent.

Use the existing tokens including punctuation, with case folded. In a separate
repeat remove all but tokens beginning in a letter or number from the outset,
including in training. End is distinct from the final mark in the text.

For every nonempty opening of each target row, including a request after its
last word, pass just the source and that opening to the writers. Require up to
six more positions or an earlier End. When the opening has exactly six positions
we also let them run to End. We count full endings there on rows with six or
more real tokens remaining. For a separate test give no target words at all and
start at the beginning. Only the selected target training edition specifies how
to say it. Record both exact whole rewrites and agreement after the first six
positions of such a rewrite, alongside the result given the actual first six.

Use [these procedures](procedure.md) and [code](experiment.cpp). The writing
rules and numerical choices here extend the paper's alignments. We looked at
development results during design. We have not read test predictions or the
contents of the fresh probe set at the time of freezing these rules. Other
experiments can use the same split.

### Main comparison

**How often do we recover the next six real positions exactly if we keep
changing the wording, compared with stopping after one change?** The main
writers are Strong and Limited. Both choose exactly the same first change.
Limited finishes it and copies the rest of its source. A change crossing the cut
can supply just its final words. Count exact agreement including punctuation,
with an early End or an abstention counted as a miss. Sum over **all** cuts with
six positions available across all 30 directions, weighting each such cut
equally. Report gains, losses and the number of directions with either net sign.
Report one cut per verse separately at six positions, with no conditioning on
what the writer proposed.

Other checks isolate distinct parts of the procedure.

- Align the opening and just copy, use the target on its own, use independent
  observations from each edition or apply single-word exchanges.
- Start from the paired passages with only literal Masses as anchors. Then
  realign once, then twice, on a proposed correspondence inside an unresolved
  interval. Apply the realignment in training alone and for placing the supplied
  prefix alone.
- After the first decision, use the previous words of the source instead of the
  writer's own new words as origins. Also hold both and use only the original
  throughout. These separate strategies can disagree even when they apply the
  same number of substitutions.
- Compare requiring two votes for a whole exchange with admitting a singleton,
  and choosing the first maximum with requiring a unique maximum.

Report next positions including End, next lexical words when that is what
actually follows, first two and three real tokens, and complete endings. Also
report the number of predicted Ends at the first position.

### Does anyone have to write a new word?

Report exact sixes both on the whole set and on the following subsets. A lexical
token begins with a letter or number. A new lexical Mass occurs neither in the
complete source nor in the visible target. Count distinct spellings. A different
inflection can qualify.

1. At most half the lexical **occurrences** of the target have a spelling in the
   source.
2. No version of the passage shares eight consecutive alphabetic words, ignoring
   other tokens, with any training version. A shorter passage must avoid a whole
   match. For test, also remove overlaps with development. Call this set clear.
   The screening is intentionally stronger than the input restriction of any
   individual writer.
3. The next six real positions require a new lexical Mass, or at least two
   distinct new lexical Masses.
4. The whole continuation of six positions is absent from any of the six
   training editions and from either part of the visible input.
5. **Hard** combines clear, at least two distinct new lexical Masses and an
   absent six-token target. Give the corresponding **proposed** subset, selected
   by what Strong actually writes. A proposal of End before position six cannot
   qualify for that second subset.

These screens can use the actual answer for scoring. No screen affects writing.
In the proposed subset other methods may have the opportunity to make an easier,
previously seen response.

### Two controls with the same opening

- Hold the source passage and target prefix **identical**. Compare all unordered
  pairs of other editions. Stop at their first divergence. Require a nonempty
  shared beginning and two different next lexical tokens. Can changing just
  which rendering we studied with the same source change the next word in the
  right direction both times?
- Keep both training editions fixed. Among target texts beginning with the same
  two tokens, sort by the hash of the row number with a fixed salt, pair
  consecutive rows without replacement, dropping any last unpaired one. Require
  two different source texts and different lexical tokens at position three.
  This guards against a reader inferring both answers from the opening alone. A
  development check found two identical source texts under different verse
  numbers. We exclude those after pairing.

Count distinct responses, two exact answers, the two answers reversed and both
six-token continuations exact where possible. Repeat requiring both next words
to be absent from the **union** of the visible texts, then also requiring clear
passages.

### Writing about the contemporary world

Four independent AI authors, with no access to methods or data, prepared 24 new
pairs each. They were asked for equivalent statements in an earlier formal style
and current English about [ordinary activities](probes/elm.tsv),
[dialogue](probes/ash.tsv), [instructions](probes/fir.tsv) and
[current events and inventions](probes/oak.tsv). Test all 96 in both directions.
Use American Standard to Berean Standard as the earlier-to-current direction and
the reverse for the other direction. This choice is ours. Start with no target
words, then six. Within one run the writer sees no other version of its source
than the specified opening. The reverse test runs in a separate process. We use
the authors' wording as one reference.

### Independent masked readings

Use [this rubric](rubric.md) and [this packet assignment](reading.py) on

1. 96 passages from American Standard to Berean Standard with a six-token
   supplied opening, clear texts of length at least 12 on both sides and
   differing source and target rows. Choose by hash of the row number.
2. The next 96 disjoint passages in that order where Strong supplies at least
   two new lexical Masses in the full continuation and its wording differs from
   Limited. This second selection deliberately depends on what Strong attempted.
3. Every new authored request above.

Read Strong, Limited, Align and the actual reference. Collapse identical answers
on the same request. Two separate fresh AI sessions score each display without
method names or labels distinguishing references. No packet contains the same
passage or authored pair twice, even across directions. Require both readers on
each bit. Report agreement on flow, same assertion and register, on both flow
and meaning, on all three, and on all three with at least two new lexical Masses
in the continuation. Readers share a model family. Two sessions agreed on all
three bits on all 24 examples in a development pilot. They may reproduce the
same errors.

## Evidence seen in design

On 2,097,115 six-real-position cases in development, Align gave 191,429, Limited
237,143 and Strong 254,162. Permitting a lone witness gave 224,800 overall but
10,129 on Hard against Strong's 9,044. Using the two rounds of inferred
alignments in training alone gave 254,267 overall. The final choice of Strong
keeps the same rule on both sides of the procedure. In the American Standard to
Berean Standard direction we observed gains from realigning in training and
little change when we used the previous words of the source instead of the
previous output. We have kept these comparisons separate.
