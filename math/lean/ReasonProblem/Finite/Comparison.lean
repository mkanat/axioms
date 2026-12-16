import ReasonProblem.Finite.Formula
import ReasonProblem.FiniteSets

/-! Optional comparison only. The finite construction has already been
checked before conventional names and finite sets enter. -/
namespace ReasonProblem.SelectionComparison
open Current Selection

theorem agrees_bit (b : Bool) (x : Count) :
    standard (front b x) = Nat.bit b (standard x) := by
  cases b <;> simp [front,twice,standard_next,standard_plus,Nat.bit,two_mul]

theorem split_bit (a : Count) :
    Nat.bit (head a) (standard (rest a)) = standard a :=
  (agrees_bit _ _).symm.trans (congrArg standard (rebuild a))

theorem same_test : ∀ i a, member i a = (standard a).testBit (standard i) := by
  apply Attach.every (fun i => ∀ a, member i a = (standard a).testBit (standard i))
  · intro a
    change head a = (standard a).testBit 0
    rw [← split_bit,Nat.testBit_bit_zero]
  intro i ih a
  rw [later,ih,standard_next,Nat.testBit_succ,← split_bit a,Nat.bit_div_two]

theorem same_membership (i a : Count) :
    member i a = true ↔ HF.Mem (standard i) (standard a) := by
  rw [same_test]
  exact (List.mem_toFinset.trans Nat.mem_bitIndices).symm

theorem power_agrees (a : Count) : standard (power a) = HF.power (standard a) := by
  apply HF.extensionality.mpr
  intro i
  obtain ⟨b,rfl⟩ := standard.surjective i
  rw [← same_membership,in_power,HF.powerset]
  constructor
  · intro h j
    obtain ⟨x,rfl⟩ := standard.surjective j
    exact fun k => (same_membership _ _).mp (h x ((same_membership _ _).mpr k))
  exact fun h x k => (same_membership _ _).mpr (h _ ((same_membership _ _).mp k))

end ReasonProblem.SelectionComparison
