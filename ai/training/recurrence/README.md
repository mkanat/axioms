# Writing an opening phrase a second time

When can we write a phrase we have never seen in the training text? At the
beginning of a [test article](https://en.wikipedia.org/?curid=24585376), the
reader gets a name for free.

> The Institut du Bosphore is a think-tank … . The stated mission

We gave the writer **all 30 tokens**, including the omitted description. It
added **of the Institut du Bosphore is**. This was the author's exact
continuation. Neither the four-token opening nor the six-token continuation
occurred anywhere in 3.56 billion tokens of
[training articles](../corpus/articles/README.md) after folding case. The answer
used a relationship between two **positions in the same article** learned across
different articles.

Over all 2,774,261 openings with six further tokens, using that relationship
selectively raised exact agreement from **166,978 to 169,055** (6.019% to
6.094%). Matching the two ends of the intervening passage more closely raised it
to **172,067** (6.202%) in a follow-up. Those comparisons require three
supporting pages for the longest literal ending of the prompt. A
[stronger literal control](single/README.md) allows **one** very long match.
That change alone gives 196,881. Choosing between a continuous match and two
aligned ends, with a preference for a returning phrase, gives **200,425**
(7.224%). Here is how to [try the original writer](reproduce.md).

## What the writer found

We used the
[paper's alignment of Collections](../../symbols.md#alignment-of-collections).
For the Institut example the writer found two origins, `is a` just after the
opening Collection and `. the stated mission` at the right edge. The intervening
words and distance can vary. Each of the following training introductions starts
with Y. In each, the words immediately after the second origin begin `of Y is`.

| Y in the training article                                               | Positions in Y | Tokens up to the cut |
| ----------------------------------------------------------------------- | -------------: | -------------------: |
| [The Youth Challenge Program](https://en.wikipedia.org/?curid=16416239) |              4 |                   39 |
| [Liberation BC](https://en.wikipedia.org/?curid=16906897)               |              2 |                   47 |
| [Aging with Dignity](https://en.wikipedia.org/?curid=17425714)          |              3 |                   17 |
| [Mobilize.org](https://en.wikipedia.org/?curid=29551512)                |              3 |                   23 |
| [Voatz](https://en.wikipedia.org/?curid=61637258)                       |              1 |                   14 |

All eleven matching sites count. The other six have no such return. A vote on
literal continuations gives `of the team is " .`. Now hold the positions of the
repeated Collection fixed relative to its own beginning, and use the width of
the new article's opening X. The five rows jointly supply

```text
of    X[0]    X[1]       X[2]    X[3]        is
of    the     institut   du      bosphore    is
```

These positions are voted on **before** putting in the new name. The winning
form is supported by five sites despite the variation in individual words,
number of words and distance between occurrences. This example is unusual. Most
newly proposed combinations are wrong.

A [counterexample](https://en.wikipedia.org/?curid=6790280) starts with
`Highlands Ranch High School` and later says `it is part`. Seven training sites,
including [Oswego](https://en.wikipedia.org/?curid=5699953) and
[Wauconda](https://en.wikipedia.org/?curid=6427598), prompt the writer to add
**of Highlands Ranch Community Unit School**. The ordinary suffix gives the
correct **of the Douglas County School District**. A possible form of a name
tells us little about which district runs a particular school.

## How much evidence is there?

The source comprises the first paragraphs of 6,249,159 English Wikipedia
articles, with 310,334,614 positions. A paragraph can continue through periods.
The unit includes punctuation, folds case and has a separate End. The writer has
no titles, article bodies or answer list. The examples here restore
capitalization for display. Article links credit Wikipedia contributors under
the [corpus terms](../corpus/README.md) and identify pages that may have changed
since the 2023 snapshot.

Consider training introductions beginning with an alphabetic Mass used fewer
than 100,000 times. In 4,365,475 such rows there were 1,428,272 further
occurrences of their first Mass. Of these, 399,034 continued to match for at
least one more position, and 1,039,549 began at least 16 positions later. A row
can contribute several returns.
[Breakdown by position, spelling frequency and distance](results/survey.txt)

The [plan](plan.md) gives the exact choices of thresholds, ties, exposed
positions, supplementary comparisons and what was known at design time. The
figures below use **held-out** pages from an edition already used in other
experiments. See the [development counts](results/dev.txt) separately.

1. Try the first one to five Masses as X, with alphabetic edges and at least one
   alphabetic word observed fewer than 100,000 times. Count a previously unseen
   spelling as zero.
2. In training, align on B (the first two positions after X) and C (the last
   three before the cut). Keep every such pair with at least three pages and
   three distinct openings showing the opening again within the next six
   starting positions. This found **172,807** pairs and **32,216,268** matching
   sites. Only **1,741,380** showed such a return. Negative observations vote
   too.
3. Given a visible prefix, extend B and C inward, keeping them disjoint and
   retaining those support requirements. The [writer](write.cpp) chooses the
   width and two origins before voting. Each site votes for six positions or
   through an earlier End. Ties take the earliest corresponding site.
4. **Literal** retains every original word. **Move** lets a returning Collection
   change its width and spelling as in the table above. **Suffix** uses the
   [longest final Collection](suffix/README.md) seen in three training pages and
   takes the most common literal continuation. **Prefer** takes Move if the
   winner uses a return and has at least two votes. It uses Suffix everywhere
   else. A missing answer counts as a miss.

## What changed in open writing?

Every nonempty prefix on **63,625 pages** is a prompt, including the full row,
for which End is right. The writer never learns that an answer should stop
early. The next-position and full counts include End. Full requires exact
agreement through six or the earlier End. The two-, three- and six-token counts
require that many real tokens, including punctuation, with everything from the
cut through that position correct. No intermediate correction is supplied.

| Test, all prefixes                           |      Next |       Two |     Three |       Six |      Full |
| -------------------------------------------- | --------: | --------: | --------: | --------: | --------: |
| Available                                    | 3,154,827 | 3,027,590 | 2,963,994 | 2,774,261 | 3,154,827 |
| Suffix                                       | 1,050,895 |   501,735 |   333,227 |   166,978 |   311,751 |
| Prefer                                       | 1,052,444 |   504,011 |   335,613 |   169,055 |   314,107 |
| Prefer with the larger voting share required | 1,052,521 |   504,089 |   335,705 |   169,152 |   314,253 |
| Suffix by column                             | 1,222,759 |   586,467 |   368,672 |   162,209 |   289,953 |
| Prefer's switches, both by column            | 1,223,738 |   588,037 |   370,497 |   164,248 |   292,273 |

Choosing the **next Mass** by column works much better for one position. After
each choice keep only those observations with that Mass in the chosen position.
Choosing a **whole Collection** instead works better for the full six. It can
keep a less common first word when the more frequent word leads to many mutually
different continuations. [All choices](results/broad-test.txt)

Among the 17,282 changed replies with six tokens available, Prefer fixed 2,413
and spoiled 336. On a per-page count, 790 pages gained more than they lost and
180 lost more than they gained. Excluding entire introductions duplicated in
training or sharing 32 consecutive tokens with a training paragraph left **2,089
gains and 235 losses**. Several prompts can concern the same return, and groups
of articles can share a formula.

| Which six-token opportunities?                    |   Count | Suffix | Prefer |
| ------------------------------------------------- | ------: | -----: | -----: |
| A qualifying B and C                              | 231,001 | 22,500 | 24,577 |
| Prefer chose Move                                 |  17,462 |    476 |  2,553 |
| As above, whole X of at least two tokens fits     |   8,233 |    183 |    753 |
| First choice of Move per predicted site and width |  10,562 |    293 |    861 |
| First choice of Move per page                     |   7,305 |    221 |    639 |

Choose the first request **before** checking how many real positions remain. At
every eligible cut, using Move unconditionally gets only **15,613** of the
231,001 six-token answers. Transferring the opening helps in some settings.
Always using this pair of origins loses more elsewhere.
[All subgroups](results/test.txt)

## Is it really the return?

- **Move before counting.** On the 17,462 openings selected by Prefer, counting
  literal answers at B and C gave 344 exact replies. Substituting only in the
  first donor of the winning literal answer gave 1,691. Substituting inside
  every proposal before the vote gave 2,553. Keeping only the initial short B
  and C gave 2,088. With the same chosen place but the source of X shifted by
  one visible token, only 22 replies were right.
- **Check the training votes.** On the 17,282 changed prompts, even picking the
  right literal reply in hindsight whenever present in **either** set of
  observations gives 2,154 right, below 2,413. Of the 2,413, 2,211 were absent
  from both literal sets. [Reconstruction and ties](checks/README.md)
- **Check just the position.** Prefer chose Move 18,988 times, of which 16,689
  fit a complete X in six positions. In 5,390 the author used X in full
  somewhere in the interval. The writer placed it correctly in **4,509**.
  Copying it immediately gets 1,128 and using a start drawn from another page
  with the same width gives 995.89 in expectation. Among 8,828 multiword
  attempts these counts are 1,159, 366 and 317.39. The full set of 271,011
  eligible cuts actually has 12,962 complete returns, so the writer missed many.
  [Placement matrix](results/placement-test.txt)

## How new is the answer?

The whole training articles add a further 3.25 billion positions for these
checks. We searched for exact matches wholly within paragraphs. This is a test
of **written combinations**. Capitalization differences are ignored.

- Of 17,348 uninterrupted six-token replies issued by Move under Prefer, 15,700
  were absent throughout training. **1,871** of these matched the author. All
  but one of those 1,871 were also absent in the visible prefix. Restricting to
  the 118,964 eligible openings where the **answer** is absent gives the same
  1,871 matches. Those are different denominators.
- Where X itself was absent, Move got 76 of 1,726 selected six-token
  opportunities right. This counts answers that show only the beginning of X.
  New combinations of familiar Masses can make a much larger contribution than a
  new name.
- Does the entire passage already exist with another name? The
  [passage search](structure/README.md) separates a literal change of X
  throughout a passage from exchanges with a different interior. Requiring an
  entire return **and at least one more word**, a substantial change between the
  origins in every supporting row, a new reply, no complete matching passage
  with another name and a clear lead left 4,842 opportunities. Move got 353,
  late substitution 254 and Suffix 63. Also requiring X itself to be new left
  just **six of 476** correct, against six for late substitution and eight for
  Suffix. Two of the six are adjacent cuts in the Institut example.

The [independent exposure audit](checks/exposure/README.md) examined the actual
training text at every reported location. Deleting punctuation and all tokens
other than wholly alphabetic words left 1,722 of the 1,871 exact replies absent.
On a stricter retrospective check requiring a clear page, a complete, previously
observed X, four or more alphabetic tokens, every individual Mass familiar and
neither the stripped words nor the unspaced alphanumeric sequence in training or
the prompt, 1,421 hits remained. Of these, **561 put a new pair of words across
an edge of X**.

## How can we improve the comparison?

[Aligning the interior](structure/comparison.md) starts with the same two
origins. Use sites where the **entire** intervening wording after X agrees if
any exist. Otherwise keep the ones with the most shared positions at the two
ends, without overlapping them. Vote on the resulting proposals, moving X where
warranted. This gave 15,399 of 67,399 exact sixes on the first group and 12,190
of 163,602 on the second. Across all eligible openings that is **27,589**,
against 24,577 for Prefer and 22,500 for Suffix. Retaining Suffix on all
ineligible openings gives 166,978 − 22,500 + 27,589 = 172,067. A
[matched control](structure/README.md) gave 25,375 exact sixes from the same
observations left literal and 26,937 by substituting after selecting the literal
winner. Of the 5,089 extra matches over Suffix, **2,875 came from choosing
better literal sources**. Moving X before voting added 2,214 (2,360 gains, 146
losses).

Where the entire visible passage after X was absent from training, the new
choice got 12,076 of 162,111 against 8,878 for Suffix. When X was also absent,
it got 1,246 of 20,575 against 947 for Suffix. The matched literal choice alone
reached 1,207 on that last group. Comparing with the same sources matters.

A [blind check of Meaning](reading/README.md) shows a further limit. Two AI
readers accepted the local sense of 270 continuations on 512 selected pages,
against 234 for Suffix. The grammatical count fell from 484 to 453. Almost the
whole advantage in sense came when the author repeated X too. Often the longer
expressions around X referred to **different but related** things, as in a town
and its district. The readings use separate sessions of the same model and
cannot settle factual accuracy.

## Where the next positions come from

- [The continuous ending alone](suffix/returns/README.md) can sometimes suggest
  a return without requiring the other origin.
  [Removing the usual eligibility screen](suffix/open/README.md) tests this on
  much shorter openings too.
- [Writing past X](after/README.md) uses the returned phrase as a new origin. An
  observed return helps, but an early mistake often persists when the writer
  supplies that return itself.
- [Repeating calls](reopen/README.md) recovered 57,044 complete twelve-token
  continuations against 56,127 with Three. A
  [masked reading](reopen/reading/README.md) found little difference on long
  continuations across a broad sample. These runs used the original three-page
  control.

The [reproduction guide](reproduce.md) gives the commands, table layout and
checksums.
