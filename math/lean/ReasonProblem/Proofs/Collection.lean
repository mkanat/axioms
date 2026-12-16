import ReasonProblem.Proofs.Incompleteness
import ReasonProblem.Classical.Collection

/-! The gap concerns the original inscriptions on current participants. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Written Numbering.Incompleteness

variable {I : Type} [Fintype I] (s : Laws I) {a b c : I}

theorem neither (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    (¬∃ u, OnBoth a b u ∧ SourceReply s sentence a b c u true) ∧
    (¬∃ u, OnBoth a b u ∧ SourceReply s (Claim.deny sentence) a b c u true) :=
  ⟨fun h => unprovable ((source_check s _ ab ac bc).mp h),
    fun h => irrefutable ((source_check s _ ab ac bc).mp h)⟩

end ReasonProblem.Inscription
