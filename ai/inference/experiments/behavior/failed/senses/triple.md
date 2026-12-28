# Which answer is Necessary when the meaning changes?

Consider three Entities in the context of saving money, `bank`, `lender` and
`shore`. Ask each to compare the other two. Now change the context to flowing
water. The [paper](../../../../../inference.md#discovering-a-particular-answer)
distinguishes what we must ask from what we can infer. Does the same question
remain inferrable?

We used Pythia-70M and the [two prompt forms](ablation.md) that end in “is most
similar to” and “is closer in meaning to.” We take the higher of the two
next-token logits. The alternatives never appear in the prompt. Each context and
wording defines a separate set of three judgments. There is no sampling.

| Context       | Bank favors | Lender favors | Shore favors | Inferrable answer |
| ------------- | ----------- | ------------- | ------------ | ----------------- |
| Saving money  | lender      | bank          | bank         | Lender's          |
| Flowing water | shore       | bank          | bank         | Shore's           |

Both wordings produced these results. Let $B,L,S$ represent bank, lender and
shore. In both contexts lender and shore tell us $BL<LS$ and $BS<LS$. These two
facts leave $BL$ versus $BS$ **open**. If we want the answer at bank we have to
supply it.

- Saving money gives $BL<BS$. Together with shore's $BS<LS$, this forces
  lender's $BL<LS$.
- Flowing water gives $BS<BL$. Together with lender's $BL<LS$, this forces
  shore's $BS<LS$.

The model changed its answer at just one anchor. This changed which **other**
anchor's answer could be deduced. Both times the minimum set has size two.

## Does keeping just two input weights preserve these deductions?

We searched for a small subset of the original `bank` input row that preserves
the necessary judgments. Pythia has separate input and output tables. The lender
and shore prompts never contain `bank`, so their answers are unaffected by
editing that input row. Only bank's own choice can change.

We tried all single coefficients on a background of zeros. We ranked them by
their worst winning margin over the four bank prompts, then tried the 276 pairs
among the first 24 in a batched exploratory run. Of these pairs, 99 restored all
four choices. We selected the pair with the best minimum margin, columns **90
and 253** counting from zero. We checked the selected pair by editing the actual
input table and scoring one prompt at a time. [The check](triple.py) also
repeats the one-coefficient test on the limiting question.

We then checked four other pairs of context cues, each with the same two
wordings.

| Financial cue             | Waterside cue          |
| ------------------------- | ---------------------- |
| taking out a loan         | walking beside a river |
| a deposit account         | a muddy stream         |
| monthly mortgage payments | erosion by the river   |
| a credit union            | the edge of a lake     |

For every cue and wording, lender and shore again favored bank. For every
financial cue bank favored lender, and for every waterside cue it favored shore.
We checked the permitted answers with
[the paper's rules](../judgments/analyze.py), withholding each of the three
anchors in turn. Lender's answer was forced in ten cases, shore's in the other
ten. Bank's was always Necessary.

| Bank input              | Matches on original 4 bank choices | Matches on additional 16 | All three anchors, out of 60 |
| ----------------------- | ---------------------------------: | -----------------------: | ---------------------------: |
| Unedited                |                                  4 |                       16 |                           60 |
| Zero                    |                                  2 |                       12 |                           54 |
| Only column 90          |                                  3 |                       15 |                           58 |
| Only column 253         |                                  3 |                       16 |                           59 |
| Only columns 90 and 253 |                                  4 |                       16 |                           60 |
| Copy the row of ` item` |                                  2 |                       16 |                           58 |

**Two is the exact minimum for this test** if the only permitted change is
setting any subset of the 512 original bank input weights to zero. With “saving
money” and “closer in meaning to,” bank has to favor lender. Zero weights fail.
Every one of the 512 singletons fails. The closest singleton still favors shore
by 0.04736 in binary32 and 0.04845 in binary64. The selected pair favors lender
by 0.92310 and 0.92298, respectively. The two precisions agreed on every entry
in both tables.

[Moving the origin of the input table](../landmarks/coordinates.md#moving-the-origin-inside-pythia)
preserves every unedited choice in this test. With one shift, column 90 alone
sufficed. With the opposite shift, column 253 alone sufficed. Translating the
deletion baseline too restored the original results.

This does not assign one weight to each sense. In the original four prompts,
restoring either coefficient to the zero row **increased the lender logit
relative to shore in both contexts**. Water cues had already made shore the
clear winner. The pair shifted the scores enough to change the winner only under
the financial cues. On the additional prompts even the ` item` control matched
every choice.

This test preserves 60 restricted answers, 40 of which use an unchanged input
and classifier. It gives no guarantee about probabilities, unrestricted
generation or any other context. It also uses the answers to select the pair. It
is an existence proof for this finite task.

## Reproduce

Use [the Pythia checkpoint](../witness/#reproduce) in `PYTHIA`. The selected
columns are fixed in the script. The output gives both premises, the answer
forced at bank if any, the anchor inferred from the other two in the original
triple, then six lender-minus-shore logit gaps in the order of the table. Use
[the wider ablation](ablation.md) for the two-cue controls.

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.senses.triple "$PYTHIA" --check-minimum --search
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.senses.triple "$PYTHIA" --check-minimum --float64
```
