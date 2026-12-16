import ReasonProblem.Rewriting.Labels
import ReasonProblem.Logic.Realize
import ReasonProblem.Formation.Start

/-! Compare the syntactic results with the weighted presentation
of the space paper. In particular all three roles can be supplied
without any assumption on the available names. -/
namespace ReasonProblem.Roles
open ReasonSpace ReasonSpace.Paper Current

variable {I : Type} {a b c : I}

theorem occurrence [Fintype I] (i : I) (x : Term I) :
    Rewriting.Occurs i x ↔ 0 < weights x i := by
  classical
  induction x with
  | point j =>
    change j = i ↔ 0 < atom j i
    by_cases e : j = i <;> simp [atom_apply,e]
  | joint l r p q =>
    apply (or_congr p q).trans
    change _ ↔ 0 < pair (weights l) (weights r) i
    rw [pair_apply]
    have f := (valid_weights l).nn i
    have g := (valid_weights r).nn i
    constructor
    · rintro (h|h) <;> linarith
    intro h
    rcases lt_or_ge 0 (weights l i) with t|t
    · exact .inl t
    exact .inr (by linarith)

theorem permissible [Fintype I] (p x y : Term I) :
    Rewriting.Permitted p x y ↔ Legal p ∧ Legal x ∧ Legal y ∧
      Ask (weights p) (weights x) (weights y) := by
  unfold Rewriting.Permitted Rewriting.Three
  simp only [Regroup.iff_weights,occurrence]
  constructor
  · rintro ⟨⟨l,m,n⟩,⟨f,g,h⟩,i,r,j,s,k,t,u⟩
    exact ⟨l,m,n,valid_weights _,valid_weights _,valid_weights _,f,g,h,i,j,k,r,s,t,u⟩
  rintro ⟨l,m,n,e⟩
  obtain ⟨i,j,k,r,s,t,u⟩ := e.reps
  exact ⟨⟨l,m,n⟩,⟨e.px,e.py,e.xy⟩,i,r,j,s,k,t,u⟩

theorem same_result [DecidableEq I] (x y : Term I) :
    Rewriting.equivalent x y = same x y :=
  Quantity.same_answer ((Rewriting.equivalent_iff _ _).trans
    ((Regroup.iff_weights _ _).trans (same_iff _ _).symm))

theorem agreement [DecidableEq I] [Fintype I] (p x y : Term I) :
    Rewriting.allowed p x y = allowed p x y :=
  Quantity.same_answer ((Rewriting.allowed_iff _ _ _).trans
    ((permissible _ _ _).trans (allowed_iff _ _ _).symm))

theorem match_numeral [DecidableEq I] [Fintype I] (ab : a ≠ b) (x : Term I) :
    Rewriting.accepts a b x = Realize.accept a b x := by
  have g (n : Count) : Rewriting.accepts a b x = some n ↔ Realize.accept a b x = some n :=
    (Rewriting.accepts_iff ab _ _).trans
      ((and_congr Iff.rfl ⟨Regroup.symm,Regroup.symm⟩).trans (Realize.accepts_iff ab _ _).symm)
  cases u : Rewriting.accepts a b x with
  | some k => exact ((g k).mp u).symm
  | none =>
    cases v : Realize.accept a b x with
    | some k => exact u.symm.trans ((g k).mpr v)
    | none => rfl

open Rewriting

theorem can_ask [Fintype I] (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (p x y : Term Label) :
    let assign := put (place a b c)
    ask p x y = true ↔ Legal (assign p) ∧ Legal (assign x) ∧ Legal (assign y) ∧
      Ask (weights (assign p)) (weights (assign x)) (weights (assign y)) :=
  (Rewriting.question ab ac bc _ _ _).trans (permissible _ _ _)

theorem started [Fintype I] (s : ReasonSpace.Paper.Laws I) :
    ∃ (t : ReasonSpace.Paper.Laws (Option I)) (u : ReasonSpace.Paper.Laws (Option (Option I)))
        (v : ReasonSpace.Paper.Laws (Option (Option (Option I)))),
      Extends s t ∧ Extends t u ∧ Extends u v ∧
      let a := some (some (Option.none : Option I))
      let b := some (Option.none : Option (Option I))
      let c := (Option.none : Option (Option (Option I)))
      let assign := put (place a b c)
      (∀ p x y, ask p x y = true ↔ Legal (assign p) ∧ Legal (assign x) ∧ Legal (assign y) ∧
        Ask (weights (assign p)) (weights (assign x)) (weights (assign y))) ∧
      (∀ x n, Rewriting.read x = some n ↔ Legal (assign x) ∧
        Regroup (assign x) (useAt a b n)) := by
  obtain ⟨t,u,v,x,y,z,r⟩ := Start.from_any s
  exact ⟨t,u,v,x,y,z,can_ask r.first r.second r.third,answer r.first r.second r.third⟩

end ReasonProblem.Roles
