# Where the first test works and fails

The main comparison is on the [same 556 people](README.md). Every missing
article or abstention counts against the denominator. These controls change one
source of evidence or one boundary at a time unless specified.

## What did the number contribute?

| Method in the full article                                           |   Given | Exact names | Exact pairs |
| -------------------------------------------------------------------- | ------: | ----------: | ----------: |
| First capitalized run after `in`                                     |     756 |          70 |           0 |
| Most frequent such run                                               |     756 |          46 |           0 |
| Nearest run after the literal event word, no predecessor requirement |     667 |         278 |          39 |
| Number alone, require `in`                                           |     449 |         225 |          40 |
| Event word alone, require `in`                                       |     543 |         396 |          95 |
| Word and opening number                                              |     617 |         408 |         104 |
| **Word and number with short-line override**                         | **616** |     **408** |     **104** |
| Use the other number                                                 |     646 |         396 |          95 |
| Use the other event word                                             |     646 |          49 |           0 |
| Drop the `in` requirement                                            |     759 |         284 |          42 |
| Accept the word on either side                                       |     618 |         408 |         104 |
| Require the word on the other side, keeping the number fallback      |     459 |         225 |          41 |
| Accept support at separate occurrences of the same name              |     616 |         407 |         104 |
| Permit crossing stopping marks within a paragraph                    |     645 |         416 |         109 |
| Also permit crossing paragraph boundaries                            |     713 |         413 |         108 |

Adding the number to the event word changed 92 names. It filled 73 abstentions
with only six correct. Among 19 replacements it gained nine, lost three and
changed seven errors into other errors. At the person level it gained 11 exact
pairs and lost two. Compared with the lead alone the full method gained 103
pairs and lost none. It scored 104 pairs with or without the short-line
override. All 15 answers changed by that override missed the recorded spelling
either way.

The short lines **did** make the years much more reliable. The two opening
numbers matched 674 of 760 events with articles. Using a matching short line
when available corrected 84 more without losing one. The two years were both
exact for 378 people, up from 335. The main name and date decisions together
gave all four fields for 103 of 556 people. In one disagreement
[Albert Claude's article](https://en.wikipedia.org/?curid=1505548) gives two
years in one sentence, including one attributed to the civil register. The
opening and short line use 1899 while
[record 403](https://www.nobelprize.org/laureate/403) uses 1898.

A wider unit also has costs. In
[Nelson Mandela's article](https://en.wikipedia.org/?curid=51775) the first five
paragraphs supply Mvezo. Using ten replaces this exact answer with Umtata. With
the entire article, crossing stop marks gained nine names and lost one compared
with the primary procedure. Its five extra pairs are a reason to test boundaries
explicitly. This table gives no general preference for punctuation-defined
sentences.

## Where were the expected names?

For each event count a page if any occurrence meets that condition.

| Observation                           | Birth | Death | Both on the same page |
| ------------------------------------- | ----: | ----: | --------------------: |
| Matching title                        |   380 |   380 |                   380 |
| Whole label in the first paragraph    |    18 |    29 |                     3 |
| Whole label anywhere in one paragraph |   344 |   324 |                   294 |
| Maximal run of uppercase initials     |   335 |   313 |                   276 |
| Such a run after `in`                 |   281 |   239 |                   179 |
| Also near its word or number          |   256 |   165 |                   114 |
| Selected                              |   249 |   159 |                   104 |

Of 311 answers with both observations, 229 match exactly. Word-only support
accounts for 173 exact of 232, and number-only for six of 73. These groups
differ in content and difficulty. The joint observations sometimes reinforce a
mistake. In
[Alfred G. Gilman's article](https://en.wikipedia.org/?curid=1414381) the short
path from the event word gives New Haven. The date adds support for `Physiology`
in a passage about another person born the same year.

Changing the supplied heading to the reference's known name gave 286 matches,
295 correct individual completions and 75 pairs. Full names gave 247 matches,
263 individual hits and 66 pairs. Exact title lookup can return a disambiguation
or a namesake. The source year and spelling decisions also matter. Allowing the
present-day API name adds one exact answer and no pair. Keeping comma qualifiers
instead of dropping them leaves 263 answers and 55 pairs. An uppercase run stops
at a comma.

## Wording and order

Three additional agents supplied [twelve pairs](challenge.tsv) without reading
the spellings being scored. The [check](challenge.py) verifies that the same
positions and results follow for every subject. Only `X was born in` versus
`X died in` and the pair beginning `Where` select both roles. The second pair
actually selects `where` in the death request. The other ten pairs always pick
the later position, so each gives the same decision twice and no exact pair. In
all four same-inventory reorderings the strongest word still wins. The method
loses the order of competing cues even as it uses signed positions in the source
article.

## What do the passages support?

We used [two independent agent readers](readers.py) for each of 188 masked
passages, using the same model in separate contexts. The [rubric](rubric.md)
asks whether the passage supports the requested place. Readers saw neither the
reference nor the method. We selected up to 48 answered items per group by
digest and separately showed nonempty alternatives for changed answers. The
readers chose the same code on 184 of 188 displays. The following counts are for
the main answers. “Unusable” means at least one reader flagged a fragment or
nonplace.

| Request and comparison to word alone | Shown | Exact record | Both see clear support | Unusable |
| ------------------------------------ | ----: | -----------: | ---------------------: | -------: |
| Birth, same                          |    48 |           39 |                     46 |        0 |
| Death, same                          |    48 |           36 |                     41 |        4 |
| Birth, changed or newly supplied     |    26 |            9 |                     10 |       14 |
| Death, changed or newly supplied     |    48 |            6 |                      6 |       36 |

A common nonplace was the field of a prize. The alternative word-only answers
received clear support in three of 13 birth and one of five death passages. Two
of 90 exact main answers in the sample had only indirect evidence. Some strongly
supported names miss the exact spelling. This deliberately stratified sample
cannot estimate overall precision without weighting. The [ratings](readings.tsv)
contain only content digests and codes.
