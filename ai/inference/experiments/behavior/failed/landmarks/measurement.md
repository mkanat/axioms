# A weight with an explicit meaning

For the word `bank`, choose a riverside reference $L$ and a financial reference
$R$. Give each **occurrence** a number that answers a specific question. Where
does this occurrence fall along the line from $L$ to $R$?

The number belongs to the relation between the occurrence and those references.
We can learn it from Similarity answers even if we never see the coordinate
system. It need not coincide with any one entry in the original network.

## Asking for the number

Work in the
[Euclidean representation of Collections](../../../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
Put $D=\lVert R-L\rVert^2$. The position of $X$ along the line and its signed
version are

$$
t_X=\frac{\lVert X-L\rVert^2-\lVert X-R\rVert^2+D}{2D},
\qquad w_X=2t_X-1.
$$

At the two references $t$ is 0 and 1. A positive $w$ favors $R$. Points can
project beyond either reference. Neither score is a probability. Translation,
rotation, reflection and uniform scaling leave both scores unchanged. Expanding
the squares shows that $t$ is affine in $X$. Thus

$$
t_{(X,Y)}=(t_X+t_Y)/2.
$$

[The learner](projection.py) receives **only comparison answers**. We use the
distance formula independently to check it.

1. Ask $(X,R)$ to compare $L$ and $R$. Favoring $R$ means $t_X>0$. Asking
   $(X,L)$ the same question tests $t_X>1$. An equality at either boundary gives
   an exact position.
2. If the projection lies outside that interval, replace the current anchor by
   its Collection with $(L,R)$. This halves its displacement from the center.
   Repeat as needed, remembering the scale.
3. Ask the current anchor about the two ends of the remaining segment. Replace
   the farther end by their midpoint. An equality identifies the midpoint
   exactly. Otherwise each question halves the remaining interval.

These questions satisfy
[Participation](../../../../../../space/space_from_reason_alone.md#28-participation).
The anchor contains $X$, the left alternative has a representative from $L$ and
the right one has a different representative from $R$. We never ask $(L,R)$ to
choose between its two individual members.

For the [five-row drawing](coordinates.md), put shore at 0 and lender at 1.
Separate questions give bank $9/16$, money $15/32$ and water $1/16$. The unasked
marks $(\text{bank},\text{money})$ and $(\text{bank},\text{water})$ therefore
project to $33/64$ and $5/16$. They favor opposite references.

## Can one number execute the comparison?

We used Pythia-70M and the [six word sense examples](../senses/). For each word
we made two reference marks from
[four examples per sense](../senses/contexts.csv). Each is a balanced Collection
$((A,B),(C,D))$. The first listed sense is positive. Each of the
[other 16 occurrences](../senses/held_out.csv) is a new Entity. Human labels
enter the construction of the reference groups and the evaluation of individual
choices.

For each occurrence, the [learner](contrast.py) has a separate source of answers
involving only that occurrence and the reference groups. It refines their
position intervals until it can infer the answers for all marks of the following
forms or reaches the precision limit.

- $(X,Y)$ gives 120 questions per word.
- $((X,Y),Z)$ with three distinct occurrences gives 1,680 more. $Z$ has twice
  the weight of each of $X$ and $Y$.

Each question compares its mark with the same two references. The learner knows
which combinations to predict. It never receives a comparison involving two test
occurrences. It reports a decision only when every position in the inferred
intervals gives the same answer. It can then use each interval's midpoint as the
stored weight. An unresolved interval causes abstention even if a midpoint
suggests a winner.

[The verification](occurrences.py) computed the original answers directly from
the full-dimensional marks in exact integer units after the network ran.

| Representation                         | Intended sense out of 96 | Mixed questions settled by same-side choices alone | Comparisons asked | Mixed answers proved and reproduced |
| -------------------------------------- | -----------------------: | -------------------------------------------------: | ----------------: | ----------------------------------: |
| Mean of input rows in the sentence     |                       84 |                                              2,968 |             1,196 |                              10,800 |
| Final contextual state                 |                       89 |                                              2,462 |             1,217 |                              10,800 |
| Final state after substituting ` word` |                       84 |                                              2,924 |             1,187 |                              10,800 |

The input mean is a way to construct one point per occurrence. The substitution
control also rebuilds its references using ` word`. For each row of the table
the geometric prediction is exact on this finite task. The intended senses are a
separate test. These combinations reuse 96 points and give no independent
evidence that the language model computes these midpoints itself.

The [saved answers](answers.json) contain only the 1,217 signs from the
contextual states, one stream per occurrence. `L` and `R` select the left or
right alternative at the current step, and `=` denotes equality. The learner can
regenerate each next question from earlier answers. Try it without a checkpoint.

```sh
python3 -m ai.inference.experiments.behavior.failed.landmarks.contrast bank 1 9
python3 -m ai.inference.experiments.behavior.failed.landmarks.contrast bank 1 9 10
```

The mortgage and flood examples together score $1519/4096$ and favor the
financial reference. Joining their mark with “Our raft drifted toward the
opposite bank” gives $-1845/8192$ and favors the riverside reference.

## Does the cue supply the answer?

Take the last word of each of the [ten topic cues](../senses/triple.md). Use
only its input row and selected other rows from Pythia. Keep lender and shore
fixed unless specified. Compare all three answers in this drawing with the three
**prompted** choices. The two prompt forms gave the same choices. We count each
cue once, including two different cues ending in `river`.

| Constructed anchor                                   | Matches at the anchor out of 10 | Matches at all three participants out of 30 |
| ---------------------------------------------------- | ------------------------------: | ------------------------------------------: |
| Bank alone                                           |                               5 |                                          25 |
| Give all three participants the same cue by midpoint |                               5 |                                          25 |
| Cue alone                                            |                              10 |                                          24 |
| Bank with cue                                        |                               8 |                                          28 |
| Item with cue                                        |                               9 |                                          29 |
| Midpoint of lender and shore, then joined with cue   |                              10 |                                          30 |

Giving every participant the same cue simply halves every distance. When only
bank gets the cue, `stream` and `lake` fail. Bank's signed position is
$+0.15231$, which outweighs their positions of $-0.00881$ and $-0.13246$. The
neutral midpoint has signed position zero. We tried this last control after
seeing the cue results. Its perfect agreement **without reading the bank row**
makes the identification problem clear. Several constructions can explain a
small set of observed answers.

## Does the transformer preserve a fixed word contribution?

Keep the two reference groups made with the actual word fixed. For each of the
16 new prefixes $C$, run Pythia twice, once ending with the actual token and
once with ` word`. Call the resulting points $U_C$ and $V_C$.

If these really are $(C,U)$ and $(C,V)$ for fixed word Entities $U,V$, then
$w(U_C)-w(V_C)=(w_U-w_V)/2$ is constant. We can check its **sign with one
Similarity question**, even when both occurrences prefer the same reference.

Ask $(U_C,(L,R))$ to choose between $(V_C,L)$ and $(V_C,R)$. It favors the
latter exactly when $w(U_C)>w(V_C)$. Subtracting the second squared distance
from the first gives $D(w(U_C)-w(V_C))/4$. Different representatives are
available from $U_C$, $L$ and $R$. We can use the same question to order two
prefixes at a fixed endpoint.

[The experiment](interaction.py) found the following effects on the final
normalized states. A reversal counts a pair of prefixes whose order along the
reference line changes when we substitute the token.

| Token  | Toward the first sense | Toward the second | Reversals out of 120 |
| ------ | ---------------------: | ----------------: | -------------------: |
| train  |                     10 |                 6 |                   17 |
| orange |                     13 |                 3 |                   19 |
| star   |                      9 |                 7 |                   18 |
| chair  |                      8 |                 8 |                   17 |
| bank   |                     11 |                 5 |                   10 |
| bat    |                     16 |                 0 |                   14 |

Replacing `word` with `bank` after “My mortgage is held by a regional” moved the
score by $+1.112$. After “Reeds lined the canal's eastern” it moved by $-0.481$.
Even before final normalization we found 13 increases, three decreases and 34
order reversals for bank.

As a control, we explicitly took the midpoint of the mean prefix input and the
endpoint input. Its contribution was constant and it gave no reversals for any
word. Passing that midpoint through Pythia's final normalization alone gave no
within-word changes of direction and zero to two order reversals per word. Each
representation has its own references, held fixed across the paired
substitutions. At higher precision `star` gave 19 final order reversals. The
direction counts were unchanged for all six tokens.

This falsifies a fixed midpoint of prefix and token in these representations.
[Testing the model's actual choices](./) is a different experiment.

## Reproduce

Use [the local Pythia files](../witness/#reproduce). The
[table experiment](coordinates.md#reproduce) includes the cue controls.

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.occurrences pythia --output /tmp/occurrences.json
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.interaction pythia
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.interaction pythia --float64
```
