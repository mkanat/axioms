import ReasonComputation.Universal

/-! Any effective finite budget for a correct universal evaluator misses
every input of some single code for the constant zero function. -/
namespace ReasonCost
open Nat.Partrec (Code)
open ReasonComputation

def opposite : Option ℕ → ℕ
  | none => 0
  | some m => m+1

theorem misses (run : Code → ℕ → Option ℕ)
    (sound : ∀ c n m, run c n = some m → m ∈ c.eval n)
    (effective : Partrec₂ (fun c n => Part.some (opposite (run c n)))) :
    ∃ c : Code, ∀ n, run c n = none ∧ c.eval n = Part.some 0 := by
  obtain ⟨c,e⟩ := Code.fixed_point₂ effective
  refine ⟨c,fun n => ?_⟩
  have h : c.eval n = Part.some (opposite (run c n)) := congrFun e n
  cases eq : run c n with
  | none => rw [eq] at h; exact ⟨rfl,h⟩
  | some m =>
    have k := sound _ _ _ eq
    rw [h,eq,opposite,Part.mem_some_iff] at k
    omega

/-- Short-circuiting that one program leaves the universal function intact. -/
theorem shortcut (c : Code) (zero : ∀ n, c.eval n = Part.some 0) (p n : ℕ) :
    (if p = Encodable.encode c then Part.some 0 else interpret p n) = interpret p n := by
  split
  · subst p; simp [interpret,Denumerable.ofNat_encode,zero]
  · rfl

end ReasonCost
