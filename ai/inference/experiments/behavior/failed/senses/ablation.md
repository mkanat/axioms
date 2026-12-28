# Does a single input weight carry a word sense?

Pythia-70M reads the same token ` bank` (ID 4310) in each of these prompts.

> In the context of saving money, the word bank is closer in meaning to

> In the context of flowing water, the word bank is closer in meaning to

Compare its next-token logits for ` lender` and ` shore`. The first prompt
favors lender by 0.3433 and the second favors shore by 3.2422. These are
restricted comparisons between two candidates. The unrestricted top token was
` the` both times. The combined probabilities of lender and shore were only
0.0044% and 0.0225% respectively.

We zeroed each of the 512 coefficients of the bank input row individually,
rerunning the full model and restoring the coefficient after each trial. **All
512 interventions preserved both choices.** The smallest winning margin was
0.1829. Zeroing the whole row made both prompts favor shore. Replacing bank with
` item` did the same.

We treat the higher of the two logits as the model's answer to a
[Similarity question](../../../../../inference.md). This does not assume its
answers satisfy the axioms. **Bank in the saving-money context** and **bank in
the flowing-water context** give different answers while using the same input
vector. On these prompts, no one coordinate was necessary under the tested
intervention. Several coordinates could contribute, information could be
redundant, and later layers can combine the word with its context. This test
cannot assign definitions to individual weights.

## Is one weight sufficient?

We started with an empty bank row and restored each original coefficient alone.
Zero of the 512 restored the switch for “closer in meaning to.” For “most
similar to,” five did. Starting with the row for ` item` instead, no single
substitution recovered the switch for either wording. These counts agreed in
binary32 and binary64.

We then [tested the entire Similarity triple](triple.md). The minimum number of
original bank coefficients needed to preserve the restricted choices across the
two wordings and ten context cues was two. That result depends on the particular
comparison task.

## All conditions

This was an exploratory search. We started with four word pairs of senses and
four prompt forms. We expanded the contexts and candidate choices for train and
orange after weak initial results. The [script](ablate.py) includes every form
tested. Each cell below lists results for forms 0 through 3.

- Forms 0 and 1 ask for “most similar to” and “closer in meaning to”.
- Form 2 ends with an explicit question and `Answer:`. Form 3 begins with the
  two choices. Both forms require the same winner in both display orders.
- A `+` means the first candidate won strictly under the first cue and the
  second won strictly under the second cue. A `-` means that test failed.
- The controls replace the anchor with ` item` or set its entire input row to
  zero. Every other token stays in place. The output table is untied.

The first two cue pairs for train and orange provide topics. The last two
precede the anchor inside a quoted phrase. Star and bank use topics only.

| Token  | Candidates     | Cues                                  | Original | Item   | Zero row |
| ------ | -------------- | ------------------------------------- | -------- | ------ | -------- |
| train  | rail / teach   | passenger transport / sports coaching | `-++-`   | `-++-` | `+++-`   |
| train  | rail / teach   | travel plans / job skills             | `-+--`   | `-+--` | `++--`   |
| train  | rail / teach   | the / to                              | `----`   | `----` | `----`   |
| train  | rail / teach   | a passenger / learn to                | `-++-`   | `++--` | `+++-`   |
| train  | bus / teach    | passenger transport / sports coaching | `----`   | `----` | `----`   |
| train  | bus / teach    | travel plans / job skills             | `-+--`   | `----` | `-+--`   |
| train  | bus / teach    | the / to                              | `----`   | `----` | `----`   |
| train  | bus / teach    | a passenger / learn to                | `-++-`   | `+++-` | `-++-`   |
| orange | red / apple    | paint colors / fresh produce          | `----`   | `++--` | `---+`   |
| orange | red / apple    | warm colors / tree fruits             | `----`   | `++--` | `++--`   |
| orange | red / apple    | pale / ripe                           | `----`   | `----` | `----`   |
| orange | red / apple    | the color / the fruit                 | `----`   | `++--` | `+---`   |
| orange | yellow / lemon | paint colors / fresh produce          | `----`   | `----` | `-+--`   |
| orange | yellow / lemon | warm colors / tree fruits             | `----`   | `----` | `----`   |
| orange | yellow / lemon | pale / ripe                           | `----`   | `----` | `----`   |
| orange | yellow / lemon | the color / the fruit                 | `----`   | `----` | `----`   |
| star   | sun / actor    | night skies / movie roles             | `+++-`   | `++--` | `+++-`   |
| bank   | lender / shore | saving money / flowing water          | `+++-`   | `----` | `--+-`   |

Of 72 cases, 14 switched as expected. Eight of the 14 still switched after the
substitution and 12 after zeroing the row. Only forms 0 and 1 for bank lost the
switch under both controls. The remaining prompt often sufficed even without the
learned values in that row.

We tested all 512 individual deletions in each of the 14 switching cases.
Thirteen cases survived every deletion. In form 2 with “a passenger train” and
“learn to train”, the rail/teach comparison had an initial minimum margin of
0.0347. **21 of 512** deletions broke the switch, including one exact tie, even
though zeroing the whole row preserved it. The FP64 rerun reproduced every
original and control classification in the table. The count of breaking
deletions for train fell to 18 with no ties. A change after removing one weight
is therefore weak evidence about which meaning that weight represents.

## Reproduce

Use the [pinned local Pythia checkpoint](../witness/) in `PYTHIA`. The reported
run used FP32 on four CPU threads with SDPA.

```sh
uv run --locked --group inference --with transformers==4.57.3 \
  --with tokenizers==0.22.2 --with safetensors==0.7.0 \
  python -m ai.inference.experiments.behavior.failed.senses.ablate "$PYTHIA"
```

The CSV gives the unrestricted winners, candidate probability mass and
first-minus-second logit gaps in cue order, then the minimum margin in the
intended direction for each condition. For forms 2 and 3 each cue uses the
listed order followed by its reverse. Positive margins count as switches. Only
original switches receive the individual deletions. When either background
breaks an original switch, the final columns report how many single restorations
recover it and the best minimum margin. Add `--float64` to check numerical
sensitivity.
