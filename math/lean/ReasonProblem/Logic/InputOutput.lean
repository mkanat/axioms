import ReasonProblem.Logic.Extraction
import ReasonProblem.Logic.Realize
import ReasonProblem.Logic.Source

/-! Run the compiled instructions on written descriptions of current
participants. A rejected description never enters the computation. -/
namespace ReasonProblem.InputOutput
open Current Written Script ReasonSpace ReasonSpace.Paper
variable {I : Type} {a b : I} {t : Kind} {p : Binary t}

def calculate (c : Code .num .num) (x : Count) : Count :=
  content (run c (.num x)).1

theorem computes (c : Code .num .num) (x : Count) :
    calculate c x = eval c x := answer c (.num x)

def task (d : Source (.all (.witness p))) := solution d.toBook

theorem proved (d : Source (.all (.witness p))) (x : Count) :
    Claim.trueAt noRoles (bind (bind absent x) (calculate (task d) x)) p :=
  solves_run d.toBook x (run (task d) (.num x)).2

theorem legal_output (ab : a ≠ b) (c : Code .num .num) (x : Count) :
    Legal (useAt a b (calculate c x)) := Realize.can_use ab _

variable [DecidableEq I]

def applyTo (a b : I) (c : Code .num .num) (t : Term I) : Option (Term I) :=
  (Realize.accept a b t).map fun x => useAt a b (calculate c x)

variable [Fintype I]

theorem exact_domain (ab : a ≠ b) (c : Code .num .num) (x y : Term I) :
    applyTo a b c x = some y ↔
      Legal x ∧ ∃ n, Regroup (useAt a b n) x ∧ useAt a b (calculate c n) = y := by
  rw [applyTo,Option.map_eq_some_iff]
  constructor
  · rintro ⟨n,h,e⟩
    obtain ⟨l,r⟩ := (Realize.accepts_iff ab _ _).mp h
    exact ⟨l,n,r,e⟩
  rintro ⟨l,n,r,e⟩
  exact ⟨n,(Realize.accepts_iff ab _ _).mpr ⟨l,r⟩,e⟩

theorem uniform (ab : a ≠ b) (c : Code .num .num) {x y : Term I}
    (lx : Legal x) (ly : Legal y) (e : Regroup x y) :
    applyTo a b c x = applyTo a b c y := by
  have same (z : Term I) : applyTo a b c x = some z ↔ applyTo a b c y = some z := by
    rw [exact_domain ab,exact_domain ab]
    constructor
    · rintro ⟨_,n,r,t⟩
      exact ⟨ly,n,.trans r e,t⟩
    rintro ⟨_,n,r,t⟩
    exact ⟨lx,n,.trans r e.symm,t⟩
  cases h : applyTo a b c x with
  | some z => exact ((same z).mp h).symm
  | none =>
    cases k : applyTo a b c y with
    | none => rfl
    | some z => rw [← (same z).mpr k,h]

theorem from_source (ab : a ≠ b) (d : Source (.all (.witness p)))
    {x : Term I} {n : Count} (l : Legal x) (r : Regroup (useAt a b n) x) :
    ∃ m, applyTo a b (task d) x = some (useAt a b m) ∧ Legal (useAt a b m) ∧
      Claim.trueAt noRoles (bind (bind absent n) m) p :=
  ⟨_,(exact_domain ab _ _ _).mpr ⟨l,n,r,rfl⟩,Realize.can_use ab _,proved d n⟩

end ReasonProblem.InputOutput
