# The right word for a reason that often fails

The earlier text of [Bjerringbro FH](https://en.wikipedia.org/?curid=17735987)
calls it a `women's handball club`. After `currently,` the writer has two
co-leading proposals for the **next six** positions. Each has three votes. The
first five positions already agree.

```text
                         1            2   3          4   5    6
earlier choice           Bjerringbro  FH  competes   in  the  men's
with the visible cue     Bjerringbro  FH  competes   in  the  women's
```

The opening paragraph supplied neither the return of the name nor a list of
possible answers. The [earlier rule](../README.md) proposed both answers from
the training observations, allowing the name to recur where other names did. We
now ask which sixth word already occurs in the visible interval between the two
aligned ends. Only `women's` does. The result matches all six, a sequence absent
from the
[3.56 billion training article tokens](../../../corpus/articles/README.md).

Replace that earlier word with `men's` and repeat the choice on the same
observations. The new choice follows the edit. This directly tests a clue that
the
[earlier comparison](../../after/checks/README.md#a-clue-left-outside-the-alignment)
had identified on this page.

## How much does this explain?

Let J be the interval in the visible text left after excluding the opening,
every matching edge of the selected witnesses and the longest continuous suffix.
Look at the first position h at which the leading whole proposals disagree.
Require all of them to offer a literal word or punctuation mark there. Prefer
those with that Mass already in J, then use the previous interior alignment to
settle remaining ties. Call this rule **Cue**. We are using an earlier
observation of a Mass to choose a later position for it, building on the
[paper](../../../../symbols.md#1-similarity-by-column).

| Procedure at that dispute                          | Next position of 61,212 | Disputed position of 52,490 | Exact six of 55,701 |
| -------------------------------------------------- | ----------------------: | --------------------------: | ------------------: |
| Prior Tie                                          |                  18,107 |                       9,076 |             **628** |
| **Cue**                                            |                  18,758 |                       9,700 |                 605 |
| Cue restricted to fewer than 100,000 training uses |                  18,042 |                       9,006 |                 620 |
| Prefer `the` wherever offered                      |                  18,748 |                       9,778 |                 607 |
| Prefer most frequent among those offered           |                  18,650 |                       9,700 |                 523 |
| Use visible text outside J for Cue                 |                  18,390 |                       9,382 |                 575 |
| Use the whole visible opening for Cue              |                  18,959 |                       9,937 |                 563 |
| Use the word after h as the cue                    |                  17,408 |                       8,345 |                 589 |
| Count the strongest overlap around h               |                  18,717 |                       9,677 |                 596 |
| Same with J reversed                               |                  18,725 |                       9,690 |                 603 |
| Earlier column counts then Tie                     |                  20,033 |                      11,083 |                 609 |
| Column counts then Cue then Tie                    |                  20,372 |                      11,424 |                 595 |
| Column counts then prefer `the` then Tie           |                  20,340 |                      11,408 |                 597 |
| Column counts then frequency then Tie              |              **20,712** |                  **11,830** |                 542 |

These are all test opportunities for this intervention across the 2023
introductions. We evaluated the disputed position itself only with six real
positions left and all prior words correct. First position includes End. The
column comparison ranks the same leading proposals by total support among all
original votes for their first one, two, three, four and five positions, in
order. There is no new source of responses. We reused the existing pages after
[recording the comparisons](plan.md) on development.

- **Next position.** Cue gained 1,764 and lost 1,113 against Tie, a net 651. But
  `the` alone accounted for 472 of that net improvement. We added a control
  after observing this concentration on development. Always prefer the single
  most frequent training Mass (`the`) when offered, ignoring J. Against this
  control Cue gained 1,470 and lost 1,460. That is a difference of **ten**
  across 9,354 changes. On the 50,327 opportunities without `the` on offer at h,
  Cue gained 1,009 and lost 838 against Tie.
- **Six tokens.** Of 10,139 changed responses on test, Cue gained 30 and
  lost 53. Across all 2,774,261 test opportunities this changes the earlier
  count from 200,538 to 200,515. The first changed response on each page gave 16
  gains and 31 losses. After the overlap screen there were 27 gains and 45
  losses. On replies absent from training articles the contrast was three gains
  and eight losses. On development Cue also lost 23 exact sixes.
- **Ordering.** The stronger overlap count aligns the candidate reply at each
  occurrence of the disputed word in J and measures how many other positions
  agree. Reversing J retains every occurrence and changes the surrounding order.
  The normal direction gained four exact sixes and lost eleven against reversal.
  On these data this extra comparison has little support.

For a cost of direct repetition, return to the
[Manhattan Building](../README.md). The visible interval happens to contain `a`.
That promotes `a highlight of the New Wave` over the exact
`listed on the National Register of`.

## Asking a second time

At Bjerringbro, supply the name a second time, then ask for six words **after**
it. Now the fourth word is contested and the leading answers have two votes
each. The earlier Tie rule chose `women's` even if the clue was replaced by
`men's`. Cue follows the edit on this ballot as well. Both apostrophized
spellings occur more than 100,000 times in the training introductions, so the
uncommon spelling control ignores them.

On test the change after an observed return cost one exact six (17 to 16 of 731
literal contests with sufficient length). After a generated return the change
also cost one (42 to 41 of 4,001, of which only 437 had all earlier words
correct). An unusually clear example can coexist with very little general help
in choosing a full continuation. Exact agreement also cannot tell us which other
completions would be acceptable.

Page text is from Wikipedia contributors, November 2023. Examples were
identified from earlier studies or after scoring. See the
[reproduction guide](reproduce.md), [test report](test-report.txt),
[test spelling counts](test-balance.txt) and
[development report](dev-report.txt).
