import Knowing.AdditiveLoss
import PaperLib.Computability.Complexity.Clique
import PaperLib.Computability.Complexity.VertexCover

/-! # A matrix encoding for clique and independent set -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability SimpleGraph

abbrev Pack := CliqueInstance → Word

def agrees (L : Set CliqueInstance) (f : Pack) :=
  ∀ I J, f I = f J → (I ∈ L ↔ J ∈ L)

def saves (L : Set CliqueInstance) (f : Pack) (K N : ℕ) :=
  ∀ I : CliqueInstance, N ≤ I.1.1 → I ∉ L → (K+1)*(f I).length ≤ K*I.1.1.choose 2

theorem code_eq : encodeClique = encodeIndependentSet := rfl

end Knowing.CliqueBits
