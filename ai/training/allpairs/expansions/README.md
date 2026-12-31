# Can two different lengths teach a recurring relationship?

The English training rows contain `to be sharpened` and `sharpening` after the
same words about pencils. Another pair has `to be painted` and `painting` after
the same words about a gate. Align the **relationships**. Both keep `to be` on
the long side, copy the start of the last word and exchange `ed` for `ing`.
There are 17 distinct copied beginnings. This proposes **to be sorted →
sorting**, although the entire three-word input was absent from training. Two
translations connect the held-out English rows about index cards.

These are excerpts from [Tatoeba contributors](../../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/), with case
folded. The pencil pair comes from
[ravensfeather](https://tatoeba.org/en/sentences/show/9855819) and
[CK](https://tatoeba.org/en/sentences/show/17299), the gate pair from CK
[here](https://tatoeba.org/en/sentences/show/12281067) and
[here](https://tatoeba.org/en/sentences/show/56638), and the index cards from
sundown [here](https://tatoeba.org/en/sentences/show/9960699) and
[here](https://tatoeba.org/en/sentences/show/9960700).

## Discovery

Use only case-folded English training text, retaining punctuation. No links,
dictionary, given exchanges or grammar. As in the
[unlinked exchanges](../../rephrase/exchanges.py), align both edges of every
eligible interval. Require identical complete exterior sequences with at least
three words beginning with letters. Allow one to three words inside, each
beginning with a letter. Skip frames with over four distinct occupants. Compare
every two- or three-word Collection with every single word in the same frame
except its own members. Keep the two train line numbers and start column for
each distinct witness. I verified all 408,185 witnesses by literal substitution
and checked uniqueness. They supply 207,459 distinct possible exchanges.

Extend [Mass and Collection alignment](../../../symbols.md) and the
[earlier spelling transfer](../../rephrase/families.py) by comparing **each
member** of a Collection with the single Mass. Keep their longest common
beginning of at least two characters. Use the Collection with that member blank,
together with both remaining endings, as a new origin. There are 8,405 distinct
blanked Collections with some evidence and 1,076 combinations of blanked
Collection and endings with at least two different beginnings.

Supply a Collection and ask for one Mass. Apply each fitting change, requiring
two other beginnings under that origin, excluding the proposed beginning. The
result must be a known training word distinct from each member. Choose the
output with the most supporting beginnings under any one rule. Predictions never
count as witnesses. This is one step of reuse. **Irregular pairs such as young
cat → kitten cannot pass the spelling requirement.** Their direct exchanges
remain eligible for retrieval.

## Test

The [plan](plan.md) records development work, corrections and a secondary
fallback comparison. Previous [studies](../../demonstrated/README.md) used these
test components. Strip common left then right ends from each linked pair. Keep
changes with the same occupant restrictions as above and no exterior
restrictions. Supply only the longer interval. Score exact recovery of the
shorter one. D uses direct links. I uses pairs without a direct link sharing
translations in at least two languages. Channels can repeat a change. Links can
lose distinctions, especially in I. A miss can make sense. The system receives
the location of the change and knows the required length.

Retrieve chooses the unit sharing the most distinct eligible exteriors. Family
uses the new origin whenever possible and otherwise retrieves. Pool and
Frequency have exactly the same family choices and fallback. Pool ranks by the
number of other beginnings supporting the change anywhere at that position and
width, ignoring the other members. Frequency uses only training occurrences of
the output. All ties use frequency then lexical order.

| Weight               | Cases | Retrieve | Family | Pool | Frequency | Family gains / losses vs Retrieve |
| -------------------- | ----: | -------: | -----: | ---: | --------: | --------------------------------: |
| D distinct exchanges |   314 |      171 |    173 |  149 |       162 |                           30 / 28 |
| I distinct exchanges |   869 |      360 |    348 |  314 |       315 |                           66 / 78 |
| D linked pairs       | 1,776 |    1,549 |  1,444 |  928 |     1,416 |                          79 / 184 |
| I linked pairs       | 1,520 |      866 |    737 |  678 |       683 |                          83 / 212 |

Retrieval had a candidate on 252 D and 682 I types. Family rules applied on 157
and 369. Either inventory contained the target on 239 and 589. On the 63 D and
174 I types with competing family choices, Family gained/lost 24/0 and 38/4
against Pool, 19/8 and 43/10 against Frequency. This isolates the ranking on a
common inventory. Frequency also benefits from family discovery.

**Overriding direct evidence was costly.** The general change that suggests
`a trip → trips` also changes `a man` to `mans`, displacing the linked
`someone`. Trying Family only when retrieval abstains adds 10 D and 23 I types
(one pair each) without displacing any retrieved result. This secondary test
says little about false proposals where no replacement was requested.

## Which exchanges were really new?

Audit literal exterior matches anywhere in training, including short and crowded
frames. The following types had none. Offered counts types with a family
proposal. Reachable counts targets in that inventory. Rules counts distinct
winning rules among successes, taking the first maximal witness on a tie for the
same word.

| Channel | Types | Target seen as a word | Offered | Reachable | Family | Pool | Frequency | Rules |
| ------- | ----: | --------------------: | ------: | --------: | -----: | ---: | --------: | ----: |
| D       |    62 |                    45 |      10 |         8 |      8 |    8 |         8 |     3 |
| I       |   193 |                   187 |      52 |        28 |     24 |   20 |        16 |    18 |

Seven new D hits are contractions. Restricting both sides to alphabetic words
leaves **1/38 D and 23/172 I**. A later member supplied one D and 23 I successes
overall. Where even the input Collection was absent, Family recovered 0/13 D and
6/28 I. A new exchange can still share training templates, authors and closely
related spellings.

For [Amastan's](https://tatoeba.org/en/sentences/show/1662359) `is dyeing` and
[CK's](https://tatoeba.org/en/sentences/show/4495405) `dyes`, the Collection was
absent. Under `is ___`, changing `ing` to `s` led deleting `ing` by 78
beginnings to 3. Pool reversed that to 85 against 112 and chose `dye`, as did
Frequency. Three shared translation languages support `dyes`. The difference in
aspect illustrates why the evidence cannot establish identical Meaning.

## How many independent examples?

This **post-test** check uses contributor metadata. The 314 D and 869 I
exchanges involve only 301 and 786 distinct input Collections. For unseen
exchanges, 63 D pairs span 56 components and 202 I pairs span 175. The eight D
hits span eight components and eight distinct inputs. The 26 I pair hits span 24
components and 24 distinct inputs. Even these components share owners and
templates. CK appears on 1,389 of 1,776 D pairs and 925 of 1,520 I pairs. Among
novel hits CK appears on five D and eleven I pairs, and sundown on ten I pairs.

Exclude any test pair with CK on either side, retaining unknown owners. Keep the
original novelty test and count distinct surviving exchanges. Remove CK from
training as well, rebuild frame eligibility from the remaining 1,037,744 rows
and repeat the same methods.

| Test without CK | Types | Family, original training | Family, reduced training | Gains / losses from reducing | Retrieve, reduced training |
| --------------- | ----: | ------------------------: | -----------------------: | ---------------------------: | -------------------------: |
| D               |   153 |                        78 |                       83 |                        7 / 2 |                         80 |
| I               |   404 |                       166 |                      177 |                       19 / 8 |                        166 |
| D unseen        |    42 |                         3 |                        3 |                        0 / 0 |                          0 |
| I unseen        |   103 |                        15 |                       16 |                        2 / 1 |                          0 |

The narrow transfer survives this removal. Removing rows can admit previously
crowded frames and alter rankings. The small hit sets and recurring rules
support examples of transfer, with little basis to estimate how widely they
generalize.

## Reproduce

After [Tatoeba preparation](../../corpus/tatoeba.md), run from the repository
root.

```sh
python3 -m unittest ai.training.allpairs.expansions.test_run
python3 -m ai.training.allpairs.expansions.discover
python3 -m ai.training.allpairs.expansions.run dev
python3 -m ai.training.allpairs.expansions.run test
python3 -m ai.training.allpairs.expansions.breadth
python3 -m ai.training.allpairs.expansions.without
python3 -m ai.training.allpairs.expansions.audit
```

Under `tmp/symbols/allpairs/expansions/`, `frames.tsv` gives Collection, unit,
two one-based train lines and zero-based start. Split traces give exposures,
unrestricted match flag, choices, option count and chosen rule.
[Counts](counts.txt) includes all printed test groups after the training
summary. First, best, broad and common correspond to Retrieve, Family, Pool and
Frequency. All groups count types except rows. Initial and later subdivide
unseen types with a rule.
