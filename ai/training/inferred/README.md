# Can we finish a description without Wikipedia's titles?

> The art of folding paper is called **origami**
>
> The art of beautiful handwriting is called **calligraphy**

Both names came from the openings of training abstracts. We removed the title
file from the inputs to two existing procedures.
[Definitions](../definitions/README.md) uses the name of a page whose lead
shares positions with the question. [Subjects](../subjects/README.md) can
instead look up a name in the question and find a different name in its lead.
Can we supply the names ourselves?

## Change one input

Use the [Structured English Wikipedia](../corpus/README.md) snapshot alone. The
training material contains 7,024,915 whole abstracts. It already tells us where
each article starts. The [boundary experiment](../boundaries/README.md) compared
the variety of immediate left and right neighbors in columns +2 through +4 from
Start. Every sixteenth training lead, starting at row zero, gave four markers,
`is`, `was`, comma and `may`. Skip the most common opener (`the`), then keep one
to sixteen Masses up to the first of those markers. A missing boundary gives an
empty heading. We applied this to **every** training article. We also tried the
eight markers from that experiment.

Write the proposed headings in original case in a parallel file. Keep the same
training text, positions, uppercase counts and row order. Pass these to the
original [Corpus](../definitions/run.py), [Text](../subjects/run.py) and
[prediction code](../subjects/study.py). Both procedures allow one to four
alphanumeric Masses after folding case and stripping a final parenthesized
qualifier. A proposal can have several words without being given a length. The
available answers are still restricted to eligible headings.

- Definitions takes up to four relatively rare origins from the question. It
  counts shared Masses, their placement near Start and corroboration in leads
  reached from names in the question. We use its `combined` choice.
- Subjects uses the same answer unless a capitalized subject and a possible name
  in its first 160 positions meet the original tests, including a witness after
  at least the final two prompt Masses. We use `primary`.
- The free continuation control has access to the same text and positions. It
  gets credit if the continuation begins with the whole reference. The name
  procedures must match the entire reference after folding case.

## What did we recover?

The [initial prompts](../completion/prompts.tsv) and
[replication](../completion/replication.tsv) give 120 development questions
after excluding prose. [Fresh](../definitions/fresh.tsv) was a test for
Definitions and part of development for Subjects. To keep the distinction, score
Definitions on the 120 and Fresh. Score Subjects on
[Atlas](../subjects/atlas.tsv) and [Plain](../subjects/plain.tsv). These are
existing written questions. This comparison reuses them. We saved predictions
from the inferred headings before comparing with supplied training titles. The
counts include all failures.

| Headings                            | Dev /120 | Fresh /100 | Atlas /100 | Plain /60 | Fresh subset /60 |
| ----------------------------------- | -------: | ---------: | ---------: | --------: | ---------------: |
| First Mass                          |        0 |          1 |          4 |         0 |                1 |
| Two after skipping the modal opener |        4 |          2 |          4 |         0 |                1 |
| One, then continue through capitals |        3 |          5 |          9 |         0 |                3 |
| Four markers                        |       17 |         15 |          9 |         4 |                9 |
| Eight markers                       |       18 |         13 |          6 |         3 |                9 |
| Four markers with rows rotated      |        0 |          0 |          0 |         0 |                0 |
| Free continuation                   |        4 |          6 |          5 |         0 |                3 |
| Supplied titles                     |       27 |         18 |         17 |         7 |                8 |

Capitals also skip the modal opener. All three paired panels give neighboring
prefixes the same ending but ask for different answers. We counted each answer a
second time against its partner's reference. With four markers, Fresh had two
crossed hits and three entirely right pairs out of 50. Atlas and Plain had no
crossed hits and two of 50 and one of 30 entirely right pairs respectively. The
free continuation had five crossed hits on Fresh.

The last column [drops a whole pair](../definitions/compare.py) if either prefix
or reference appeared in development or either prefix followed by its reference
appeared anywhere in training. These 30 pairs still include familiar names. Four
markers got nine answers right, including two complete pairs, with zero crossed
hits. All nine joined an answer to three final prompt Masses it had never
followed. Four did so even for the final Mass alone. Supplied titles got eight
right, one complete pair and zero crossed. A difference of one here gives little
basis for preferring one procedure.

## Where do the headings come from?

