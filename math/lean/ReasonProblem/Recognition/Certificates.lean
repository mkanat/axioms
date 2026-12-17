import ReasonProblem.Recognition.Exact
import Mathlib.Computability.PartrecCode

/-! Numerical evidence in the surrounding comparison. Each
individual verification is an ordinary bounded calculation. -/
namespace ReasonProblem.Recognition
open FiniteRecord

theorem certify {P : ℕ → Prop} (h : REPred P) :
    ∃ check : ℕ × ℕ → Prop, ComputablePred check ∧ ∀ n, P n ↔ ∃ k, check (n,k) := by
  unfold REPred at h
  have f := h.map (Computable.const (0 : ℕ)).to₂
  obtain ⟨c,e⟩ := Nat.Partrec.Code.exists_code.mp (Partrec.nat_iff.mp f)
  let z (u : ℕ × ℕ) := Nat.Partrec.Code.evaln u.2 c u.1
  have p : Computable z :=
    (Nat.Partrec.Code.primrec_evaln.comp
      ((Primrec.snd.pair (Primrec.const c)).pair Primrec.fst)).to_comp
  refine ⟨_,relation Primrec.eq p (Computable.const (some 0)),fun n => ?_⟩
  have a : P n ↔ 0 ∈ c.eval n := by
    rw [e]
    simp [Part.mem_map_iff,Part.mem_assert_iff]
  exact a.trans Nat.Partrec.Code.evaln_complete

end ReasonProblem.Recognition
