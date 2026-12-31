# Before opening the city and year references

[Similarity from Symbols](../../symbols.md) proposes aligning observed rows,
changing the origin and aligning again. We test this on two facts with a common
subject and a common ending. We supply the subject boundaries and the task of
continuing with a name. We withhold the answer vocabulary, answer length and all
scoring labels. Each prompt gets one answer or an abstention.

## Inputs

- English training pages in the
  [2023 article snapshot](../corpus/articles/README.md). Uppercase initials,
  token boundaries, headings and paragraph boundaries are visible. Short lines
  including categories are an important part of this source. The same article
  supplies its initial paragraph in all comparisons.
- Development used the 30 biographies from the
  [earlier questions](../phrasing/README.md). Fifteen had a matching heading. We
  inspected source passages, positions, counts and scores there. We used every
  eighth page ID, then all IDs, for discovery. After seeing which decimal widths
  tied to which positions, we preferred support differences over ratios for
  choosing a width. After seeing the category lines we split their evidence from
  longer lines.
- Test uses the [556 independently selected people](reference/README.md). The
  query supplies the English article heading from Nobel Prize Outreach, or the
  ordinary known name or full name in separate checks. We know how many of each
  have exact matches. Keep every name, including people missing from this 2023
  snapshot. No answer-based selection of pages. The reference file has SHA-256
  `2e46efff099bde5c623da2601d8e30fe710d499c1acce9abbd4f22efebd991cc`. Another
  agent prepared the references without reading the corpus. This study will
  record predictions before scoring.

## What the training observations allow

1. Exclude exact tokenized, case-folded matches for the development or test
   headings and all the supplied alternative names. In every other training
   article take the first two different decimal Masses of each width from one to
   six in the opening paragraph. Keep a width if both earlier positions exist.
   For subsequent rows of five or more tokens record alphabetic words one to
   eight positions to either side of each repeated spelling in that pair. Stop
   at a paragraph boundary or one of `. ! ?`. Count distinct pages per word,
   width and earlier position. Independently do this for the left and the right
   neighbor in exactly two-token rows, recording the adjacent alphabetic word.
2. For each word select the width with greatest absolute difference of counts,
   requiring 100 combined votes. Take the word in the prompt outside the name
   with the largest difference divided by the sum of counts in the longer rows.
   Resolve those ties by combined support and prompt order. This identifies a
   width and one of the two positions. At that width and position the most
   frequent excess in the longer rows gives the new origin. Require at least
   twice the support for the chosen position as for the other one. Apply the
   same comparison in two-token rows to recover a shorter alignment. Require a
   label on both sides of the comparison and retain the direction with the
   larger excess for the chosen position.
3. Align again on the new origin in the longer rows used in step one, keeping
   observations near the matching repeated decimal spelling. Find uppercase
   initials two to 24 positions after the new origin and before any stopping
   mark. Count the lowercase alphabetic words immediately preceding them once
   per supporting page. Keep the word on most pages.
4. Locate the query's exact folded heading. Try the corresponding position in
   its own introductory paragraph, overridden by the spelling on the first
   matching two-token line in the rest of the article. Retain that spelling as a
   further origin. Try every maximal run of words starting with capitals after
   the learned immediate predecessor. Measure signed distances from the nearer
   end. Require the new word one to 24 positions before the name or the new
   decimal spelling within 24 positions on either side. Honor the same stopping
   marks. Prefer both observations on this occurrence, then the word, then the
   decimal. Within each group take the shortest distance to the word if present,
   then to the decimal only for decimal-only proposals. Break ties by earliest
   occurrence. Keep the entire run.

The paper supplies the representation. The cuts, ranks, filters, windows, choice
of decimal shapes, use of uppercase, title lookup and priorities are our
experimental decisions. None of the external reference answers supplies an
observed position or confirms one before prediction.

## Primary outcome and comparisons

The primary number is how many of the 556 subjects get **both different places
right** under “X was born in the city of” and “X died in the city of”. Use
[the first answer](run.py), exact after tokenization and case folding, against
the two cleaned historical labels. Primary comparisons keep this denominator and
the same heading. Compare the whole procedure (`both`) with looking only in the
first paragraph (`lead`), then remove the decimal origin (`word`), then use the
opening number alone as the source of this origin (`opening`). Report both gains
and losses on the same subjects.

Also count individual completions and successful changes after switching the
request. Check the years separately. Compare the fraction of original names
found at each stage. Check alternate spelling and current labels separately.
Count success with both years and both places on the same subject. The different
role phrasings “The place of birth of X was” and “The place of death of X was”
can get the same answers mechanically once the two earlier positions agree. We
will count these, without treating them as independent replications.

The [controls](write.py) include the literal cue, nearest uppercase run, first
and most common name after the predecessor, the number alone, switching the
earlier position, omitting the predecessor, reversing or removing the sign,
joining visits to different occurrences of the same spelling and allowing
evidence across sentence or paragraph boundaries. We will give the subject row
another article's body, circulating bodies in order of length. Check truncation
after 2, 5, 10, 20 and 50 paragraphs, with the decimal from only those
paragraphs. Count mistakes and abstentions throughout.

## Other checks

Three new agents produced [further pairs of openings](challenge.tsv), four with
free wording, four avoiding the most direct event words and four reordering an
identical inventory. We already know what words these select. Only two pairs
selected the two roles as intended. These templates test selection of an origin.
Reusing the city answers for these prompts gives no additional independent
evidence of city recovery.

Check exact labels against the source passages. Sample direct answers, where
possible 48 from each of the four combinations of request and agreement or
disagreement with the word-only choice. Use a content digest independent of
correct labels. Two agent readers per item will see the title, prompt, selected
name and local text. Check support for the specific place and relation
separately from common spelling. Show the word-only alternative when it exists
and differs. A missing alternative is an abstention. Keep any changes to the
rule after scoring separate.
