# Can changing the origin tell us what comes back?

In [one opening](examples.md), the last seven positions suggest continuing
`points clear of` with `second-placed team wales who qualified for`. The new
article mentions Scotland where the training paragraph mentions Wales. A
different article, sharing only a shorter ending, puts the Netherlands in both
places. We wrote `second-placed team scotland who qualified for`. That exact
continuation was absent from the training corpus.

The difficult part is deciding **when** this is justified. A second article
might name Wales regardless of the earlier position. Or the first name could
vary freely but be almost incidental to the second. For instance, an article can
list a series of distinct military attachments in identical positions.
[The third example](examples.md#when-the-same-position-should-contain-something-new)
shows why our writer can be confidently wrong.

## What the writer learns

Start with [the paper](../../../../symbols.md) on position, Mobility,
Collections and changes of origin. Each training paragraph supplies one ordered
set of positions, including punctuation. The writer can cross a sentence
boundary. Case-folded spelling supplies Mass. Matching the Masses on either side
of a Collection suggests positions that could be filled similarly. Finding a
different Collection in the same **two** places tests that suggestion.

```text
opening       A X B     ...      C | D X E
donor         A Y B     ...      C | D Y E
other page    A Z B     ...      U | D Z E
```

C is the longest ending found anywhere in training, W its width. U is the last
three positions. The vertical line separates what we can see from what we
propose to write. X, Y and Z are Collections one to five positions wide,
satisfying the [original spelling conditions](../plan.md). D has h positions.
The proposed X begins h positions from the cut. Its first Mass would be at
`h + 1` relative to the last visible Mass. If X is wider than Y by two, every
following position in E also moves two to the right.

Literal **One** writes the most frequent complete continuation from C, up to six
positions or End. **Three** uses the longest ending on at least three training
articles, of width T. An unrestricted return allows positions of X to replace
the second Y before choosing a continuation. The
[previous writer](../support/plan.md) accepts the winning return if there is
variation at both places or sufficiently complete alignment around the earlier
position. Otherwise it keeps literal One. We preserve every acceptance. When
support declines, try two further decisions in order.

1. **Confirm the return.** Require an outside recurrence of some other Z after
   the same D. For evidence about Z, discard every article containing C. Check
   agreement beyond the return and whether Y tends to stay fixed. Also count
   **from the earlier position**. Of all the articles offering the earlier
   placement and D, how many actually put their own Z here? These counts can
   establish a return even with little agreement after Z.
2. **Offer another placement.** At a strictly shorter T, search again for both X
   and h. At least two outside articles with different Zs must agree on the
   placement and the whole reply after substitution. Their side must beat even
   the strongest literal Three count. Dropping more than one position requires
   the longer and shorter origins to agree on D and X to lie entirely before C.

The [frozen choices](freeze.md) give the exact conditions. They were informed by
development. The [searches](method.md) retain the actual witnesses, every
declined proposal and independent counts of observed opportunities. The
[worked examples](examples.md) give the full prompts and sources.

## Try the writer

For a
[self-contained demonstration](reproduce.md#a-self-contained-demonstration) with
invented training documents, run

```bash
python3 -m ai.training.prose.returns.shorter.garden --trace
```

Only the two names following `everyone thanked` in two short articles change
between runs. When both return the earlier Collection from their own article the
writer places two previously unseen words and then aligns the remaining words
again. The demonstration is independent of the corpus study.

## How to verify the experiment

See the [frozen comparisons](freeze.md), [repeated writing](continue.md),
[link outcomes](links.md), [data and table guide](tables.md) and
[reproduction commands](reproduce.md). The [reserved results](results.md) show
where this worked. The new choices gained 739 exact sixes. Repeating the same
decision every six positions lost 237 exact replies at twenty-four. Requiring
agreement beyond the returned expression reduced that loss and gave a net gain
of 240 at twelve.