The four-marker rule proposed 6,762,259 nonempty headings. Before the length and
punctuation test, 1,262,019 had one Mass, 2,348,852 had two, 1,266,001 had
three, 653,897 had four and 1,231,490 were longer. The remaining 262,656
articles had no proposal. Comparing with the supplied titles afterwards gave
3,630,481 whole matches with case folded.

| Following Mass | Proposals |  Eligible | Same eligible name on that page |
| -------------- | --------: | --------: | ------------------------------: |
| `is`           | 4,139,189 | 3,373,656 |                       2,465,438 |
| `was`          | 1,391,268 |   993,330 |                         661,539 |
| `,`            |   936,943 |   559,130 |                         300,272 |
| `may`          |   294,859 |   256,317 |                         230,259 |
| Total          | 6,762,259 | 5,182,433 |                       3,657,508 |

Taking off a qualifier can create an eligible name even where the full titles
differ. The inferred inventory held 4,300,089 distinct eligible names. Rotating
the entire list by 3,512,457 rows preserved the inventory, the number of
occurrences of each name and the distribution of lengths. Only **one** eligible
heading then matched its page's supplied name. All four question panels fell to
zero correct. Which article bears the name matters.

Four markers provided the reference as an eligible answer on 113 development, 94
Fresh, 88 Atlas and 53 Plain questions. Most misses happened even with the right
answer available. On Fresh, 24 references were among the first five proposals.
The 15 winners included three multiword answers. All 15 formed previously unseen
whole continuations. Thirteen were new even after the last three Masses, five
after the last one. The two prompts ending `was assassinated by a man named`
yielded `John Wilkes Booth` and `Nathuram Godse`. Both names were new after
`named`.

The supplied-title run reproduced all three original Subjects files byte for
byte and the first Definitions answer on every Fresh question. Compare the same
questions with four markers. A gain means only the inferred run got it, a loss
only the supplied run. In the final column we checked how many inferred hits
used an article bearing the same short name in Wikipedia. For Subjects this is
the article looked up, which can differ from the answer.

| Panel       | Both right | Gain | Loss | Loss with answer unavailable | Same short name |
| ----------- | ---------: | ---: | ---: | ---------------------------: | --------------: |
| Development |         15 |    2 |   12 |                            2 |           14/17 |
| Fresh       |         11 |    4 |    7 |                            0 |           13/15 |
| Atlas       |          7 |    2 |   10 |                            2 |             4/9 |
| Plain       |          1 |    3 |    6 |                            1 |             4/4 |

Every gain used an answer that was already an eligible supplied name somewhere.
The connection to a particular article could change. Across the 28 inferred hits
outside development, 16 winning headings ended immediately before `is`, six
before a comma, four before `was` and two before `may`.

- For the study of insects the winning article was `Timeline of entomology`,
  beginning `Entomology , the scientific study of insects`. For the question
  about Gandhi, the heading `Nathuram Godse` came from the opening of
  `Godse ( disambiguation )`. Those two names accounted for the two Fresh wins
  with a different short name on the source page.
- The two other Fresh gains used the correctly recovered `Sodium` and `Iron`
  pages. The supplied procedure gave `sn1 reaction` for both.
- The inferred answers `a triangle`, `a barometer` and `a heart` included an
  extra Mass. They count as misses. For both the second and the third planet the
  system chose `Earth`. Only one answer counted.
- `Frank Lloyd Wright` and `Rick Riordan` were absent as eligible inferred
  names. Atlas returned `Frank Lloyd` and `Rick` respectively. Only one distinct
  reference across all panels, `frederic auguste bartholdi`, never appeared in
  that spelling in the leads.

## What if many articles start with the same name?

These are **exploratory** changes prompted by the first results. Among the
inferred names, 312,007 belonged to multiple leads. Definitions can use all
their leads as evidence for an answer. For a lookup by name it takes the last
unqualified page or, failing that, the first qualified page. Subjects creates an
additional list of literal spellings for other pages, allowing a case match to
override that lookup. When many headings share the exact same spelling, this can
send the reader to the penultimate one even if the default has that spelling
too.

Every Atlas question identified a subject, and 85 had more than one lead for it.
In 64 cases some such lead held the whole answer in its first 160 Masses. Here
we changed only the choice of lead. The underlying description ranking,
available names and alternative answer selection stayed fixed.

