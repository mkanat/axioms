# A different article for every opening

The [book protocol](../plan.md) and its smaller development results were known.
To check all nine rules with more distinct sources, run the **same executable
source unchanged** on the
[2026 full article corpus](../../../corpus/links/README.md). The existing
projects have used these pages and their results are known. This is a
replication on different data for the present rules. No tuning.

## Decide first

Train on the entire [position index](../../../corpus/links/index/README.md) with
article ID as the unit of corroboration. Use the first 32 tokens of one
paragraph in every test article with any paragraph that long. Choose the
eligible paragraph minimizing SHA-256 of its decimal Wikipedia page ID, a slash
and the decimal zero-based row number within the prepared split. A row of
exactly that length is eligible. Use the first 1,000 eligible development
articles in file order for checks. No title or earlier paragraph supplied.
Unknown words give empty columns. Each rule continues on its own answers until
End or six positions. Freeze all replies before joining labels. Splitting the
input into batches for execution must leave each line unchanged.

## Check the writing

Apply the same selection for all rules and score paired wins and losses per
article. Main test is All versus Three on first position including End. For
sustained writing compare exact first six on rows with six actual tokens
remaining. Also include all rows with an early End required and first two
positions, the disclosure of a new versus a copied answer, actual versus chosen
stopping, repeated pairs, words correctly carried and how often All can carry
its selected alignment forward. Contrast All with Suffix, Literal with All, All
with Reverse, and Both and Keep with their constituent rules.

Give the full results first. Separately use the
[previously checked paragraph and answer tables](../../../prose/files.md#checks-after-writing)
to remove paragraphs containing any exact training run of at least 32 tokens
(including any fully matched eligible paragraph). Test writing the six real
tokens on this subset and ask how many entire answers are new to training. For
that question exclude sixes already visible in the 32-token prompt as well.
Match spelling after case folding, including punctuation. For stopping, count a
correct stop position independently of agreement on preceding words.

Compare to the [earlier strong literal](../../../prose/literal/README.md) and
[combined](../../../prose/combined/README.md) authors on exactly these same
requests, taking each one's next decision at one position and six-position
decision for six real tokens. They were designed for those separate goals. The
combined author can use earlier paragraphs. The present writers use the supplied
prefix only. The comparison with that author sets context and cannot isolate an
individual rule's effect. Use the original sealed replies. Check the sparse join
and the shared input against independent reads.

Article separation removes dependence between prompts from the same article.
Authors, subject matter, templates and exact phrases recur across articles. The
size of this sample cannot establish the general validity of an alternative
phrasing or continuation.
