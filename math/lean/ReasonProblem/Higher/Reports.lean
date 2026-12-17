import ReasonProblem.Higher.Try
import ReasonProblem.Higher.Tables
import ReasonProblem.Continuum.Suprema

/-! A list of possible outputs at every requested precision.
Membership is witnessed by one finite trial on one supplied system. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Selection Continuum Continuum.Order
noncomputable section

theorem steps (s : World) (k : Count) :
    Attach.iterate Loop.initial (Loop.advance (Possibility.look s)) k =
      reached s (standard k) := by
  obtain ⟨n,rfl⟩ := standard.symm.surjective k
  rw [Equiv.apply_symm_apply]
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg _ ih

def Hit (s : World) (n : Count) (j : ℕ) :=
  Loop.tryAt (Possibility.look s) n (standard.symm j) = true

def Output (s : World) (n : Count) (q : Request) :=
  ∃ j, Hit s n j ∧ Loop.proposal (standard.symm j) = q

theorem outputs (s : World) (n : Count) (q : Request) :
    Output s n q ↔ Accepts s (Loop.index n q) := by
  constructor
  · rintro ⟨j,h,rfl⟩
    rw [Hit,Loop.tryAt,steps] at h
    exact ⟨_,h⟩
  rintro ⟨k,h⟩
  let z := key q.address (standard.symm k)
  obtain ⟨a,b⟩ := Loop.tries q (standard.symm k)
  refine ⟨standard z,?_,by rwa [Equiv.symm_apply_apply]⟩
  rw [Hit,Equiv.symm_apply_apply,Loop.tryAt,steps]
  unfold z
  rw [a,b,Equiv.apply_symm_apply]
  exact h

theorem stopped {s : World} {n : Count} (h : ∃ q, Output s n q) :
    ∃ i, Hit s n i ∧ (∀ j < i, ¬Hit s n j) ∧ Output s n (Loop.proposal (standard.symm i)) := by
  classical
  obtain ⟨_,j,h,_⟩ := h
  have e : ∃ i, Hit s n i := ⟨j,h⟩
  exact ⟨_,Nat.find_spec e,fun _ k => Nat.find_min e k,_,Nat.find_spec e,rfl⟩

def error (n : Count) : Number := ↑(width (standard n))

theorem small {e : Number} (h : 0 < e) : ∃ n, error n < e := by
  obtain ⟨j,t⟩ := exists_nat_one_div_lt h
  refine ⟨standard.symm j,?_⟩
  simpa [error,width] using t

theorem pos (n : Count) : 0 < error n :=
  Rat.cast_pos.mpr (positive _)

def near (x : Number) (n : Count) (q : Request) := |(val q : Number) - x| < error n

theorem can_approximate (x : Number) (n : Count) : ∃ q, near x n q := by
  obtain ⟨r,l,h⟩ := exists_rat_btwn (show x < x + error n from lt_add_of_pos_right _ (pos _))
  refine ⟨ask r,?_⟩
  rw [near,read_back,abs_of_pos (sub_pos.mpr l)]
  linarith

end
end ReasonProblem.Higher
