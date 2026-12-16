import ReasonProblem.Logic.Attach
import ReasonProblem.Logic.Recognize

/-! Connect the result on arbitrary current participants to the
proof transformation on supplied numeral expressions. -/
namespace ReasonProblem.Contribution
open ReasonSpace ReasonSpace.Paper Current
variable {I : Type} [Fintype I] {a b : I}

theorem from_contribution (Q : Count → Prop) (z : Q zero)
    (f : ∀ x, Q x → Q (next x)) (x : Count) : Q x := by
  have ne : false ≠ true := Bool.false_ne_true
  -- A supplied spelling has a leaf B. Reading that spelling suffices.
  have pos (n : Count) : 0 < weights n.val true := by
    obtain ⟨t,h⟩ := n
    induction t with
    | point =>
      cases h
      change 0 < atom true true
      simp
    | joint l r _ ih =>
      cases h with
      | more k =>
        change 0 < pair (atom false) (weights r) true
        rw [pair_apply,atom_apply,ite_eq_right ne,zero_add]
        exact half_pos (ih k)
  let P := fun w => ∀ n : Count, weights n.val = w → Q n
  have step : Step true P := by
    rintro _ _ _ ih ⟨t,h⟩ rfl
    cases h with
    | base => exact z
    | @more t ht =>
      have lt : atom false ≠ weights t := by
        intro e
        have g : 0 < weights t true := pos ⟨_,ht⟩
        rw [← e,atom_apply,ite_eq_right ne] at g
        exact lt_irrefl _ g
      have q := ih (atom false) (weights t) (atom_valid false) (valid_weights t)
        lt (by simp) rfl ⟨t,ht⟩ rfl
      exact f ⟨t,ht⟩ q
  exact removal P step (valid_weights _) (pos x) x rfl

/-- This verification of Rigid uses neither Attach.rigid nor induction
on the numeral grammar. -/
theorem by_contribution : Attach.Rigid := by
  intro g h s
  exact from_contribution (fun x => g x = x) h fun n hn => (s n).trans (congrArg next hn)

/-- The checked numeral produced by the finite search gives a participant
satisfying *any* of the local specifications in exact_range. -/
theorem membership [DecidableEq I] {D : W I → Prop} (ab : a ≠ b)
    (valid : ∀ x, D x → Valid x) (base : D (atom b))
    (more : ∀ y, D y → D (pair (atom a) y)) (cases : Cases a b D)
    (t : Term I) :
    (Recognize.read a b t).isSome = true ↔ D (weights t) := by
  rw [exact_range ab valid base more cases,Option.isSome_iff_exists]
  exact exists_congr fun _ => Recognize.exact_read ab t _

/-- An individual cannot be its own legal companion. Dropping this
legality condition really would add an extraneous solution. -/
theorem illegal_extension (ab : a ≠ b) :
    let D := fun w => Named a b w ∨ w = atom a
    (∀ w, D w → Valid w) ∧ D (atom b) ∧
    (∀ w, D w → D (pair (atom a) w)) ∧
    (∀ w, D w → w = atom b ∨ ∃ v, D v ∧ w = pair (atom a) v) ∧
    ¬ Cases a b D := by
  intro D
  obtain ⟨valid,base,more,cases⟩ := named_laws ab
  refine ⟨?_,.inl base,?_,?_,fun c => apart c ab (.inr rfl) rfl⟩
  · rintro _ (h|rfl)
    · exact valid _ h
    · exact atom_valid _
  · rintro _ (h|rfl)
    · exact .inl (more _ h)
    · exact .inr (pair_self _)
  rintro w (h|rfl)
  · rcases cases w h with e|⟨y,d,_,e⟩
    · exact .inl e
    · exact .inr ⟨y,.inl d,e⟩
  exact .inr ⟨_,.inr rfl,(pair_self _).symm⟩

end ReasonProblem.Contribution
