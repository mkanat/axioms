# From a work to its creator's life dates

Each query gives a work's English Wikipedia title, including any disambiguation.
For a novel, identify the author. For a film, identify the director. Give the
birth and death years of that person. A year in a film title identifies the
production.

Each UTF-8, tab-separated file has a header and 30 data rows in Unicode title
order. The `*.queries.tsv` files contain only `title`. The `*.answers.tsv` files
add `person`, `birth`, and `death` in the same order. Each answer uses a single
public name and two four-digit years. Names preserve diacritics and periods
after initials. The [encyclopedia tokenizer](../../corpus/encyclopedia.py)
separates those periods. Twelve authors and four directors have names longer
than two tokens. The longest names span five tokens.

## Selection and coverage

The panel builder handpicked familiar novels and films with a single credited
author or director who had died by the 2023 training snapshot. For a translated
novel the credit goes to the original author. The 60 works and 60 creators are
all distinct. None appeared as a subject or creator in the
[earlier panel](../../relations/panel/README.md). Neither life date appears in
either year column of the eight
[composer demonstrations](../../relations/panel/composers.demos.tsv). No work
shares a token with its creator's name after case folding.

The builder used external references and the title index of the 2023-11-01
English Wikipedia training split, without reading article bodies or model
outputs. Each work title occurs exactly once in that index after tokenization.
The builder froze the answers before checking whether each reference name also
matched a training title. All 60 rows remain in the panel.

| Domain | Work titles | Names matching one title | Names with no match |
| ------ | ----------- | ------------------------ | ------------------- |
| Novels | 30          | 19                       | 11                  |
| Films  | 30          | 21                       | 9                   |

A matching string does not establish that the title refers to the intended
person or that either article states the requested facts. A missing name could
reflect a different spelling or a disambiguation. Exact scoring can also miss
valid alternatives such as initials in place of given names. This sample favors
older books and films with well-documented credits. Its results do not estimate
performance on a random Wikipedia article.

## Blind scoring

The experimenter received the queries first and recorded the SHA-256 digest of
the predictions for all 60 works before receiving the answer files and source
list. The reference labels are public for subsequent runs.

| File                 | SHA-256                                                            |
| -------------------- | ------------------------------------------------------------------ |
| `novels.answers.tsv` | `3284d5581dd3243c563369764a9d745f60338544f00f8058b84380693ff6c201` |
| `films.answers.tsv`  | `06e37c20f7d89c5a2a58e4b856bc114b4ef55a77eaf68627c98bb7ea7b644d5f` |
| `predictions.jsonl`  | `f618b05cb140cf2ab4d6dda137364202726d4bda3b1cd54004a9e72975845751` |

## Sources in query order

