# Can the same voters place X a second time?

In [the two-block study](../README.md) a writer that reconsidered its own output
could place the opening phrase X twice within 12 generated positions. In
[one successful case](../examples.md#returning-to-the-origin-twice), its
earliest supporting paragraph happened to be the **same** for both decisions.
Perhaps that original collection of witnesses already contains the information
needed to make the second placement.

This [follow-up](plan.md) keeps exactly the original predicted block, including
any mistakes. Use the same training sites that agreed on the first reply
**before** the opening was spelled out. At each site, resume after its own Y and
any following words already consumed. Now vote for the next six positions in two
ways.

- Count each literal continuation, the method called **new vote past Y** in the
  earlier study.
- In each continuation that repeats Y, put positions of X there before voting.
  Shift any following words according to the change in width. Only the first
  further return counts. Fill in X from the visible prompt after the vote.

Comparing the first method with a fresh restart checks the value of keeping the
original alignment. The change from the first to the second checks the value of
transferring a further observed position of Y. Both are applications of
[the paper](../../../../../symbols.md) on observed positions, Collections and a
change of origin.

## Try a prefix yourself

Use [the live comparison](live.py) with the Wikipedia training index,
[opening tables](../../reproduce.md) and [shared reader](../../../live/). It
needs no author-supplied continuation or evaluation file. Give it one or more
quoted openings or one per line on standard input. It tries a second decision
only when the first one proposes an opening return and has not already supplied
End.

```sh
python3 -m ai.training.prose.opening.following.carry.live --trace \
  'Riachuelo Futebol Clube , commonly known' \
  'Orivessa Futebol Clube , commonly known' \
  'Orivessa Nairu Quavica Futebol Clube , commonly known'
```

The latter two are artificial variants of
[the first prompt](https://en.wikipedia.org/w/index.php?oldid=1283708116). They
have no reference answer. The table shows what is written **after** the first
six positions, using the original voters or starting over on the generated
prefix. These are illustrations chosen after examining the original study. Text
is adapted from the linked revisions by English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with case
folded, punctuation spaced and names varied.

| First phrase           | Same voters, literal               | Same voters, replace Y with X      | Restart on generated text          |
| ---------------------- | ---------------------------------- | ---------------------------------- | ---------------------------------- |
| Riachuelo              | football club based in rio de      | football club based in riachuelo , | football club based in riachuelo , |
| Orivessa               | football club based in rio de      | football club based in orivessa ,  | football club based in orivessa ,  |
| Orivessa Nairu Quavica | a brazilian football club based in | a brazilian football club based in | a species of flowering plant in    |

For the first two, the first block is `as [X] , is a brazilian`, with 58
supporters. Of them 23 have a further return of Y and 19 agree on the winning
next block after substituting X. This works even though `orivessa` is absent
from the training vocabulary. Reconsidering the whole block also gives this
answer.

At width three the first block ends in `quavica , is`. Only one of the 61
initial supporters has a further return visible within the next six positions.
Both votes from those original sites continue the description of a club. The
earliest supporter of the winning second vote again comes from
[Belo Jardim Futebol Clube](https://en.wikipedia.org/w/index.php?oldid=1280873698).
A fresh search requires at least the last three positions to match before it can
issue an opening proposal. The unseen `quavica` blocks that search. The fallback
match is only `, is`, and the new vote follows
[a plant description](https://en.wikipedia.org/w/index.php?oldid=1267612482).
The change of topic illustrates a failure of the shorter alignment. Whether the
invented club exists, let alone where it is based, cannot be inferred here.

## What the development counts show

We counted the original 33,898 selected votes again directly from training,
including sites that did not return Y. The [recount](results/dev.replay) also
checked both ways of starting the second reply, then the 3,090 fresh opening
switches on the longer view. It made 109,773,698 visits to training sites. The
same site can support many prompts.

The first block stopped early in 694 cases. There were **33,204** remaining
requests. Of these, **28,311** had enough reference text for the entire first
block and six further positions. The first block was already correct on only
1,236 of them. All comparisons use the same first block, errors included.

| How to supply the next six                   | First block and one | Both blocks | Through six or End | Last six alone |
| -------------------------------------------- | ------------------: | ----------: | -----------------: | -------------: |
| Restart One                                  |                 617 |         245 |                295 |            294 |
| Restart the opening writer                   |                 651 |         274 |                323 |            337 |
| Continue the earliest supporter              |               1,139 |         403 |                504 |            528 |
| Also replace its next Y with X               |               1,143 |         429 |                530 |            561 |
| Vote with all original supporters, literally |               1,144 |         433 |                542 |            573 |
| Replace Y after choosing that literal reply  |               1,148 |         457 |                566 |            606 |
| Replace Y before voting                      |           **1,151** |     **465** |            **574** |        **614** |
| Same vote, take X from one position later    |               1,146 |         423 |                532 |            563 |

The first and third columns use all 33,204 requests. The other two require room
for six further positions. The last column ignores errors in the first block.

With a further transfer **before** voting, 1,331 of the literal vote's replies
change. There are **33 gains and 1 loss** on both blocks, with 28 articles
gaining and one losing. All 34 changes in success occur on chains absent from
training. Compared with replacement **after** the vote, there are 9 gains and 1
loss on 105 changes. Allowing every occurrence of Y in the second block to be
replaced changes 17 replies with no change in success.

| Cases with six further positions       | Available | First block correct | Literal vote | Replace before vote |
| -------------------------------------- | --------: | ------------------: | -----------: | ------------------: |
| At least one supporter returns Y again |     2,293 |                 174 |           30 |                  62 |
| The second winning vote has a marker   |     1,344 |                  80 |           10 |                  42 |
| First paragraphs                       |     8,728 |                 882 |          245 |                 274 |
| Later paragraphs                       |    19,583 |                 354 |          188 |                 191 |
| First proposal per article             |    14,873 |                 794 |          254 |                 267 |
| No shared paragraph or run of 32       |    27,178 |                 915 |          233 |                 263 |
| Entire chain absent from training      |    27,131 |               1,023 |          257 |                 289 |

The first proposal per article is selected **before** checking for an early stop
or sufficient reference text. The rows overlap. Most of the difference comes
from first paragraphs, with only three gains on later paragraphs.

### Is the new position informative?

Of 1,129 proposals with all of X fitting inside the next six, 113 put it in the
right place. On the 75 with a correct first block, 52 put it in the right place,
six would have succeeded if put immediately after that block and none succeed
one position later with wraparound. Taking X one position later in the prompt
also gets zero. On 73 of the 75, the offset of X in the first block could also
be used in the second. That gets 23 placements right against 52 by alignment.

In 892 of the 1,129 proposals, X occurred exactly twice in the text supplied to
the second decision, counting the original and the generated positions. On the
48 with a correct first block, 27 placements were right against six immediate
repeats. In this group the vote with replacement gets 21 chains exactly right
against seven with literal votes.

### Does the second return require a fresh search?

On 212 opportunities where the [fresh opening search](../again.md) proposed a
complete second return of the original X, the search and the original voters
chose the same position 150 times. This includes **all 14** chains the fresh
search got right. The original voters also got one more right at a different
position. Thus these 14 successes can be accounted for by further observed
positions of Y in the initial alignment. They give no separate evidence that
starting over on the generated text was necessary.

This conclusion concerns those particular returns. Across all 28,311 chains the
original voters with replacement beat the fresh opening search on 233 and lose
to it on 42. Both rarely recover the next six words in full, especially after a
weak first decision.

[Scores](results/dev.carry.scores), [paired counts](results/dev.carry.pairs),
[position checks](results/dev.carry.positions) and
[development checksums](freeze.sha256).

## Two station openings where the comparisons disagree

These examples were selected after scoring. Both put X immediately after another
word of the first block. The next choice concerns an additional X at offset
five, the last of the next six positions. Quoted and adapted text is from the
linked revisions by English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

- [Thayngen](https://en.wikipedia.org/w/index.php?oldid=1333634493) accounts for
  the **one loss** against the same supporters voting literally. The visible
  prefix is `Thayngen railway station ( German :`. The first block
  `bahnhof thayngen ) is a railway` is right. Of its 583 supporters, 292 supply
  another Y. After replacing Y, 205 agree on
  `station in the municipality of thayngen`, as does the restarted rule.
  [Buckten](https://en.wikipedia.org/w/index.php?oldid=1254392222) supplies an
  example of this arrangement. Voting literally instead gives
  `station in the swiss canton of` with just 22 supporters. That is exactly what
  the author wrote. Increasing agreement by treating names as interchangeable
  made a competing expression lose.
- [Vallorcine](https://en.wikipedia.org/w/index.php?oldid=1333648886) is the
  **one additional win** among the 212 restarted returns. The visible prefix
  `Vallorcine station ( French : Gare` leads to `de vallorcine ) is a railway`
  with 97 supporters, including
  [Châteauroux](https://en.wikipedia.org/w/index.php?oldid=1244396730). Of
  these, 64 have another Y and 12 agree on
  `station in the commune of vallorcine`, including
  [Loivre](https://en.wikipedia.org/w/index.php?oldid=1309026789). This time the
  return is right. Literal voting gives `station located in the commune of`. A
  fresh search, with
  [Folligny](https://en.wikipedia.org/w/index.php?oldid=1262263492) among the
  new supporters, gives `station serving the town vallorcine ,`. This puts the
  same X one position too soon.

To reproduce the choices, then check them against the articles, run

```sh
python3 -m ai.training.prose.opening.following.carry.live --trace \
  'Thayngen railway station ( German :' 'Vallorcine station ( French : Gare'
python3 -m ai.training.prose.opening.following.show dev 6498082 13542021
```

## Check the votes

[Reproduction instructions](reproduce.md) include a second count of the selected
training ballots, a small end-to-end example without a reference text, and the
result fields. [The design manifest](design.sha256) fixes the programs and
comparison. [The additional test](recount.sha256) exercises the two full
decisions together.