| Subject lookup                                     | Lead changed /100 | Lead contains answer | Hits | Both /50 | Crossed |
| -------------------------------------------------- | ----------------: | -------------------: | ---: | -------: | ------: |
| Original literal override                          |                 0 |                   22 |    9 |        2 |       0 |
| Keep the default when it already matches literally |                81 |                   53 |   18 |        5 |       0 |
| Ignore the literal override altogether             |                81 |                   53 |   18 |        5 |       0 |
| Prefer leads sharing other prompt Masses           |                62 |                   45 |   15 |        4 |       0 |

The second and third rows produced identical outputs on Atlas. The fourth
compares shared rare origins outside the subject in the first 160 and again in
the first 20 Masses, then all other shared prompt Masses, keeping the original
choice on a tie if possible. The corrected literal comparison gained ten correct
answers and lost one. All 18 hits came from reading the selected lead. Plain had
no original switches to a subject lead.

For the question about Prague, the original lookup reached a 2006 film. The
correction reached the city and gave `Vltava`. It also switched from the CN
Tower in Edmonton to the CN Tower in Toronto. For `Fidelio` the original lookup
reached a disambiguation page which explicitly named the composer. The corrected
lookup reached the opera itself and chose `German`. Against supplied headings
the corrected run shared 14 successes, gained four and lost three. Both choices
found the answer in 53 subject leads.

We also changed the mapping for **both** procedures. In a collision, prefer the
lead with more later repetitions of the inferred name in its first 160 Masses,
or prefer the strongest marker by neighbor variety. Keep the original choice on
ties where possible, then prefer the later row. These changed 165,948 and 55,999
default lookups respectively. A separate control let only one lead per name
contribute evidence and disabled all spelling overrides.

| Handling of repeated names      | Dev | Fresh | Atlas | Plain |
| ------------------------------- | --: | ----: | ----: | ----: |
| Original                        |  17 |    15 |     9 |     4 |
| Prefer repetitions              |  15 |    16 |    12 |     4 |
| Prefer strongest marker         |  16 |    14 |     8 |     4 |
| One lead, chosen by repetitions |   9 |    11 |    14 |     3 |
| One lead, default               |   6 |    10 |    18 |     4 |

Keeping just one lead discards useful evidence for descriptions. The Atlas
improvement with one default lead is attainable by changing the literal lookup
alone. The position of a lead in the source file is an uncontrolled influence
here. These exploratory counts need new questions for confirmation.

## Reproduce

Use Python 3.12 or later in the repository root. Prepare the Structured data as
in the [corpus instructions](../corpus/README.md). Build the position index and
interior case counts once if absent.

```sh
python3 -m ai.training.completion.build_large structured
python3 -m ai.training.subjects.case structured
```

First use the training leads alone. These commands create local headings and
links to the existing shared text, index and case data under
`tmp/symbols/inferred/`. Each prediction file contains prompts and proposed
answers. The development file includes Fresh as its last 100 rows for
compatibility with Subjects. The report separates the panels again.

```sh
python3 -m ai.training.inferred.prepare
python3 -m ai.training.inferred.predict edge eight first fixed2 case rotated
python3 -m ai.training.inferred.report edge eight first fixed2 case rotated
python3 -m ai.training.inferred.audit edge eight
python3 -m ai.training.inferred.predict edge --prompt 'The art of folding paper is called'
```

To repeat the exploratory collision comparisons, keep using inferred headings.

```sh
python3 -m ai.training.inferred.predict repeat pivot single last
python3 -m ai.training.inferred.report repeat pivot single last
python3 -m ai.training.inferred.audit repeat pivot single last
python3 -m ai.training.inferred.context
```

Only now open the supplied training titles for the direct comparison and audit.
The last two commands read the actual article titles and trace results back to
their source. Each `links.tsv` includes the page ID and lead opening for each
recorded witness. We recheck winning ranks for every direct hit and for every
Fresh question. A switched answer records its subject page.

```sh
python3 -m ai.training.inferred.predict supplied
python3 -m ai.training.inferred.audit supplied
python3 -m ai.training.inferred.report supplied
python3 -m ai.training.inferred.shapes
python3 -m ai.training.inferred.compare edge eight repeat pivot single last
python3 -m unittest discover -s ai/training/inferred
```
