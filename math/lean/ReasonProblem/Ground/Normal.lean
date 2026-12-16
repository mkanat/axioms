import ReasonProblem.Ground.Interpretation
import ReasonProblem.Rewriting.Names

/-! Normalize a grouping on two written labels by the equations
for regrouping alone. Equal pairs in this proof never give an
instruction to form an illegal Collection. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

namespace Normal
open ReasonSpace.Term

/-- Pair the middle with a word. -/
def middle : List Bool → List Bool
  | [] => []
  | i :: w => i :: (!i) :: w

/-- Pair two words. Work from the tails to their outermost marks. -/
def combine : List Bool → List Bool → List Bool
  | [],v => middle v
  | i :: u,[] => middle (i :: u)
  | i :: u,j :: v =>
    let w := combine u v
    if i = j then i :: w else middle w

inductive Shape where
  | edge (i : Bool)
  | text (w : List Bool)

def join : Shape → Shape → Shape
  | .edge i,.edge j => if i = j then .edge i else .text []
  | .edge i,.text v => .text (i :: v)
  | .text u,.edge j => .text (j :: u)
  | .text u,.text v => .text (combine u v)

def term (a b : I) : Shape → Term I
  | .edge i => point (if i then b else a)
  | .text w => spell a b w

theorem lawful (ab : a ≠ b) (s : Shape) : Legal (term a b s) := by
  cases s with
  | edge => exact .single _
  | text => exact Formation.written ab _

variable (a b : I)

theorem pair_middle (w : List Bool) :
    Regroup (joint (spell a b []) (spell a b w)) (spell a b (middle w)) := by
  cases w with
  | nil => exact .keep _
  | cons i w =>
    cases i
    · exact (Regroup.exchange _ _ _ _).trans (.inside (.keep _) (.refl _))
    exact ((Regroup.inside (.swap _ _) (.refl _)).trans (.exchange _ _ _ _)).trans
      (.inside (.keep _) (.refl _))

theorem pair_text (u v : List Bool) :
    Regroup (joint (spell a b u) (spell a b v)) (spell a b (combine u v)) := by
  induction u generalizing v with
  | nil => exact pair_middle a b _
  | cons i u ih =>
    cases v with
    | nil => exact (Regroup.swap _ _).trans (pair_middle a b _)
    | cons j v =>
      cases i <;> cases j
      · exact (Regroup.exchange _ _ _ _).trans (.inside (.keep _) (ih v))
      · exact (Regroup.exchange _ _ _ _).trans
          ((Regroup.inside (.refl _) (ih v)).trans (pair_middle a b _))
      · exact (Regroup.exchange _ _ _ _).trans
          ((Regroup.inside (.swap _ _) (ih v)).trans (pair_middle a b _))
      exact (Regroup.exchange _ _ _ _).trans (.inside (.keep _) (ih v))

theorem pair_shape (u v : Shape) :
    Regroup (joint (term a b u) (term a b v)) (term a b (join u v)) := by
  cases u with
  | edge i =>
    cases v with
    | edge j =>
      cases i <;> cases j
      · exact .keep _
      · exact .refl _
      · exact .swap _ _
      exact .keep _
    | text => exact .refl _
  | text u =>
    cases v with
    | edge => exact .swap _ _
    | text => exact pair_text a b _ _

def form (f : J → Bool) : Term J → Shape
  | .point i => .edge (f i)
  | .joint l r => join (form f l) (form f r)

def copy (a b : I) (f : J → Bool) := Rewriting.fill (fun i => term a b (.edge (f i)))

theorem normal (f : J → Bool) (x : Term J) :
    Regroup (copy a b f x) (term a b (form f x)) := by
  induction x with
  | point => exact .refl _
  | joint _ _ l r => exact (Regroup.inside l r).trans (pair_shape _ _ _ _)

theorem mapped {x y : Term J} (f : J → Bool) (e : Regroup x y) :
    Regroup (copy a b f x) (copy a b f y) := by
  exact Rewriting.apply_to (fun i => if f i then b else a) e

theorem keeps (f : I → Bool) (x : f a = false) (y : f b = true) (w : List Bool) :
    copy a b f (spell a b w) = spell a b w := by
  induction w with
  | nil =>
    change joint (term a b (.edge (f a))) (term a b (.edge (f b))) = _
    rw [x,y]
    rfl
  | cons i w ih =>
    cases i
    · change joint (term a b (.edge (f a))) (copy a b f (spell a b w)) = _
      rw [x,ih]
      rfl
    change joint (term a b (.edge (f b))) (copy a b f (spell a b w)) = _
    rw [y,ih]
    rfl

section
variable {a b : I}

theorem never_edge (ab : a ≠ b) (i : Bool) (w : List Bool) :
    ¬Regroup (term a b (.edge i)) (spell a b w) := by
  cases i
  · intro e
    exact (Formation.inner w).1.not_le (Formation.test ab
      (Formation.left a b) (Formation.reads _ _ _) e).2
  intro e
  exact (Formation.inner w).2.not_le (Formation.test ab
    (Formation.right a b) (Formation.reads _ _ _) e).1

theorem unique (ab : a ≠ b) (p q : Shape) (h : Regroup (term a b p) (term a b q)) :
    p = q := by
  cases p with
  | edge i =>
    cases q with
    | edge j =>
      cases i <;> cases j
      · rfl
      · exact (ab ((Rewriting.path h b).mpr rfl)).elim
      · exact (ab ((Rewriting.path h.symm b).mpr rfl)).elim
      rfl
    | text w => exact (never_edge ab i w h).elim
  | text w =>
    cases q with
    | edge i => exact (never_edge ab i w h.symm).elim
    | text v => exact congrArg Shape.text ((Formation.same_writing ab w v).mp h)

/-- Only the two indicated values of f matter on a genuine writing.
A foreign label will be rejected by the separate test on the original. -/
theorem recovers (ab : a ≠ b) (f : I → Bool) (x : f a = false) (y : f b = true)
    {t : Term I} {w : List Bool} (h : Regroup t (spell a b w)) :
    form f t = .text w := by
  have e := (normal a b f t).symm.trans (mapped a b f h)
  rw [keeps a b f x y w] at e
  exact unique ab _ _ e

theorem canonical (t : Term Bool) : Regroup t (term false true (form id t)) := by
  have k : copy false true id t = t := by
    induction t with
    | point i => cases i <;> rfl
    | joint u v l r => exact congrArg₂ joint l r
  have e := normal false true id t
  rw [k] at e
  exact e

theorem criterion (t u : Term Bool) :
    Regroup t u ↔ form id t = form id u := by
  apply (Rewriting.sides (canonical t) (canonical u)).trans
  refine ⟨unique Bool.false_ne_true _ _,?_⟩
  intro h
  rw [h]
  exact .refl _

end

end Normal
end ReasonProblem.Ground
