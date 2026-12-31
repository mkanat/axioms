# Which name does this first use stand for?

With the same letters at the end of a passage, can we tell which longer
Collection the author means? If we can, does that tell us what can come next?

**The earlier passage helped recover the name.** On 724 natural first uses with
a check in the same article, the method recovered 494 full names (68.2%). Always
taking the most widely attested name for those initials recovered 417 (57.6%).
Shared words across the passage alone recovered 497. Adding exact offsets to
break ties cost three successes here.

**Knowing where the long form can go was a poor general rule for writing after
the short one.** An ordinary first-use rule recovered the next token 32,339
times in 86,152 attempts. Moving the origin to the inferred full name in
articles without the abbreviation cut that to 11,505. The direction changed when
we deliberately replaced written names with initials. The words after a full
introduction behave differently from those after an ordinary use.

[Prospective design](plan.md) · [All main counts](counts.md) ·
[Internal replication](internal/README.md) ·
[Reproduction and interactive use](replay.md)

## One Mass, three completions

These are hand-written illustrations. The names and the training witnesses come
from the [same writer](write.py) used for the measurements.

| Passage ending at the origin                                                     | Returned continuation         | One aligned training page                                            |
| -------------------------------------------------------------------------------- | ----------------------------- | -------------------------------------------------------------------- |
| After two seasons of Australian rules football he was drafted into the AFL (     | Australian Football League)   | [drafted into the](https://en.wikipedia.org/?curid=50380237)         |
| The union joined other unions affiliated with the AFL (                          | American Federation of Labor) | [unions affiliated with the](https://en.wikipedia.org/?curid=477174) |
| When the two professional leagues merged with the NFL he had played in the AFL ( | American Football League)     | [in the](https://en.wikipedia.org/?curid=4371619)                    |

Try the last two roles of the same prompt after preparing the observations.

```sh
python3 -m ai.training.initials.expand.ask --trace 'The union joined other unions affiliated with the AFL ('
python3 -m ai.training.initials.expand.ask --trace 'The union joined other unions affiliated with the AFL'
```

The opening mark requests display of the longer name. Both calculations stop at
`AFL`. In the second run the writer reads the initials the same way and proposes
an en dash for the next token. The letters were easy to explain. The intended
continuation was still open.

## From Mass to a candidate Meaning

[Similarity from Symbols](../../../symbols.md) proposes aligning passages at a
shared Mass, recovering different uses, then changing the origin. This
experiment takes two arrangements that writers themselves provide,
`long name ( SHORT )` and `SHORT ( long name )`. Each capital in the short
spelling must be the first letter of an alphabetic word in the longer one, in
order, with up to four intervening lowercase-initial words. We imposed these
position and case tests. There is no dictionary, grammar or fitted scoring rule.

The [2023 English Wikipedia articles](../../corpus/articles/README.md) provided
3.56 billion training tokens across 6,249,159 articles. We found 1,164,129
matching spans on 603,349 pages. We kept 12,515 short spellings of two to six
capital letters that each had at least two different longer readings on at least
two pages apiece. Those spellings accounted for 798,996 consistent page and
short-name combinations and 172,869 distinct readings, folding case within a
short spelling.

1. Take the first use of a short spelling in a new article. Give the writer only
   that spelling and the preceding 96 tokens at most. Exclude titles.
2. Find earlier training passages for the same short spelling with the most
   distinct alphanumeric words in common. Break ties by matching exact positions
   −1 through −8, including punctuation and paragraph Start.
3. Take the name on the most remaining pages, falling back to the overall page
   count and then spelling. A name can contain multiple tokens, but the choice
   is among previously observed Collections.
4. Test the chosen identity by looking at the next token after a subsequent
   short use on a training page with that reading. Independently look at where
   the longer name itself occurs in articles without that short spelling. We
   found 391,344 subsequent short uses and 15,375,103 first long uses per name
   and article.

The [writer](write.py) saved proposals for all 93,989 eligible first-use prompts
in the test split before scoring. Most have no later confirmation. The
**natural** panel requires the initials to come first, with a name in
parentheses immediately after them or an explicit link later in the article. No
earlier complete copy of the answer may be visible. A separate **constructed**
panel replaces a whole initial `long name ( SHORT )` by the short spelling
alone. It removes the entire name before taking the prefix. Every checked case
stays in the denominator even if its exact answer was absent from training.

| Test setting             | Cases | Answer available | Common name | Shared passage | Passage and offsets | Rotated readings |
| ------------------------ | ----: | ---------------: | ----------: | -------------: | ------------------: | ---------------: |
| Name immediately follows |   259 |              192 |          87 |            135 |                 134 |               61 |
| Link appears later       |   465 |              433 |         330 |            362 |                 360 |              279 |
| Both natural groups      |   724 |              625 |         417 |            497 |                 494 |              340 |
| Constructed shortening   | 6,858 |            5,863 |       4,003 |          4,750 |               4,749 |            3,255 |

On the natural cases the writer changed the common answer 242 times, gaining 98
and losing 21. Giving each of the 567 short spellings equal weight yielded an
11.36 percentage point gain. Dropping any one spelling left 75 to 78 extra
correct answers. Among 39 spellings with two different natural references, one
preselected pair per spelling, both readings were right in 12 pairs and exactly
swapped in none. For constructed pairs the counts were 186 right and two swapped
out of 808.

### What is doing the work?

- Using just the last eight exact offsets recovered 436 names. Reversing the
  order recovered 404. Ignoring offsets but retaining the nearby tokens
  recovered 444. With the longer passage available, offsets changed 32 answers,
  correcting four and spoiling seven.
- Dropping **every component word of every candidate name** from the passage
  comparison still recovered 499. This leaves other words about the topic. Where
  the prompt happened to contain no such components at all, the original reader
  recovered 108/146 against 105/146 for the common name. Removing components
  from the comparison and selecting passages without components are different
  tests.
- Among 405 prompts with at least five earlier positions in the paragraph, where
  those last five were never followed by either the short spelling or the
  reference name anywhere in training, the reader recovered 253 against 203.
  This checks local reuse. Related articles can still repeat much of a passage
  elsewhere.

## How reliable is the later name?

On [one test page](https://en.wikipedia.org/?curid=31636810), `Major General`
and a comma occur in the same positions before `RSP` as on
[a training page](https://en.wikipedia.org/?curid=23224467). The writer returned
**Rana Sura Padakkama**, confirmed seven paragraphs later. The common reading
was Revolutionary Socialist Party.

There are two distinct ways this can go wrong. In a
[vehicle article](https://en.wikipedia.org/?curid=2099513), the reader
associated `FFR` with a
[rugby reading](https://en.wikipedia.org/?curid=63880383). The later pairing
said **Fitted For Radio**. And on a
[page about aviation](https://en.wikipedia.org/?curid=566588), the first `SAM`
belongs to the designation `SAM 26000`. A later `SAM` stands for **Società Aerea
Mediterranea**. The writer supplied the airline name and earned a point for
matching the later string despite the apparent change in Meaning.

We checked 120 different later-label passages from different articles with
different initials. Twelve fresh AI reader sessions each saw one proposal per
item they received, with no method names. Each distinct proposal was read twice.
The readers saw up to 24 tokens on either side and no explicit answer. These
judgments were never used to train or select answers.

| Proposal                     | Both likely | Both incompatible | Both uncertain | Split |
| ---------------------------- | ----------: | ----------------: | -------------: | ----: |
| Later name in the article    |         110 |                 3 |              7 |     0 |
| Most frequent different name |          23 |                88 |              8 |     1 |
| Passage and offsets          |          86 |                28 |              6 |     0 |
| Most frequent name           |          81 |                32 |              7 |     0 |

The sessions shared a model and agreed on 257 of 258 distinct displays. Treat
them as a [plausibility check](ratings.tsv). Repeated judgments offer little
independent evidence here. Several different strings can refer to the same
thing, and even a consistent later pairing can describe a different use of the
letters.

## Changing the origin to write the next position

**Plain** uses ordinary first occurrences of the same initials in training. It
takes the most observed follower at the longest matching left interval of up to
three positions for which some follower has two page witnesses. **Restrict**
changes this proposal only if it lacks support after subsequent uses with the
inferred reading and another local candidate has at least two such witnesses.
**Long name** applies the interval rule directly after that name, measured on
independent pages without the initials. **All names** pools those longer origins
for the same initials.

| Test setting                       |  Cases |  Plain | Restrict | Long name | All names | Rotated long name |
| ---------------------------------- | -----: | -----: | -------: | --------: | --------: | ----------------: |
| Ordinary first use with later link |    465 |    140 |      142 |        47 |        53 |                46 |
| All bare first uses                | 86,152 | 32,339 |   31,004 |    11,505 |    12,084 |            11,642 |
| Constructed shortening             |  6,858 |  1,076 |    1,191 |     1,619 |     1,814 |             1,444 |
| Constructed, alphabetic follower   |  3,615 |    341 |      364 |       406 |       391 |               323 |

These are exact next tokens including punctuation or paragraph End except in the
final row. Immediate parenthesized labels are excluded because their next token
is already determined. Bare uses include later links, uppercase strings with no
observed link and strings that may never be abbreviations.

- On bare uses restriction gained 646 and lost 1,981. Requiring a strictly
  longer supported interval before switching to long-name evidence gained just
  36 net. Pooling all names under the same rule gained 60. On 4,108 alphabetic
  followers never observed beside these initials anywhere in training, the
  long-name transfer alone recovered zero and pooling two.
- The constructed improvement is much larger, but 1,814 pooled successes beat
  1,619 with the proposed identity. Restricting evaluation to alphabetic
  followers left a smaller advantage for the specific reading over pooling, 406
  against 391. The writer did not know which targets would be alphabetic.

### What if the two possible continuations are given?

Take two articles with the same initials, different reference names and
different actual followers. Ask which assignment of the two followers is better
supported at +1 from the two independently proposed names. Each witnessed
placement earns one point. Use one pair per short spelling.

| Evidence on 768 constructed pairs | Original better | Equal | Crossed better |
| --------------------------------- | --------------: | ----: | -------------: |
| +1 from proposed long names       |             151 |   548 |             69 |
| −1 from those same names          |             108 |   556 |            104 |
| +1 after rotating the readings    |              95 |   578 |             95 |
| +1 given the actual names         |             214 |   472 |             82 |

For the 220 pairs with two alphabetic followers the first row becomes 54, 149
and 17. That supports a **directional relationship between a reading and its
neighbors** in these contractions. The natural test had only 14 usable pairs,
with three favoring the original assignment and four the crossed one. We ran a
[larger internal check](internal/README.md) to examine this gap. On 1,621
ordinary pairs, using subsequent short uses as witnesses favored the original
187 times and the crossed assignment 107 times. Moving to the full names gave
201 against 189.

The [feedback check](internal/feedback.md) also revealed a limit on repeating
this inference. In 19,919 ordinary cases, feeding a proposed token back into the
name choice gained 38 names. A second pass could never change that token under
the same rules. Observing what the writer actually wrote gained 99 names.

Corpus examples derive from the
[November 2023 English Wikipedia snapshot](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
by Wikipedia contributors. The source passages were tokenized, and some examples
are shortened or case-folded. Links by page ID can show newer text. See
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
