# Can Similarity inference eliminate neural network weights?

[Inference from Similarity](../../inference.md) asks which answers follow from a
given set of Similarity judgments. To apply that result to a neural network we
need to identify the Entities, state what each judgment means in the network,
and show why a forced judgment lets us omit a particular parameter.

We use three checks throughout this investigation.

1. Which judgments were supplied? A deduction must follow from those judgments
   in every consistent completion. The hidden answer cannot serve as a premise.
2. What must the network return? A comparison, a numerical score and a
   probability distribution have different requirements.
3. What information remains? Count the identities of the questions, the supplied
   answers and any numerical facts or other assumptions needed to execute the
   replacement.

[The ranking experiment](semantic/) examines a service whose outputs are
themselves comparisons. [The counting example](limits/) checks whether having a
vanishing fraction of necessary comparisons guarantees a corresponding reduction
in independent weight bits.
