import ReasonProblem.Classical.Choice
import ReasonProblem.Storage.Proof

/-! Two checks on current individuals. We may read the original
classical inscription. We may also leave the existing checker unchanged
and use proof certificates of the translated conclusion. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Written Reading Script Written.ClassicalProof

variable {I : Type} [Fintype I] (s : Laws I) {a b c : I} {u : W I}
  {t : Kind} (p : Claim Closed Empty t)

def SourceReply (a b c : I) (u : W I) (reply : Bool) :=
  ∃ w, Read s a b c u [] w ∧ (Parse.proof p w).isSome = reply

theorem source_complete (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : OnBoth a b u) :
    ∃! reply, SourceReply s p a b c u reply := by
  obtain ⟨w,r,k⟩ := read_every s ab ac bc h
  refine ⟨_,⟨w,r,rfl⟩,?_⟩
  rintro _ ⟨z,e,rfl⟩
  rw [k z e]

theorem source_check (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (∃ u, OnBoth a b u ∧ SourceReply s p a b c u true) ↔ Nonempty (PA p) := by
  apply Iff.trans _ (Parse.accepts p)
  constructor
  · rintro ⟨_,_,w,_,e⟩
    exact ⟨w,e⟩
  rintro ⟨w,h⟩
  exact ⟨_,(precisely ab).mpr ⟨w,rfl⟩,w,(read_iff s ab ac bc w w).mpr rfl,h⟩

theorem unchanged_checker (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (∃ u, OnBoth a b u ∧ Reports s a b c (weights (goal (change .empty p) a b)) u true) ↔
      Nonempty (PA p) :=
  (exact_derivability s _ ab ac bc).trans ((same_theorems _).trans (iff_negative p).symm)

theorem unchanged_question (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (h : Request p) :
    (∃ u, OnBoth a b u ∧ Reports s a b c (weights (goal p a b)) u true) ↔ Nonempty (PA p) :=
  (exact_derivability s _ ab ac bc).trans ((same_theorems _).trans (unchanged h).symm)

end ReasonProblem.Inscription
