# Short English utterances and independent links

These are **2,044,152 English sentences** from the contributors to
[Tatoeba](https://tatoeba.org/en/downloads). They offer a useful check on the
Meaning of a whole Collection. Two different English rows may have a direct link
or share one or more translations. Can observations of English positions alone
recover that relationship?

We took the
[English export](https://downloads.tatoeba.org/exports/per_language/eng/) dated
26 December 2026. Tatoeba releases these data under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The English
source is `eng_sentences_detailed.tsv.bz2`. We keep its sentence ID and
contributor field alongside each tokenized line. Use those fields to
[credit contributors](https://en.wiki.tatoeba.org/articles/show/using-the-tatoeba-corpus)
when quoting their work. A sentence ID also gives its original URL, as in
[1296](https://tatoeba.org/en/sentences/show/1296). The other 17 files contain
only pairs of IDs. We used no text in another language.

## Rows and reference pairs

| Split | English rows |     Tokens | Distinct normalized forms |    Groups | Groups with links |
| ----- | -----------: | ---------: | ------------------------: | --------: | ----------------: |
| Train |    1,635,630 | 14,632,040 |                 1,629,151 | 1,362,442 |           160,158 |
| Dev   |      205,319 |  1,838,607 |                   204,738 |   170,885 |            19,944 |
| Test  |      203,203 |  1,822,542 |                   202,617 |   171,169 |            20,122 |

| Split | All linked pairs | Direct | Shared in ≥1 language | Shared in ≥2 languages | Direct and shared in ≥2 |
| ----- | ---------------: | -----: | --------------------: | ---------------------: | ----------------------: |
| Train |          402,359 | 98,475 |               346,844 |                116,458 |                  23,526 |
| Dev   |           50,678 | 12,427 |                43,595 |                 14,649 |                   2,972 |
| Test  |           44,167 | 12,051 |                37,201 |                 12,368 |                   2,649 |

The columns overlap. Each reference pair appears once. The two IDs 1296 and
837419, for instance, are linked directly and share translations in five of the
languages we checked.

1. Keep one row for every English ID with nonempty tokenized text. All rows
   qualified. Use the same [tokenizer](encyclopedia.py) as the article leads,
   including punctuation, normalizing curly apostrophes and preserving case.
   Separate English IDs can carry the same words.
2. Take direct English pairs from `eng-eng_links.tsv.bz2`, counting reciprocal
   links once. Of 122,974 pairs, 21 had at least one ID absent from the English
   export. Drop these. Of 5,665,504 links to other languages, 3,369 also lacked
   an English record and were excluded. For each of the other 16 files, two
   English IDs share a translation if both link to the **same** foreign ID.
   Count a language only once, even with multiple shared translations. The
   language codes are
   `cmn deu epo fin fra heb hun ita jpn nld pol por rus spa tur ukr`. The
   [manifest](tatoeba.sha256) fixes the subset. Further links outside these
   files may exist.
3. Connect all such pairs, even those with just one shared translation. Also
   connect equal word sequences after folding case and stripping punctuation,
   including punctuation inside a word. This keeps boundaries between tokens, so
   `can't` groups with `cant` and `can t` stays separate. Keep a whole connected
   component in one split. Use the smallest numeric English ID as its group ID.
   Hash its decimal spelling with [number](prepare.py). Remainders 0 and 1
   modulo 10 give development and test respectively. The other eight give
   training.
4. Use the English text alone to make observations about positions. Keep links,
   groups and authors separate for splitting and evaluation. A path through
   other rows does **not** by itself put a pair in the reference list.

Two sentences can share a translation that loses a distinction in English.
Differences of register, ambiguity and editing can also affect direct links.
Even many matching links need not be independent. The absence of a link leaves
the relationship unresolved. In particular, choosing between a linked pair and
an unlinked one measures agreement with this source.

## How representative is a pair?

The largest training component (1276) supplies 20,972 rows and 57,929 pairs,
14.40% of all training pairs. Development group 37162 supplies 2,415 rows and
6,467 pairs, 12.76% of development pairs. All other groups have at most 167
rows. On test the largest by rows has 78. Group 10207534 has the most test
pairs, 435 or 0.98%. Sampling groups before pairs or reporting equal weight per
group can change the question substantially.

A single owner, CK, accounts for 748,181 rows (36.60%). Amastan accounts for
220,679 (10.80%). There are 44,334 with missing owner, marked `\N`. Authors and
repeated sentence patterns can occur in multiple splits. A new group may still
differ from a training row in just one word.

## Reproduce

Use Python 3.12 or later and curl from the repository root. Allow about 67 MiB
for the original files, another 136 MiB for prepared files and roughly 1.1 GiB
of RAM during preparation on our run.

```sh
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.corpus.tatoeba --audit tmp/symbols/tatoeba
(cd tmp/symbols/tatoeba && sha256sum -c outputs.sha256)
python3 -m unittest ai.training.corpus.test_tatoeba
```

The script verifies cached or downloaded files against
[tatoeba.sha256](tatoeba.sha256). Tatoeba **replaces the exports each week**.
Exact replication needs the matching 18 archives in
`tmp/symbols/tatoeba/download/`. This repository includes their hashes only. For
a new study against a later export, give a **new** directory. Keep the resulting
`inputs.sha256` and `outputs.sha256` with the new results. Expect different
counts and assignments if links or group IDs change.

```sh
python3 -m ai.training.corpus.tatoeba --new-export tmp/symbols/tatoeba-later
python3 -m ai.training.corpus.tatoeba --audit tmp/symbols/tatoeba-later
```

In each directory, `train`, `dev` and `test` each have five UTF-8 files with no
headers. The first four are line-aligned in ascending numeric English ID order.

| Extension | Contents                                                                                                                    |
| --------- | --------------------------------------------------------------------------------------------------------------------------- |
| `.txt`    | One tokenized English row                                                                                                   |
| `.ids`    | Sentence ID                                                                                                                 |
| `.owners` | Contributor field                                                                                                           |
| `.groups` | Smallest ID in the connected component                                                                                      |
| `.links`  | Four tab-separated integers giving lower ID, higher ID, direct link (0 or 1), number of languages with a shared translation |

The audit found no normalized spelling or recorded pair split across groups. As
a separate check, we rebuilt the reference pairs in SQLite. We joined each
language file to itself on equal translation ID, kept distinct ordered pairs of
available English IDs with the lower ID first, then counted the files supporting
each pair. We added the direct links separately. Both set differences with the
saved four-column labels were empty across all 497,204 pairs.

The fifteen outputs agreed byte for byte on Python 3.12 and 3.14. The SHA-256 of
`outputs.sha256`, whose lines are ordered by filename, is
`4b75b1397cebd296bba66d7c12b255770901be6c0c4c179adeb4fc1a252e41b0`.
