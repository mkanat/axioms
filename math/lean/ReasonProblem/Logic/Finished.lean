import ReasonProblem.Logic.Structural
import ReasonSpace.Foundations.Regrouping

/-! Apply the general argument to the space paper's expressions.
The reverse comparisons in FinishedComparison use the old induction rules. -/
namespace ReasonProblem.Structural.Descriptions
open ReasonSpace Term Paper
variable {I : Type} {t l r : Term I}

def atom (s : Term I) := ∃ i, s = point i

/-- Pure writing permits repeated references. -/
def fork (x y s : Term I) := s = joint x y

/-- For an actual operation the two inputs must name distinct participants. -/
def permissible (x y s : Term I) := s = joint x y ∧ ¬ Regroup x y

abbrev Written (s : Term I) := Finished atom fork s
abbrev Made (s : Term I) := Finished atom permissible s

theorem write_label (i : I) : Written (point i) :=
  leaf atom fork _ ⟨i,rfl⟩

theorem write_pair (hl : Written l) (hr : Written r) : Written (joint l r) :=
  join atom fork _ _ _ rfl hl hr

theorem make_label (i : I) : Made (point i) :=
  leaf atom permissible _ ⟨i,rfl⟩

theorem make_pair (hl : Made l) (hr : Made r) (diff : ¬Regroup l r) : Made (joint l r) :=
  join atom permissible _ _ _ ⟨rfl,diff⟩ hl hr

theorem written_induction (P : Term I → Prop)
    (single : ∀ i, P (point i)) (pair : ∀ x y, P x → P y → P (joint x y)) :
    ∀ s, Written s → P s :=
  structural atom fork P (fun _ ⟨i,h⟩ => h.symm ▸ single i)
    (fun x y _ h _ _ a b => Eq.mpr (congrArg P h) (pair x y a b))

theorem made_induction (P : Term I → Prop)
    (single : ∀ i, P (point i))
    (pair : ∀ x y, Made x → Made y → (¬Regroup x y) → P x → P y → P (joint x y)) :
    ∀ s, Made s → P s :=
  structural atom permissible P (fun _ ⟨i,h⟩ => h.symm ▸ single i)
    (fun x y _ h hx hy a b => Eq.mpr (congrArg P h.1) (pair x y hx hy h.2 a b))

theorem is_written : ∀ s : Term I, Made s → Written s :=
  made_induction Written write_label (fun _ _ _ _ _ a b => write_pair a b)

theorem is_legal : ∀ s : Term I, Made s → Legal s :=
  made_induction Legal Legal.single (fun _ _ _ _ k a b => .group a b k)

/-- The hypotheses on the children can use the space paper's Legal directly. -/
theorem legal_induction (P : Term I → Prop)
    (single : ∀ i, P (point i))
    (pair : ∀ x y, Legal x → Legal y → (¬Regroup x y) → P x → P y → P (joint x y)) :
    ∀ s, Made s → P s :=
  made_induction P single
    (fun l r a b => pair l r (is_legal _ a) (is_legal _ b))

/-- The space paper's formation clauses supply closure. -/
theorem closed_legal : Below (localRule atom permissible Legal) (@Legal I) :=
  fun _ f => f.elim (fun ⟨i,h⟩ => h.symm ▸ Legal.single i)
    (fun ⟨_,_,k,a,b⟩ => Eq.mpr (congrArg Legal k.1) (.group a b k.2))

theorem legal_induction_iff :
    Induction (localRule atom permissible) (@Legal I) ↔
      NoExtra (localRule atom permissible) (@Legal I) :=
  induction_iff (positive atom permissible) closed_legal

end ReasonProblem.Structural.Descriptions
