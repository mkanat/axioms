import Knowing.Sample
import Knowing.Substitute

/-!
# A monotone subproblem inside a Boolean circuit

A mask H chooses rows. A reference permutation ρ chooses their columns
and fixes the complementary matching. An input is a graph on the chosen
rows, with columns named by their preimages under ρ. We evaluate the
outside literals normally, and replace all inside negative leaves by
false. This loses some accepting traces. It cannot cause a false positive.
-/

namespace Knowing.Split.Window
open Matching Finset Equiv
variable {V : Type} [DecidableEq V] (H : V → Bool) (ρ : Equiv.Perm V)

abbrev Rows {V : Type} (H : V → Bool) := {i : V // H i = true}

def inside (i j : V) := H i = true ∧ H (ρ.symm j) = true

private instance (i j : V) : Decidable (inside H ρ i j) :=
  inferInstanceAs (Decidable (H i = true ∧ H (ρ.symm j) = true))

def plus (i j : V) : Port (Rows H) :=
  if h : inside H ρ i j then .input ⟨i,h.1⟩ ⟨ρ.symm j,h.2⟩
  else .value (decide (ρ i = j))

def minus (i j : V) : Port (Rows H) :=
  if inside H ρ i j then .value false else .value (decide (ρ i ≠ j))

def reduce (a : Form V) := a.sub (plus H ρ) (minus H ρ)

def fill (g : Graph (Rows H)) : Graph V := fun i j =>
  if h : inside H ρ i j then g ⟨i,h.1⟩ ⟨ρ.symm j,h.2⟩ else ρ i = j

omit [DecidableEq V] in
theorem restrict [Fintype V] {g : Graph (Rows H)} (ok : perfect (fill H ρ g)) :
    perfect g := by
  obtain ⟨π,hπ⟩ := ok
  have inner (x : Rows H) : inside H ρ x (π x) := by
    by_contra h
    have e := hπ x
    rw [fill,dite_eq_right h] at e
    apply h
    exact ⟨x.property,by rw [← e,Equiv.symm_apply_apply]; exact x.property⟩
  let f (x : Rows H) : Rows H := ⟨ρ.symm (π x),(inner x).2⟩
  have inj : Function.Injective f := by
    intro x y he
    exact Subtype.ext (π.injective (ρ.symm.injective (congrArg Subtype.val he)))
  refine ⟨Equiv.ofBijective f ⟨inj,Finite.surjective_of_injective inj⟩,?_⟩
  intro x
  have h := hπ x
  rw [fill,dite_eq_left (inner x)] at h
  exact h

theorem sound [Fintype V] {a : Form V} (ok : Certified a) : Certified (reduce H ρ a) := by
  intro g h
  apply restrict H ρ
  apply ok
  refine Form.sub_sound _ _ a ?_ ?_ h
  · intro i j
    unfold plus fill
    split
    · exact id
    · simp [Port.read,Form.holds]
  · intro i j
    unfold minus fill
    split
    · simp [Port.read,Form.holds]
    · simp [Port.read,Form.holds]

variable (π : Equiv.Perm (Rows H))

def complete := ρ * Equiv.Perm.ofSubtype π

omit [DecidableEq V] in
theorem on_row (x : Rows H) : complete H ρ π x = ρ (π x) := by
  rw [complete,Equiv.Perm.mul_apply,Equiv.Perm.ofSubtype_apply_coe]

private theorem accepts_positive (i : V) :
    (plus H ρ i (complete H ρ π i)).read.holds false (matrix π) := by
  by_cases hi : H i = true
  · let x : Rows H := ⟨i,hi⟩
    change (plus H ρ x (complete H ρ π x)).read.holds false (matrix π)
    rw [on_row]
    have ok : inside H ρ x (ρ (π x)) := ⟨hi,by simp [(π x).property]⟩
    rw [plus,dite_eq_left ok]
    change π x = _
    exact Subtype.ext (ρ.symm_apply_apply _).symm
  · have ne : ¬inside H ρ i (complete H ρ π i) := fun h => hi h.1
    rw [plus,dite_eq_right ne]
    have eq : complete H ρ π i = ρ i := by
      rw [complete,Equiv.Perm.mul_apply,Equiv.Perm.ofSubtype_apply_of_not_mem π hi]
    simp [Port.read, Form.holds, eq]

private theorem accepts_negative (Z : Finset (V × V))
    (legal : ∀ i, (i,complete H ρ π i) ∉ Z) (safe : clean (complete H ρ π) Z H)
    (e) (he : e ∈ Z) : (minus H ρ e.1 e.2).read.holds false (matrix π) := by
  obtain ⟨i,j⟩ := e
  have ne : ¬inside H ρ i j := by
    intro h
    let y : Rows H := ⟨ρ.symm j,h.2⟩
    have eq : complete H ρ π (π.symm y) = j := by
      rw [on_row,Equiv.apply_symm_apply]
      exact ρ.apply_symm_apply j
    have rev := (complete H ρ π).eq_symm_apply.mpr eq
    exact safe _ he ⟨h.1,rev ▸ (π.symm y).property⟩
  have absent : ρ i ≠ j := by
    intro h
    have out : H i ≠ true := fun hi => ne ⟨hi,by rw [← h,Equiv.symm_apply_apply]; exact hi⟩
    apply legal i
    rw [complete, Equiv.Perm.mul_apply, Equiv.Perm.ofSubtype_apply_of_not_mem π out,h]
    exact he
  simp [minus,ne,Port.read,Form.holds,absent]

theorem keeps {D S : Finset V} {Z : Finset (V × V)} {a : Form V}
    (tr : Trace false (complete H ρ π) D Z a S)
    (legal : ∀ i, (i,complete H ρ π i) ∉ Z) (safe : clean (complete H ρ π) Z H) :
    (reduce H ρ a).holds false (matrix π) :=
  tr.sub_accept _ _ (accepts_positive H ρ π) (accepts_negative H ρ π Z legal safe)

end Knowing.Split.Window
