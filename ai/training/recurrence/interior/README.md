# Can a word far back in a paragraph change the next six words?

Yes, though the effect here is small. Among **60,795** openings where several
whole continuations tied, aligning the words inside an earlier interval raised
exact six-token matches from **571 to 684**. Choosing by shared spellings alone
got 635. Reversing the order of the earlier interval in each training
observation got 626. The biggest obstacle was the available choices. Only
**1,431** of the 60,795 ties offered the author's six tokens among the leading
proposals.

Consider the [Manhattan Building](https://en.wikipedia.org/?curid=5895146) after
`Corporation, and is`. Eleven different proposed continuations had equal
support. The first, from [a film](https://en.wikipedia.org/?curid=5274154), was
`a highlight of the New Wave`. Align the earlier word `street` with one in
[Petroleum Tower](https://en.wikipedia.org/?curid=54256075) and four more
positions agree, even with different city and state names.

```text
offset      0       1    2           3   4          5   6
visible     street  in   Chicago     ,   Illinois   .   It
training    street  in   Shreveport  ,   Louisiana  .   It
```

The strongest match at either old origin has just one position here. This new
origin, shifted by eleven positions, leads to
`listed on the National Register of`, which matches all six. Hold the same
eleven candidates fixed and replace `street` by `avenue` at position 11 in the
63-token opening. The choice becomes `currently primarily used by Dublin Fire`.
A real dependence on this word can coexist with extreme fragility and reliance
on punctuation.

## How the choice works

Use the [paper's change of origin](../../../symbols.md#3-changing-the-origin).
Work with [English Wikipedia introductory paragraphs](../../corpus/README.md) as
Collections spanning zero, one or many sentence boundaries. A Mass here is a
token's case-folded spelling. We have 310,334,614 training tokens on 6,249,159
pages. The author supplies only the opening at writing time.

1. Take the [existing choice](../single/README.md) between a continuous match
   (**One**) and [two matching ends](../structure/README.md). The latter
   compares the opening `X P` with training examples `Y P′`. The two ends of P
   match the corresponding ends of P′. Their combined extent must exceed the
   longest continuous suffix match, or the winning proposal must repeat X.
   Proposals can repeat X where the training text repeated Y. **Edge** counts
   whole proposals, choosing the earliest supporter to break a tie.
2. For every opening, protect the edges covered by **any** retained witness and
   the entire suffix used by One. Compare only what remains inside P and P′
   after removing these same widths. Call the remainders J and J′. The earlier
   search may have tested failed extensions here.
3. When two or more complete proposals are tied for the most support, try every
   alignment of J with J′ at a shared Mass. At each displacement count equal
   spellings at corresponding positions. Favor the largest count S, then
   agreement at the two old origins. Recount only the surviving votes. This is
   **Tie**. Empty J, an uncontested winner or a prior decision to use One leaves
   the words unchanged.

The [plan](plan.md) specifies the rankings and controls. The rules are our
extensions. The 2023 test pages had been used in earlier studies. We chose Tie
after the development comparisons, fixed the procedure and then ran its test
forecasts. On development Tie gained 226 exact sixes and lost 90 relative to
Edge. On test it gained 231 and lost 118.

## How often did it help?

| Test openings with six real positions left                      |  Openings |    Edge |     Tie | Gained | Lost |
| --------------------------------------------------------------- | --------: | ------: | ------: | -----: | ---: |
| Every cut, including those using One                            | 2,774,261 | 200,425 | 200,538 |    231 |  118 |
| After removing copied introductions and 32-token runs           | 2,626,432 | 139,987 | 140,095 |    208 |  100 |
| Eligible for a two-ended comparison                             |   231,001 |  28,557 |  28,670 |    231 |  118 |
| Aligned, competing witnesses, nonempty J                        |    94,287 |   6,398 |   6,511 |    231 |  118 |
| Tied whole replies among these                                  |    60,795 |     571 |     684 |    231 |  118 |
| First eligible opening per page                                 |    35,011 |   3,486 |   3,486 |     12 |   12 |
| First such tie per page                                         |    18,108 |     230 |     247 |     59 |   42 |
| Ties where the author's six never occurred in training articles |    42,258 |      41 |      44 |     14 |   11 |

Across all cuts One gave **196,881** exact sixes. Tie adds about 0.004
percentage points to Edge. Here and for first-position counts, we add the paired
differences to the [all-cut figures](../single/test.txt) because every
ineligible request keeps One. The same arithmetic gives 201,597 to 201,733 on
development. Overlap and exposure checks use
[3.56 billion training tokens](../../corpus/articles/README.md) including
article bodies, even though the writer sees only the introductions.

Of 35,354 changed six-token choices on test, **35,005 changed one miss to
another**. A net gain occurred on 158 pages and a net loss on 81. The largest
gain on one page was five and on one initial pair of anchors was four.
Overlapping openings, similar pages and repeated patterns make the counts
dependent. We select first opportunities on each page before checking remaining
length. On development the first tie per page gave 244 for Edge and 243 for Tie.

The improvement came almost entirely from openings where Edge's reply was
literal, with 215 gains and 103 losses. When Edge repeated X, Tie gained 16 and
lost 15. Even where P itself was absent from all training articles, the same net
gain of 113 remained. Recombining the context of familiar replies accounts for
most of this result. Generating previously unseen sixes remains difficult.

## What role did order play?

| How to choose among tied proposals                             | First including End, of 67,237 | Exact six, of 60,795 |
| -------------------------------------------------------------- | -----------------------------: | -------------------: |
| Earliest supporter, Edge                                       |                         19,140 |                  571 |
| Nearest length                                                 |                         19,737 |                  621 |
| Shared Masses, ignoring positions                              |                         19,723 |                  635 |
| Reverse J′ for alignment only                                  |                         19,553 |                  626 |
| Best of the two old origins                                    |                         19,677 |                  655 |
| Any origin, S alone                                            |                         19,912 |                  681 |
| **Tie**                                                        |                         19,963 |              **684** |
| Tie one more position inside each edge                         |                         19,878 |                  660 |
| Count support for successively longer beginnings of each reply |                         22,036 |                  591 |
| Same, then Tie                                                 |                     **22,183** |                  668 |

The first position matters differently from the whole answer. Tie gave 1,144,462
correct first positions against Edge's 1,143,639 out of 3,154,827. Among the
leading whole replies, favoring those with the most common first positions was
much more effective on that measure.

Tie gained 112 and lost 63 against unpositioned Mass agreement, and gained 144
and lost 86 against reversal. Yet much of the advantage involved finding
different shared words. On the 35,711 openings where the witnesses selected by
Tie and reversal shared **exactly the same multiset** with J, Tie gained just 25
and lost 22. Against unpositioned Mass agreement this comparison gives 24 and 19
on 39,932 openings. These groups depend on which witnesses won.

On 30,930 ties the selected witness agreed at least twice at one displacement
and exceeded both old origins. Edge got 115, Tie 175. On the first such tie per
page they got 42 and 63 out of 10,999. Further requiring **every** best
alignment to have a gap and two distinct all-letter Masses left 19,709 openings.
Edge got 66, unpositioned Masses 103, reversal 97 and Tie 112. These are
descriptions of selected alignments. A spelling's possible positions in multiple
observations can guide a choice even when the text between them varies. Nothing
here identifies a particular Meaning for that spelling.

Choosing by the positional match **before** counting support gave 28,544
eligible exact sixes, below Edge's 28,557. This procedure gained a net 112 on
ties and lost 125 where a sole proposal led. Control over when to trust an
alignment mattered.

## When the opening occurs again

[After a return](../after/README.md), use the newly aligned positions before the
second X. Compare Again, which counts the following replies, with extending the
two matches as far as possible (Edge) and then using the interior (Tie).

| Six-token task         | Openings | Reached X correctly | Again | Edge |   Tie |
| ---------------------- | -------: | ------------------: | ----: | ---: | ----: |
| Observed, development  |    2,531 |               2,531 |   253 |  269 |   269 |
| Observed, test         |    2,486 |               2,486 |   266 |  278 |   285 |
| Generated, development |   15,996 |               3,480 |   936 |  947 |   948 |
| Generated, test        |   15,698 |               3,446 | 1,004 |  995 | 1,017 |

Observed supplies the returned X. Generated must first produce all preceding
words up through X correctly, including the words leading to the return. The 22
gains over Edge on generated test requests come from only seven pages. At the
first request per page the comparison is 183 to 186.

The
[Bjerringbro FH failure](../after/checks/README.md#a-clue-left-outside-the-alignment)
becomes an exact six on all three related requests. Of the four witnesses behind
the two leading continuations, three match `handball club from` and the fourth
matches only `handball club`. Dropping that fourth vote breaks a two-to-two tie
in favor of `competes in the women's danish 1st`. But **the explicit clue
`women's` does no work here**. Replace it by `men's` in J while keeping the same
candidates. The rule still writes `women's`.

A cost of trusting similar wording is importing other people's facts. At
[Normandy High School](https://en.wikipedia.org/?curid=5786259) two witnesses
tie with eight matching positions. The one with both old origins aligned wins,
giving `– 12. Built in 1927` from
[Hickman High School](https://en.wikipedia.org/?curid=613449). The discarded
[other school](https://en.wikipedia.org/?curid=23170068) gave the reference
`– 12. The school is`. All examples are from Wikipedia contributors, November
2023, selected for inspection. The displayed edits hold the ballot fixed.

## What else can those earlier positions do?

- [Changing a word inside the chosen continuation](returns/README.md) lets a
  second earlier Collection recur. At Normandy High School, four more
  **author-supplied** positions give a new prompt. Now the earlier town name
  `Parma` replaces `Edinburg` in the proposed continuation. Across the test the
  exchange gained 78 exact sixes and lost 65. On the subset with the author's
  six absent from the training articles it gained 52 and lost none.
- [Choosing by the first disputed word](clues/README.md) makes the Bjerringbro
  decision depend on the actual occurrence of `women's`. The cost across test
  was 23 exact sixes. Simply preferring `the` wherever offered accounted for
  nearly the same gain in correct first positions.
- [Reconsidering the earlier switch](../../prose/opening/interior/resolve/README.md)
  asks when to rely on the two-ended comparison. On these same 2023 test
  openings, if Edge's whole vote ties and J has material left, keep One unless
  its own whole vote also ties. Using Tie only when both votes tie raises exact
  sixes from 200,538 to 200,594. This retrospective check was motivated by later
  work on ordinary paragraphs.

See [reproduction and record formats](reproduce.md), the test
[opening counts](test-report.txt), [origins](test-origins.txt) and
[returns](test-after.txt), and the
[paragraph transfer](../../prose/opening/interior/README.md).
