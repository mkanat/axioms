# Does the exchange preserve a Meaning?

The [paper](../../../../symbols.md#a-recursive-process-for-learning) suggests
using Mobility to discover Meaning and then using Meaning to discover Mobility.
A paragraph and a short description can be about the same thing without
containing any interchangeable expressions. This check asks about the
relationship between **complete proposed expressions** from
[the description experiment](../). We will evaluate an exchange using evidence
that was absent from the aligned texts. The writing experiment separately asks
whether the exchange helps place another word.

This plan follows reading the source schema and earlier repository experiments
with English Wiktionary and blind readings. No dictionary result or reading for
these proposals has been consulted. Use the agreed training ledger only. The
check sees neither development nor test prose or link labels. Record the
selection, all rival choices and the packets for readers before consulting
external evidence. Keep both kinds of evidence out of discovery and writing.

## What gets compared

One row in the ledger specifies a paragraph Collection X, a short description
Collection Y and between one and three words on each side. Record the number of
distinct qualifying articles, origins and placements. Record separately the
total article counts of X and Y in their respective roles. Only recurring
proposals, supported by at least two articles, enter the ledger. Chosen pairs
keep their first pass number. Count every eligible chosen pair once.

Our **strict** screen requires at least four letters in each expression. Fold
case and ignore internal spaces. No three consecutive letters may be shared
anywhere. A strict spelling is still compatible with a shared origin or a common
artifact.

1. **Another observed target for the same X.** For each chosen X,Y look for an
   unchosen X,Z of the same target width and same strict status. Require Y and Z
   to have no complete word in common. The smaller count of qualifying articles
   must be at least half the larger. The smaller total target article count must
   be at least a quarter of the larger. Prefer rivals with at least as many
   qualifying articles as the chosen pair, then the smallest absolute difference
   in these counts, smallest absolute difference in total target articles, most
   origins and most placements. Break final ties by a fixed SHA-256 order. Keep
   this one comparison even if a later disjointness check prevents using it.
   Inspect rivals with equal or greater support and exact ties in support
   separately. Count how often even a weaker rival was unavailable. These rival
   tests concern choices between actual alternatives.
2. **Exchange two targets.** Match two strict chosen pairs X,Y and R,Z within
   the same pass, source and target widths, and powers-of-two bands for the
   qualifying article count and both total article counts. Require four disjoint
   expressions with no whole word shared across them and require both crossed
   pairs X,Z and R,Y to pass the same strict spelling screen. Reject crossings
   that are themselves chosen in either directed source role at issue. Pair
   greedily in fixed SHA-256 order. Settle competition for the same word in this
   order, forbidding reuse of any word across accepted groups. Compare the two
   assignments of these **same four** expressions. This preserves both
   inventories and their frequencies exactly, including rare names. Crossed
   edges can lack even two qualifying articles. Report separately when they are
   present. This comparison can be much easier than the first one.
3. **Dependence and sampling.** Analyze the first comparison both with all its
   repeated endpoints and with a disjoint subset. In the latter, start with
   strict proposals in SHA-256 order and use no word twice. For the reading
   study take up to 128 disjoint strict rival comparisons. Give up to half the
   places to pass 1 and half to later passes, then fill vacancies from the
   remaining comparisons. Draw up to 64 exchange groups the same way, removing
   any with a word already used in a rival reading. Preserve and report
   shortfalls. An expression may contain a repeated word. No other expression in
   a reading group or in a separate reading may use that word.

## Independent lexical evidence

Read the [English Wiktionary inventory](../../../corpus/entries/README.md) once
the choices are fixed. Require empty source markers on entries and on any
reported relation. Fold case before comparing a **whole** spelling. Permit
differences in whitespace. Check each direction. The primary dictionary
indicator is at least one of

- a sense-level synonym or near-synonym reported in either direction
- a mention of all tokens of one expression in order and adjacent within a
  single English gloss for the other expression. Require at least four letters
  in the mentioned expression. Use the corpus tokenizer and preserve punctuation
  positions.

Record mentions, mutual mentions, synonymy and entry coverage separately, plus
the narrower case-sensitive versions. Report explicit antonyms, variants,
broader or narrower terms and other typed links separately. These categories can
overlap. Check matches for which **all** expressions have an entry. The primary
dictionary comparison uses the disjoint strict observed rivals. Show wins,
losses, ties, denominators, literal spelling overlap and passes.

A dictionary witness can concern another sense. A frequent word can occur in
many unrelated glosses. The balanced exchange and exact-case checks address part
of this concern. Silence from the dictionary is often a coverage issue. There is
no negative label merely from absence.

## Blind reading

Give a [fixed rubric](rubric.md) to agents that have no conversation history
from this study. Ask about the two isolated expressions as complete phrases.
Keep both assignments of each group. Split assignments randomly by an
independent fixed hash into different packets. Each reader sees one packet, with
each expression occurring at most once. Give each item to two such readers, with
independently scrambled orders. Only a coded item number and two expressions
accompany the rubric. Readers may use their own knowledge of English. No
external sources, support counts, article text, alternative assignments, program
names or dictionary data are supplied.

The primary reading comparison uses the strict observed rivals. A pair counts as
close if **both** readers give one of S, N or L. Also show the stringent both-S
count, all category counts, disagreement, uncertainty, assignment wins and
losses and results by pass. Uncertainties and disagreements stay in the
denominator. Readers belong to the same model family. Treat the results as
reproducible observations of those judgments, with no claim of statistical
independence, human consensus or a specific sense in the original passage. Any
further test of a specific use needs its own protocol.
