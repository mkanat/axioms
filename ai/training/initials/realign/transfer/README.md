# Writing the name in the other order

**Reversing a known name recovered 2,219 additional exact pairs on 740,828 open
prefixes.** Prior evidence for the opening mattered. With no previous occurrence
of the opening, the change gained 2,802 pairs. When the opening had appeared at
least twice, it lost 903.

For example, an article gave the writer this prefix ending in a short spelling
and a parenthesis.

```text
WAGBI (
```

In the other half of the articles the writer found the short spelling
_following_ a long name. It continued with

```text
Wildfowlers Association of Great Britain and Ireland )
```

The whole continuation matched. Both `of` and `and` belong in the name although
neither supplies a letter. The previous pair writer proposed `2007 )`. See the
[source article](https://en.wikipedia.org/?curid=13036399) and
[query article](https://en.wikipedia.org/?curid=4100225). Examples are tokenized
excerpts from the 1 November 2023
[English Wikipedia snapshot](../../../corpus/articles/README.md). The
[coordinates](check.txt) locate the observed versions.

In the terms of [Similarity from Symbols](../../../../symbols.md), the **Mass**
of the short spelling links a set of positions in the longer **Collection**. A
possible shared **Meaning** suggests trying the name in the position on the
other side of the mark. The observed **Mobility** of the short spelling helps
show where this attempt competes with better evidence.

## Design

The [first experiment](../README.md) inspected a small number of such
substitutions after scoring. We [specified this comparison](plan.md) before
scoring the two directions below. This uses **previously studied text** and
checks the finding at a larger scale. Neither direction sees the other's
articles when learning its positions, marks, literal responses and names. The
directions exchange roles, and related or repeated passages can cross pages.

Start with the 40,287,470 opening parentheses in the original training articles.
Keep every opening immediately preceded by a token `S` of two through seven
ASCII capitals. This gives 740,828 opportunities. Ignore everything after the
opening, including whether an expansion or a closing mark follows.

1. Rebuild the [original writers](columns/README.md) using just the source half.
   **Literal** takes the longest repeated ending of up to three tokens, falling
   back to the last eight signs. **Prefer** can also project initials from the
   opening. The primary comparison is to Prefer on the very next two tokens.
2. In source passages ending `L ( S )`, take the nearest legal initials reading
   (**near**) and keep the **whole** span `L` between the first and last
   contributing words. [Count](build.py) occurrences and choose the most
   frequent exact name for each `S`, resolving ties in spelling order.
3. Use that name followed by `)` only if the source has no occurrence of
   `S ( P )` with **any** 2–10 tokens inside and no nested parentheses. Keep the
   previous answer everywhere else. Supply only the leading two tokens for the
   pair comparison. Score the full expansion separately.

The 28,101 extensions gave **2,383 exact full names followed by the closing
mark**, with 2,081 distinct name and abbreviation pairs. Successful names had
3–10 tokens. Ignoring case in the name gives 2,642. The result is narrow. Nearly
three quarters of the extensions went to places where the author wrote no
expansion satisfying these letter rules. Even among the 7,449 eligible author
expansions here, exact recovery was 32.0%. The task requires previously attested
names and cannot establish that a new one can be invented.

## Prior evidence changes the result

Only four of the 28,101 substitutions kept the original pair. The first two rows
below partition all prefixes, including the 712,727 with no change attempted.
The next three partition just the substitutions by counts of `S (` in the
source, including incomplete and one-token parentheticals.

| Source or prior uses | Prefixes | Prefer hits | After near | Gained |  Lost |    Net |
| -------------------- | -------: | ----------: | ---------: | -----: | ----: | -----: |
| 01 writes on 23      |  370,849 |      54,811 |     55,944 |  1,684 |   551 | +1,133 |
| 23 writes on 01      |  369,979 |      55,067 |     56,153 |  1,622 |   536 | +1,086 |
| No prior opening     |   20,644 |          48 |      2,850 |  2,850 |    48 | +2,802 |
| One                  |    4,160 |          13 |        333 |    333 |    13 |   +320 |
| At least two         |    3,297 |       1,026 |        123 |    123 | 1,026 |   −903 |

Across all prefixes the first-token score rose from 129,417 to 131,953 (3,892
gains, 1,356 losses). Pairs rose from 109,878 to 112,097. Prefer and Literal
made identical predictions on all 28,101 near substitutions. Their equal net
gains therefore describe the same changes. Only 36 of 740,828 original responses
were blank.

With no prior opening, we also checked for both the abbreviation and complete
proposed name earlier in the **target** article, ignoring case. When neither had
appeared, near recovered 2,307 pairs where Prefer got 32, out of 13,907
attempts. Taking only the first applicable use of each spelling per direction
across all counts gave 2,400 vs 223 on 16,666 trials. Removing any one short
spelling from all substitutions left a net gain from 2,206 to 2,311.
[Page and spelling balances](clusters.txt) include ties.

A failure helps interpret this. On
[page 4087133](https://en.wikipedia.org/?curid=4087133), `JAH (` continued with
`disambiguation )`. Three prior occurrences of the opening were available. The
original pair was right. The reverse writer proposed
`Journal of African History` from
[another page](https://en.wikipedia.org/?curid=12746779). Familiar initials can
introduce an unrelated clarification. The table suggests trying reversal where
the previous writer lacks a repeated literal opening. That suggestion comes from
these same scores.

## What the positions add

The following alternatives use the same direct-phrase exclusion. The last column
gives the change against Prefer on all 740,828 openings.

| Source of proposed name                        | Attempts | Whole hits | Pair hits | Net pairs |
| ---------------------------------------------- | -------: | ---------: | --------: | --------: |
| Near                                           |   28,101 |      2,383 |   112,097 |    +2,219 |
| Near, one vote per article                     |   28,101 |      2,381 |   112,102 |    +2,224 |
| Cross                                          |   28,101 |      2,401 |   112,125 |    +2,247 |
| Avoid `of`                                     |   28,101 |      2,392 |   112,113 |    +2,235 |
| Avoid commonly omitted words                   |   28,100 |      2,401 |   112,125 |    +2,247 |
| Avoid only lowercase marked words              |   28,101 |      2,402 |   112,126 |    +2,248 |
| Clip a legal name to one word per letter       |   28,101 |      1,362 |   110,569 |      +691 |
| That many previous words regardless of letters |   37,949 |      1,465 |   110,109 |      +231 |
| Rotate names within initial and length         |   28,101 |          0 |   109,046 |      −832 |

On the same 28,101 attempts, taking preceding words regardless of letters gave
1,737 correct pairs and 1,336 whole names. Near gave 3,306 pairs and 2,383 whole
names. The 9,848 additional attempts allowed by ignoring the letters cost a
further 419 pairs relative to Prefer.

Clipping changed 11,123 pair responses relative to near, gaining 28 and losing
1,556. Among 2,955 author expansions with extra words, clipping gave 50 correct
pairs and near gave 1,437. Rotation kept the identical name on 58 attempts.
These checks favor using the complete span and its particular link to `S`.

**Cross** resolves ambiguous source occurrences from the other quarter in the
same source half. It corrected 29 pairs and spoiled one relative to near. Of the
18 additional whole hits, one is
[page 8475537](https://en.wikipedia.org/?curid=8475537). For `ANZTLA (` the
nearest name began at `and`. Cross instead gave
`Australian and New Zealand Theological Library Association )`, matching the
author. The [source](https://en.wikipedia.org/?curid=66256642) supplied the name
in the opposite order. Avoiding commonly omitted words did just as well overall
as cross, with one pair gained and one lost in direct comparison. The large
benefit here comes from moving a known name to another position. Evidence for
the more elaborate reassignment is much smaller.

## Checks and replay

[All counts](counts.tsv) retain separate heads for Literal (`z`, `pair`) and
Prefer (`vote_z`, `vote_pair`). `complete` and `folded` are the same whole-name
tally repeated alongside each head. `gain` and `loss` compare with the
corresponding parent writer. `won` and `lost` compare with near.
[Independent checks](check.py) rederived all leading **near** names for the
16,666 source and short-spelling combinations, verified 16,834 distinct source
links used by the five assignment rules, and scored every target of those rules
in the original paragraphs. [Their output](check.txt) includes all direct paired
cross comparisons and example locations.

The initial scoring attempt stopped at a schema check because the page ID and
the vote-by-page method were both headed `page`. Renaming the ID field `page_id`
and checking uniqueness fixed this before any scores were produced. All 740,828
decision rows compared byte for byte. Their SHA-256 digest excluding the header
is `526b95d79568768932b7797c2049bf70833e98ded59962f1856b367911859f70`.

After the [main replay](../replay.sh), run
`bash ai/training/initials/realign/transfer/replay.sh` at repository root. This
rebuilds both source writers, the names, the [sealed responses](choices.sha256)
and all aggregate results. The [column checks](columns/README.md) give
additional independent comparisons against the original writer.
