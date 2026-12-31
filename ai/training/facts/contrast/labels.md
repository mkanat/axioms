# What the two names refer to

We used the last 30 rows of the [first answer file](../../phrasing/answers.tsv)
and the last 25 of the [second](../../phrasing/descriptions/answers.tsv). Each
row has a capital, a different largest city and a URL for each. The 110 answers
give 109 spellings. Both Maine and Oregon have `Portland`. The score tests the
string. It cannot tell which Portland supplied a witness.

All 55 places have already been used with **both** labels. 32 also occur in the
[old state panel](../states.tsv) and 12 in the
[old country panel](../probes.tsv). Of those 44, 42 retain the old capital
spelling. This test has `Saint Paul` and `Washington, D.C.` where the earlier
one used `St. Paul` and `Washington, DC`. We kept every supplied form intact,
including accents. We used neither spelling variants nor a table of aliases to
award credit.

## Checks on the references

We checked the names against the recorded sources and comparison tables. The
population figures underlying the labels span multiple years. The two Wikipedia
snapshots date to [November 2023 and May 2026](../../corpus/README.md). An exact
answer indicates agreement with the reference, without establishing which city
was largest at either date.

- **32 US states.** Every largest-city label agrees with the
  [2020 Census table, page 3](https://www2.census.gov/programs-surveys/sis/resources/slide-rule.pdf#page=3).
  The
  [state comparison for July 2025](https://www.infoplease.com/us/states/state-capitals-and-largest-cities)
  also agrees on all 32 cities and capitals, using `St. Paul` for Minnesota. The
  [Library of Congress](https://guides.loc.gov/minnesota-state-guide) gives the
  spelling used here. The Kansas budget URL redirected and the South Carolina
  PDF would not open, so we used the state comparison to check those capitals
  too. These are city figures. A metropolitan area could give a different
  interpretation of the question.
- **Five Canadian provinces.** All five largest-city labels agree with the
  municipal rankings in the
  [2021 Canadian census](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=9810000201).
  In the [full table](https://www150.statcan.gc.ca/n1/tbl/csv/98100002-eng.zip)
  we kept census subdivisions (identifiers beginning `2021A0005`) and checked
  that the population maximum in each province also had provincial rank one.
  Moncton occurs twice. It is the city, identifier `2021A00051307022`, that
  ranks first in New Brunswick. The same national ranking gives Toronto first
  among all 5,161 subdivisions. Compare the
  [federal list of capitals](https://www.canada.ca/en/intergovernmental-affairs/services/provinces-territories.html)
  and the municipal sources for
  [Calgary](https://www.calgary.ca/our-strategy/city-charter.html),
  [Vancouver](https://vancouver.ca/news-calendar/our-city.aspx),
  [Moncton](https://www.moncton.ca/en/news-notices/moncton-matters-city-releases-key-priorities-ahead-provincial-election)
  and
  [Saskatoon](https://www.saskatoon.ca/business-development/economic-profile/economic-profile-trends).
  The
  [2025 provincial guide, page 8](https://cdn-contenu.quebec.ca/cdn-contenu/immigration/publications/fr/GUI_guide_refugie_parraine-english-2025.pdf#page=8)
  supports the Quebec pair. The federal table shortens the capital to Quebec.
  The supplied labels use `Quebec City` and `Montreal`, with no accents. The
  census uses `Montréal`.
- **18 other places.** Some sources say only “largest city” without giving a
  boundary definition. Others specify population. Examples include
  [Toronto in the 2021 Census](https://www.statcan.gc.ca/o1/en/plus/7238-ethnocultural-diversity-canadian-cities),
  [Almaty in 2023](https://www.gov.kz/org/almaty/activities/27965?lang=en),
  [Ho Chi Minh City in 2024](https://www.vietnam.vn/en/ket-qua-dieu-tra-dan-so-va-nha-o-giua-ky-nam-2024),
  [US estimates for 2025](https://www.census.gov/newsroom/press-releases/2026/vintage-2025-city-town-pop-estimates.html)
  and
  [Guayaquil projections for 2026](https://guayaquil.gob.ec/ciudad-poblada-pais-supera-millones-habitantes-redefine-retos-urbanos/).
  The full largest-city PDFs for four rows would not open. We cross-checked
  [Lagos](https://faan.gov.ng/international-airports/),
  [Karachi](https://mofa.gov.pk/major-cities),
  [Istanbul](https://istanbul.gov.tr/nufus-bakimindan-turkiyenin-en-buyuk-kenti-istanbul)
  and
  [Dubai](https://www.mofa.gov.ae/en/Missions/The-Hague/UAE-Relationships?tab=bilateral-relations)
  against government sources. A capital can also change. For example,
  [Palau's infrastructure plan, page 27](https://www.palaugov.pw/wp-content/uploads/National-Infrastructure-Investment-Plan-2021-2030.pdf#page=27)
  identifies Koror as the largest city and an earlier seat of government.

The references support a contrast between two names per place. They do not
constitute a census taken at a single date. The [results](README.md) retain all
55 pairs and also show the states separately, where the largest-city labels
share one source and year.
