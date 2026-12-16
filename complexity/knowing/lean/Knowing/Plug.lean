import Knowing.GridCheck

/-! # Composition of pairwise verifiers with individual output bits -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

abbrev Bit := ZMod 2
abbrev Chip := Bit × Bit
abbrev Net (I J : Type) := Verifier I Bit J Chip

variable {I J K L : Type}

def together (a : Net I J) (b : Net K L) : Net (I ⊕ K) (J ⊕ L) where
  between
    | .inl i, z, .inl j, w => a.between i z j w
    | .inr i, z, .inr j, w => b.between i z j w
    | _, _, _, _ => True
  output
    | .inl j, z, .inl i, y => a.output j z i y
    | .inr j, z, .inr i, y => b.output j z i y
    | _, _, _, _ => True

theorem together_spec (a : Net I J) (b : Net K L) (x : I → Bit) (y : K → Bit) :
    (together a b).accept (Sum.elim x y) ↔ a.accept x ∧ b.accept y := by
  constructor
  · rintro ⟨z,h,o⟩
    exact ⟨⟨fun j => z (.inl j),fun i j e =>
      h (.inl i) (.inl j) (by simp [e]),fun i j => o (.inl i) (.inl j)⟩,
      ⟨fun j => z (.inr j),fun i j e =>
      h (.inr i) (.inr j) (by simp [e]),fun i j => o (.inr i) (.inr j)⟩⟩
  rintro ⟨⟨u,hu,ou⟩,⟨v,hv,ov⟩⟩
  refine ⟨Sum.elim u v,?_,?_⟩
  · rintro (i|i) (j|j) ne <;> simp [together] at ne ⊢
    · exact hu _ _ ne
    exact hv _ _ ne
  rintro (i|i) (j|j) <;> simp [together,ou,ov]

/-- A fresh role stores each bit shared by two tests. Its first bit
is the value checked by both sides. -/
def plug (a : Net I J) (b : Net (I ⊕ K) L) : Net K (J ⊕ L ⊕ I) where
  between
    | .inl i, z, .inl j, w => a.between i z j w
    | .inr (.inl i), z, .inr (.inl j), w => b.between i z j w
    | .inl j, z, .inr (.inr i), w => a.output j z i w.1
    | .inr (.inl j), z, .inr (.inr i), w => b.output j z (.inl i) w.1
    | _, _, _, _ => True
  output
    | .inr (.inl j), z, k, y => b.output j z (.inr k) y
    | _, _, _, _ => True

theorem plug_spec (a : Net I J) (b : Net (I ⊕ K) L) (y : K → Bit) :
    (plug a b).accept y ↔ ∃ x : I → Bit, a.accept x ∧ b.accept (Sum.elim x y) := by
  constructor
  · rintro ⟨z,h,o⟩
    refine ⟨fun i => (z (.inr (.inr i))).1,
      ⟨fun j => z (.inl j),fun i j e => h (.inl i) (.inl j) (by simp [e]),
        fun j i => h (.inl j) (.inr (.inr i)) (by simp)⟩,
      ⟨fun j => z (.inr (.inl j)),fun i j e =>
        h (.inr (.inl i)) (.inr (.inl j)) (by simp [e]),?_⟩⟩
    rintro j (i|k)
    · exact h (.inr (.inl j)) (.inr (.inr i)) (by simp)
    exact o (.inr (.inl j)) k
  rintro ⟨x,⟨u,hu,ou⟩,⟨v,hv,ov⟩⟩
  refine ⟨Sum.elim u (Sum.elim v fun i => (x i,0)),?_,?_⟩
  · rintro (i|i|i) (j|j|j) ne <;> simp [plug,ou] at ne ⊢
    · exact hu _ _ ne
    · exact hv _ _ ne
    exact ov _ (.inl _)
  rintro (i|i|i) j <;> simp [plug]
  exact ov _ (.inr _)

end Knowing.Packing.Split
