# A Computer on a Line

[Read the paper](computer_on_a_line.md) · [PDF](computer_on_a_line.pdf) ·
[TeX](computer_on_a_line.tex)

[Mathematical formalization](formalized.md) · [PDF](formalized.pdf) ·
[TeX](formalized.tex) · [Lean proofs](lean/README.md)

What happens if we replace the Observer every time it creates an Entity?

In [Computation on a Line](../computation/), we specify which points hold the
current words. Here the line itself records the book of patterns, the working
row and how much of the next row has been written.

![Writing a seal and then A by extending the line through its last point.](figures/write.svg)

A new Observer needs only the fixed rule and the existing Entities. Every pulse
adds a single point. The computer uses no Change to existing Entities. The same
rule works for every partial recursive program.