The novel links point to Project Gutenberg catalogue records. The Author field
identifies the writer and supplies the life dates. For _Anne of Green Gables_
the label expands L. M. to Lucy Maud as given in that field. Film links point to
the _Senses of Cinema_ Great Directors profiles, which give life dates and
discuss or list the films. The Criterion Collection also confirms the credits
for [M](https://www.criterion.com/films/558-m),
[The Decameron](https://www.criterion.com/films/28105-the-decameron),
[The Marriage of Maria Braun](https://www.criterion.com/films/592), and
[Ugetsu](https://www.criterion.com/films/369-ugetsu).

| Novel                                   | Author                      |
| --------------------------------------- | --------------------------- |
| [A Study in Scarlet][n01]               | Arthur Conan Doyle          |
| [Anne of Green Gables][n02]             | Lucy Maud Montgomery        |
| [Around the World in Eighty Days][n03]  | Jules Verne                 |
| [Great Expectations][n04]               | Charles Dickens             |
| [Heidi][n05]                            | Johanna Spyri               |
| [Les Misérables][n06]                   | Victor Hugo                 |
| [Little Women][n07]                     | Louisa May Alcott           |
| [Madame Bovary][n08]                    | Gustave Flaubert            |
| [Mansfield Park][n09]                   | Jane Austen                 |
| [Middlemarch][n10]                      | George Eliot                |
| [O Pioneers!][n11]                      | Willa Cather                |
| [Peter and Wendy][n12]                  | J. M. Barrie                |
| [Tarzan of the Apes][n13]               | Edgar Rice Burroughs        |
| [The Adventures of Pinocchio][n14]      | Carlo Collodi               |
| [The Adventures of Tom Sawyer][n15]     | Mark Twain                  |
| [The Great Gatsby][n16]                 | F. Scott Fitzgerald         |
| [The History of Henry Esmond][n17]      | William Makepeace Thackeray |
| [The Jungle][n18]                       | Upton Sinclair              |
| [The Lair of the White Worm][n19]       | Bram Stoker                 |
| [The Last of the Mohicans][n20]         | James Fenimore Cooper       |
| [The Man Who Was Thursday][n21]         | G. K. Chesterton            |
| [The Mysterious Affair at Styles][n22]  | Agatha Christie             |
| [The Phantom of the Opera (novel)][n23] | Gaston Leroux               |
| [The Portrait of a Lady][n24]           | Henry James                 |
| [The Red Badge of Courage][n25]         | Stephen Crane               |
| [The Sorrows of Young Werther][n26]     | Johann Wolfgang von Goethe  |
| [The Tenant of Wildfell Hall][n27]      | Anne Brontë                 |
| [The War of the Worlds][n28]            | H. G. Wells                 |
| [Uncle Tom's Cabin][n29]                | Harriet Beecher Stowe       |
| [War and Peace][n30]                    | Leo Tolstoy                 |

| Film                                  | Director                        |
| ------------------------------------- | ------------------------------- |
| All About Eve                         | [Joseph L. Mankiewicz][f01]     |
| An American in Paris (film)           | [Vincente Minnelli][f02]        |
| Battleship Potemkin                   | [Sergei Eisenstein][f03]        |
| Casablanca (film)                     | [Michael Curtiz][f04]           |
| Charulata                             | [Satyajit Ray][f05]             |
| Duck Soup (1933 film)                 | [Leo McCarey][f06]              |
| High Noon                             | [Fred Zinnemann][f07]           |
| His Girl Friday                       | [Howard Hawks][f08]             |
| Intolerance (film)                    | [D. W. Griffith][f09]           |
| M (1931 film)                         | [Fritz Lang][f10]               |
| Midnight Cowboy                       | [John Schlesinger][f11]         |
| My Fair Lady (film)                   | [George Cukor][f12]             |
| Nashville (film)                      | [Robert Altman][f13]            |
| On the Waterfront                     | [Elia Kazan][f14]               |
| Roman Holiday                         | [William Wyler][f15]            |
| Rome, Open City                       | [Roberto Rossellini][f16]       |
| Scream (1996 film)                    | [Wes Craven][f17]               |
| Stalker (1979 film)                   | [Andrei Tarkovsky][f18]         |
| The Decameron (film)                  | [Pier Paolo Pasolini][f19]      |
| The Discreet Charm of the Bourgeoisie | [Luis Buñuel][f20]              |
| The Last Emperor                      | [Bernardo Bertolucci][f21]      |
| The Leopard (1963 film)               | [Luchino Visconti][f22]         |
| The Maltese Falcon (1941 film)        | [John Huston][f23]              |
| The Manchurian Candidate (1962 film)  | [John Frankenheimer][f24]       |
| The Marriage of Maria Braun           | [Rainer Werner Fassbinder][f25] |
| The Rules of the Game                 | [Jean Renoir][f26]              |
| The Sound of Music (film)             | [Robert Wise][f27]              |
| The Third Man                         | [Carol Reed][f28]               |
| The Wages of Fear                     | [Henri-Georges Clouzot][f29]    |
| Ugetsu                                | [Kenji Mizoguchi][f30]          |

[n01]: https://www.gutenberg.org/ebooks/244
[n02]: https://www.gutenberg.org/ebooks/45
[n03]: https://www.gutenberg.org/ebooks/103
[n04]: https://www.gutenberg.org/ebooks/1400
[n05]: https://www.gutenberg.org/ebooks/1448
[n06]: https://www.gutenberg.org/ebooks/135
[n07]: https://www.gutenberg.org/ebooks/514
[n08]: https://www.gutenberg.org/ebooks/2413
[n09]: https://www.gutenberg.org/ebooks/141
[n10]: https://www.gutenberg.org/ebooks/145
[n11]: https://www.gutenberg.org/ebooks/24
[n12]: https://www.gutenberg.org/ebooks/16
[n13]: https://www.gutenberg.org/ebooks/78
[n14]: https://www.gutenberg.org/ebooks/500
[n15]: https://www.gutenberg.org/ebooks/74
[n16]: https://www.gutenberg.org/ebooks/64317
[n17]: https://www.gutenberg.org/ebooks/9530
[n18]: https://www.gutenberg.org/ebooks/140
[n19]: https://www.gutenberg.org/ebooks/1188
[n20]: https://www.gutenberg.org/ebooks/27681
[n21]: https://www.gutenberg.org/ebooks/1695
[n22]: https://www.gutenberg.org/ebooks/863
[n23]: https://www.gutenberg.org/ebooks/175
[n24]: https://www.gutenberg.org/ebooks/2833
[n25]: https://www.gutenberg.org/ebooks/73
[n26]: https://www.gutenberg.org/ebooks/2527
[n27]: https://www.gutenberg.org/ebooks/969
[n28]: https://www.gutenberg.org/ebooks/36
[n29]: https://www.gutenberg.org/ebooks/203
[n30]: https://www.gutenberg.org/ebooks/2600
[f01]: https://www.sensesofcinema.com/2005/great-directors/mankiewicz/
[f02]: https://www.sensesofcinema.com/2004/great-directors/minnelli/
[f03]: https://www.sensesofcinema.com/2017/great-directors/sergei-eisenstein/
[f04]: https://www.sensesofcinema.com/2022/great-directors/curtiz-michael/
[f05]: https://www.sensesofcinema.com/2002/great-directors/ray/
[f06]: https://www.sensesofcinema.com/2002/great-directors/mccarey/
[f07]: https://www.sensesofcinema.com/2004/great-directors/zinnemann/
[f08]: https://www.sensesofcinema.com/2002/great-directors/hawks/
[f09]: https://www.sensesofcinema.com/2006/great-directors/griffith/
[f10]: https://www.sensesofcinema.com/2002/great-directors/lang/
[f11]: https://www.sensesofcinema.com/2003/great-directors/schlesinger/
[f12]: https://www.sensesofcinema.com/2004/great-directors/cukor/
[f13]: https://www.sensesofcinema.com/2005/great-directors/altman/
[f14]: https://www.sensesofcinema.com/2016/great-directors/elia-kazan/
[f15]: https://www.sensesofcinema.com/2005/great-directors/wyler/
[f16]: https://www.sensesofcinema.com/2002/great-directors/rossellini/
[f17]: https://www.sensesofcinema.com/2022/great-directors/craven-wes/
[f18]: https://www.sensesofcinema.com/2002/great-directors/tarkovsky/
[f19]: https://www.sensesofcinema.com/2002/great-directors/pasolini/
[f20]: https://www.sensesofcinema.com/2005/great-directors/bunuel/
[f21]: https://www.sensesofcinema.com/2004/great-directors/bertolucci/
[f22]: https://www.sensesofcinema.com/2018/great-directors/luchino-visconti/
[f23]: https://www.sensesofcinema.com/2019/great-directors/huston-john/
[f24]: https://www.sensesofcinema.com/2006/great-directors/frankenheimer/
[f25]: https://www.sensesofcinema.com/2002/great-directors/fassbinder/
[f26]: https://www.sensesofcinema.com/2003/great-directors/renoir/
[f27]: https://www.sensesofcinema.com/2020/great-directors/wise-robert/
[f28]: https://www.sensesofcinema.com/2003/great-directors/reed/
[f29]: https://www.sensesofcinema.com/2005/great-directors/clouzot/
[f30]: https://www.sensesofcinema.com/2002/great-directors/mizoguchi/
