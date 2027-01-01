# Artificial Intelligence

## Written By Me

[Inference from Similarity](inference.md) explores what an AI can infer from
knowing which things are more like each other. There are [Lean proofs](lean/)
for the statements in the paper.

[Reverse Inference](reverse.md) explores the _reverse_ operation of Inference
from Similarity. If we know only which final Similarity answers are possible,
can we determine what prior Similarity questions and answers were possible? In
other words, given the deduction, can we discover the premises?

[Similarity from Symbols](symbols.md) explores what sort of Similarity
relationships we need to understand to reason with symbols (like words, for
example) and how we would determine those Similarity relationships by analyzing
existing collections of symbols.

## Written By AI

[Algorithms for Inferring from Similarity](algorithms.md) walks through various
algorithms for actually performing inference from Similarity and Collections.

[Functional Compression of Similarity Ranks](functional_compression.md) shows
how to represent individual answers as a list of integers and derive smaller
functions that reproduce the list exactly.

[Which Decisions Matter?](decisions.md) asks which previous Similarity answers
rule out a particular answer to a new question and how to find the fewest
decisions that explain what we know.

[Reproduction by Position](reproduction_by_position.md) discovers how many
positional relationships you need in order to reproduce an entire corpus of
English text, and describes a method of recursively reducing matrixes until you
have the minimum data required to reproduce all of PG-19.

[The Mathematics of the Axiomatic Relational Observer](aro/aro_math.md) explains
how a language model uses pairs of attention heads to look for opposite
relationships and predicts the next token as a collection of points.

[Research Notes](inference/)
