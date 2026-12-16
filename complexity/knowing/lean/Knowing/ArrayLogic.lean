import Knowing.Arrays

/-! # Filtering a list and evaluating bounded predicates -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

variable {I : Type} {e : I → Word} {A : I → Type} [∀ i, Code (A i)]
  {l u : ∀ i, List (A i)} {a : ∀ i, A i} {p q : I → Prop}

theorem Rows.congr (h : Rows e l) (eq : ∀ i, l i = u i) : Rows e u := by
  rwa [← funext eq]

theorem Test.byCases (h : Test e p)
    (yes : Test (Fast.on e p) (fun i => q i.val))
    (no : Test (Fast.on e (fun x => ¬p x)) (fun i => q i.val)) : Test e q := by
  classical
  have m : E e (fun i => Decidable.decide (q i)) := h.cases yes.decide no.decide
  exact m.test.iff fun _ => decide_eq_true_iff

theorem known (h : ∀ i, p i) : Test e p := (fixed true).test.iff fun i => by simp [h i]

theorem impossible (h : ∀ i, ¬p i) : Test e p := (fixed false).test.iff fun i => by simp [h i]

theorem Rows.nonempty (h : Rows e l) : Test e (fun i => l i ≠ []) :=
  ((fixed 0).lt h.size).iff fun _ => List.length_pos_iff

theorem Rows.selected (h : Rows e l) (pos : ∀ i, l i ≠ []) :
    ∃ a, E e a ∧ ∀ i, a i ∈ l i :=
  ⟨_,h.get (fixed 0) (fun i => List.length_pos_iff.mpr (pos i)),
    fun _ => List.getElem_mem _⟩

theorem Rows.filter (h : Rows e l) {P : ∀ i, A i → Bool}
    (t : Test (indexed e (fun i => (l i).length))
      (fun x => P x.1 ((l x.1).get x.2) = true)) :
    Rows e (fun i => (l i).filter (P i)) := by
  have valid (i : I) : (l i).flatMap (fun a => if P i a then [a] else []) =
      (l i).filter (P i) := by
    induction l i with
    | nil => rfl
    | cons a l ih => cases eq : P i a <;> simp [eq,ih]
  refine Rows.congr (l:=fun i => (l i).flatMap (fun a => if P i a then [a] else [])) ?_ valid
  apply h.flatMap
  apply t.cases
  · exact (h.entry.on _).singleton.congr fun x => (ite_eq_left x.property).symm
  exact nil.congr fun x => (ite_eq_right x.property).symm

theorem Rows.exists_mem (h : Rows e l) {P : ∀ i, A i → Prop}
    (t : Test (indexed e (fun i => (l i).length)) (fun x => P x.1 ((l x.1).get x.2))) :
    Test e (fun i => ∃ a ∈ l i, P i a) := by
  classical
  have b := h.filter (P:=fun i a => Decidable.decide (P i a)) (t.iff fun _ => by simp)
  apply b.nonempty.iff
  intro i
  constructor
  · intro h
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil _ h
    exact ⟨x,(List.mem_filter.mp m).1,of_decide_eq_true (List.mem_filter.mp m).2⟩
  rintro ⟨x,hx,hp⟩
  exact List.ne_nil_of_mem (List.mem_filter.mpr ⟨hx,decide_eq_true hp⟩)

theorem Rows.forall_mem (h : Rows e l) {P : ∀ i, A i → Prop}
    (t : Test (indexed e (fun i => (l i).length)) (fun x => P x.1 ((l x.1).get x.2))) :
    Test e (fun i => ∀ a ∈ l i, P i a) :=
  (h.exists_mem (P:=fun i a => ¬P i a) t.not).not.iff fun i => by simp

theorem Rows.mem (h : Rows e l) (k : E e a) : Test e (fun i => a i ∈ l i) :=
  (h.exists_mem (P:=fun i x => x = a i) (h.entry.eq (k.ix _))).iff fun i => by simp

theorem exists_ix {n : I → ℕ} (h : E e n) {P : ∀ i, Fin (n i) → Prop}
    (t : Test (indexed e n) (fun x => P x.1 x.2)) : Test e (fun i => ∃ j, P i j) := by
  obtain ⟨f,hf,ef⟩ := h.nat
  obtain ⟨g,hg,eg⟩ := t
  have a := hf.exists_lt (stageP.comp hg)
  refine ⟨_,a,fun i => ?_⟩
  simp only [ef,List.any_eq_true,List.mem_range]
  constructor
  · rintro ⟨j,hj,b⟩
    exact ⟨⟨j,hj⟩,(eg ⟨i,⟨j,hj⟩⟩).mp b⟩
  rintro ⟨j,b⟩
  exact ⟨j.val,j.isLt,(eg ⟨i,j⟩).mpr b⟩

theorem forall_ix {n : I → ℕ} (h : E e n) {P : ∀ i, Fin (n i) → Prop}
    (t : Test (indexed e n) (fun x => P x.1 x.2)) : Test e (fun i => ∀ j, P i j) :=
  (exists_ix h (P:=fun i j => ¬P i j) t.not).not.iff fun _ => by simp

end Knowing.Fast
