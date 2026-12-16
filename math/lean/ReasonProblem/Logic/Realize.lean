import ReasonProblem.Logic.TransferInduction
import ReasonProblem.Logic.Spelling

/-! A role filled with a finite description. Reject a forbidden instruction
even when its formal weight vector happens to agree with a numeral. -/
namespace ReasonProblem.Realize
open ReasonSpace ReasonSpace.Paper Current Numerals
variable {I : Type} {a b : I}

theorem legal {t : Term I} (ab : a ≠ b) (n : Numeral a b t) : Legal t := by
  classical
  induction n with
  | base => exact .single _
  | @more t h ih =>
    refine .group (.single _) ih ?_
    intro e
    have g := (contribution ab h).1
    rw [← (Regroup.iff_weights _ _).mp e] at g
    change 0 < atom a b at g
    simp [ab] at g

theorem can_use (ab : a ≠ b) (x : Count) : Legal (useAt a b x) :=
  legal ab (Spelling.names _ _ _)

theorem faithful (ab : a ≠ b) (x y : Count) :
    Regroup (useAt a b x) (useAt a b y) ↔ x = y := by
  rw [Regroup.iff_weights,unique ab (Spelling.names _ _ _) (Spelling.names _ _ _)]
  exact ⟨Spelling.distinct _ _,congrArg (useAt a b)⟩

variable [DecidableEq I]

def accept (a b : I) (t : Term I) :=
  if Roles.legal t then (Recognize.read a b t).map Spelling.erase else none

theorem accepts_iff [Fintype I] (ab : a ≠ b) (t : Term I) (x : Count) :
    accept a b t = some x ↔ Legal t ∧ Regroup (useAt a b x) t := by
  rw [accept,Regroup.iff_weights]
  split
  next h =>
    rw [Option.map_eq_some_iff]
    constructor
    · rintro ⟨u,f,rfl⟩
      obtain ⟨n,e⟩ := (Recognize.exact_read ab t u).mp f
      rw [Spelling.recover n]
      exact ⟨(Roles.legal_iff _).mp h,e⟩
    rintro ⟨_,e⟩
    exact ⟨_,(Recognize.exact_read ab _ _).mpr ⟨Spelling.names a b x,e⟩,
      Spelling.roundtrip a b x⟩
  next h =>
    exact ⟨fun k => (by cases k), fun k => (h ((Roles.legal_iff _).mpr k.1)).elim⟩

theorem recognized [Fintype I] (ab : a ≠ b) (x : Count) :
    accept a b (useAt a b x) = some x :=
  (accepts_iff ab _ _).mpr ⟨can_use ab x,.refl _⟩

theorem example_inputs :
    let a := Term.point false
    let b := Term.point true
    accept false true (.joint (.joint b a) a) = some (next (next zero)) ∧
      accept false true (.joint b b) = none ∧
      accept false true (.joint b (.joint a b)) = none :=
  ⟨rfl,rfl,rfl⟩

end ReasonProblem.Realize
