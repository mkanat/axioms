# Does matching the other positions help identify a referent?

An earlier `Ohio` influenced the continuation partly because a comma lined up
beside it. That [single-position change](../sensitivity/README.md) shows
dependence on a symbol's location. Does such agreement also help pick out **what
the symbol represents**? The
[paper](../../../../../symbols.md#a-recursive-process-for-learning) proposes
using observed Mobility to learn about Meaning.

## Hold the Mass fixed

Use every [active tie](../README.md). Each gives a visible interval J and many
possible training intervals J′. Their matched ends and the suffix used by the
literal writer have already been removed. Pick an alphabetic Mass at position i
in J. Every position j in any retained J′ with **exactly the same spelling after
case folding** is a candidate. This merges capitalized names with words such as
`twitch` that can have another use. Keep the first site for each physical
training position. Include lower-ranked proposals as well as the tied leaders.
Repeat for every alphabetic position.

Set i and j to zero and count equal spellings at every **other** signed position
h available on both sides. Favor the candidate with the highest count. Compare
with replacing h by −h in J′. Separately count shared Masses with multiplicity
while ignoring every position. The required occurrence itself contributes
nothing to these three scores. Use the earliest contributor when several share a
maximum.

For example, consider these invented intervals and the two occurrences of a
written `B` offered for the middle of the first row.

```text
                 −1   0  +1
observed          A   B   C
first donor       C   B   A
second donor      A   B   C
```

Both donors match the same Masses. The centered score gives the second donor two
additional matches to the first donor's zero. Reversal gives the opposite
choice. What the selected B refers to is a separate observation.

## Two ways to evaluate

Only after [all position scores](align.cpp) have been recorded do we inspect
[editorial links](../../../../corpus/links/README.md). Require a label beginning
at the given position and entirely inside its interval.

1. **Coverage.** How often does the top-scoring candidate already have the
   required label? How often does its destination agree with the author's? A
   missing label makes that comparison unavailable.
2. **Choice among labeled occurrences.** Restrict the fixed ranking to
   candidates with the specified labels, still choosing by the same text scores.
   This gives a multiple-choice task. The main comparison uses complete
   one-token labels on both sides. Require a confirmed author page, at least two
   different training destination keys across at least two training articles,
   and take the first such opportunity per author position. There is no
   requirement that the correct destination occur among the alternatives.

The broader checks include equal displays of several tokens or any labels
starting with the same word. A long name introduces an important control. After
matching the first word, the remainder of that name can itself supply agreement.
Check also the positions more than one away and the cases where no available
label has the same display.

The [shorter-return comparison](../../../returns/shorter/links.md) checks
whether a change in the width of a returning Collection predicts where a later
reference will occur. Here we compare possible referents **inside** earlier
intervals in different articles before any return. Neither study uses link
destinations to train the writer.

## Limits

Links are sparse and selective. The extraction loses many repeated displays. An
author target is confirmed when its title resolves to exactly one page in the
source. A donor key equal to that key then refers to the same page. Other keys
can include titles without a confirmed page. Different pages can name related
subjects or point to the same one through a redirect. Two identical keys can
also refer to different parts of the same page. Agreement is evidence about
editorial choices. It does not establish a common Meaning for every occurrence
or decide which word to write next.

The [converse comparison](placement/README.md) asks whether an article using the
same reference was also more likely to propose a correct next word.

See the [plan](plan.md). For reproduction use the
[dependency update and independent parser check](dependency.md) with the
[original scoring guide](reproduce.md). The earlier shared parser revision is
unavailable. The update records the one used for the measurements.
