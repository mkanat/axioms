# Paired factual questions

Each row asks two questions about one English Wikipedia article title. Use the
same title, including any disambiguation, for both questions. Read the files as
UTF-8, tab-separated, with a header. Apply the encyclopedia
[tokenizer](../../corpus/encyclopedia.py) to compare stored titles and answers
with corpus text.

| Domain      | `first`         | `second`                       |
| ----------- | --------------- | ------------------------------ |
| `elements`  | Chemical symbol | Atomic number                  |
| `films`     | Director        | Release year                   |
| `novels`    | Author          | Original book publication year |
| `composers` | Birth year      | Death year                     |
| `people`    | Birth year      | Death year                     |

## Reference sources

- Element symbols and atomic numbers come from the Symbol and Z columns of the
  [CIAAW table](https://www.ciaaw.org/atomic-weights.htm).
- The
  [British Film Institute’s 2012 directors’ poll](https://www.bfi.org.uk/sight-and-sound/polls/greatest-films-all-time/directors-100-best)
  gives directors and release years.
- [Robert McCrum’s list in The Guardian](https://www.theguardian.com/books/2015/aug/17/the-100-best-novels-written-in-english-the-full-list)
  gives authors and publication years.
  [Brian Kunde’s list at Stanford](https://web.stanford.edu/~bkunde/best/bl-ctitl.htm)
  provides a cross-check for overlapping works.
- Composer dates come from
  [Princeton University Press, table 1.1](https://assets.press.princeton.edu/chapters/s7612.pdf#page=11)
  and
  [a compilation hosted by the University of Portland](https://faculty.up.edu/ainan/cem/composers2004.pdf),
  with additional checks against
  [Synfonia’s timeline](https://synfonia.org.uk/composer-timeline/).
- Each prime minister's dates agree in both the
  [UK government profiles](https://www.gov.uk/government/history/past-prime-ministers)
  and the
  [Normandy Historians table](https://normandyhistorians.co.uk/downloads/prime-ministers.pdf).
- Visual artists' dates come from the
  [Milwaukee Art Museum](https://mam.org/exhibitions/degas-to-picasso/artists.html)
  and the Museum of Modern Art's artist lists for
  [exhibition 285](https://www.moma.org/artists/?exhibition_id=285) and
  [exhibition 3225](https://www.moma.org/artists/?exhibition_id=3225).

## Selection and scope

Each of the four original domains has eight labeled rows in `*.demos.tsv` and 30
further titles in `*.queries.tsv`, sorted by Unicode code point. The
corresponding `*.answers.tsv` uses the same title order. Each reference answer
is a single spelling of at most five tokens. The year fields use decimal digits.
Names retain diacritics and use periods for initials.

Selection used the external lists and the title index of the 2023-11-01 English
Wikipedia training split. Each of the 212 distinct titles across the original
panel and follow-up occurs exactly once in that index after tokenization. The
panel builder did not inspect article text or model outputs. A title match alone
gives no guarantee that an article's opening paragraph contains either answer.

The panel includes all 38 of the 118 elements whose names matched training
titles, allowing the `(element)` qualifier. The remaining domains are hand
selections of familiar works and composers with identifiable titles, dates and
short labels. This sample supports comparisons on the same subjects and does not
estimate accuracy for a random Wikipedia article.

Within each domain, neither answer field for a held-out subject repeats any
complete demonstration answer from either field. A year may recur across
domains. No answer shares a whole token with its own title after case folding.
Each composer has two four-digit answers, so the form of the answer alone cannot
identify which date was requested.

## Transfer to other occupations

The follow-up uses `composers.demos.tsv` unchanged. Data rows 1–30 of
`people.queries.tsv` are British prime ministers. Rows 31–60 are visual artists.
Each group is sorted by title, and `people.answers.tsv` follows the same order.
These 60 subjects are new to the panel. Both years for every subject are absent
from both columns of the eight composer demonstrations. This gives 60 additional
paired comparisons without any examples from the two new occupations.

## Blind scoring

The demonstration and query files were available for prediction. The answer
files were prepared separately. For each of the two runs, the experimenter
recorded a SHA-256 digest of the forward predictions before receiving that run's
answers. The reference answers are public for subsequent runs.
