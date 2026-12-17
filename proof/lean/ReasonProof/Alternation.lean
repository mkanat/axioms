import ReasonProof.LocalCases
import ReasonProof.Trials

/-!
§11.5. Express the alternating subjects by ordinary space records. Compare
the table obtained by the general reduction to the two directly executable
ones. Old and new columns are evaluated in the very same completion.
-/
namespace ReasonProof.Alternation
open ReasonSpace.Paper LocalCases Table
open Switch (State goal swap two one)
noncomputable section
variable {C : Type}

def preference : Bool → Entry (Fin 3)
  | false => ⟨atom 0, atom 1, atom 2, ask_atoms (by decide) (by decide) (by decide),
      true, false, .inl rfl⟩
  | true => ⟨atom 1, atom 0, atom 2, ask_atoms (by decide) (by decide) (by decide),
      true, false, .inl rfl⟩

theorem read (s : Laws (Fin 3)) (i : Bool) :
    (preference i).holds s.r ↔ goal (s, i) := by
  cases i <;> simp [preference, Entry.holds, goal, Switch.first, Switch.second, Laws.favors]

def view (i c : Bool) := preference (if c then !i else i)

theorem observe (s : Laws (Fin 3)) (i c : Bool) :
    (view i c).holds s.r ↔ two c (s, i) := by
  cases c
  · exact read s i
  exact read s (!i)

theorem facts (s : Laws (Fin 3)) (i : Bool) :
    Fits s.r [preference i, preference (!i)] ↔ Switch.start (s, i) := by
  constructor
  · intro h
    exact ⟨(read s i).mp (h _ (.head _)), (read s (!i)).mp (h _ (.tail _ (.head _)))⟩
  intro h e m
  simp only [List.mem_cons, List.not_mem_nil, or_false] at m
  rcases m with rfl|rfl
  · exact (read s i).mpr h.1
  exact (read s (!i)).mpr h.2

variable (pick : C → Bool)

def base (i : Bool) : Case C :=
  ⟨3, [preference i, preference (!i)], view i ∘ pick⟩

def move (i : Bool) : Case (C ⊕ C) :=
  ⟨3, [], Sum.elim (view i ∘ pick) (view (!i) ∘ pick)⟩

def both {D : Type} (f : Bool → Case D) := [f false, f true]

theorem choose {D : Type} (f : Bool → Case D) (r : Row D) :
    (∃ b ∈ both f, Realizes b r) ↔ ∃ i, Realizes (f i) r := by
  constructor
  · rintro ⟨b, k, h⟩
    simp only [both, List.mem_cons, List.not_mem_nil, or_false] at k
    rcases k with rfl|rfl
    · exact ⟨false, h⟩
    exact ⟨true, h⟩
  rintro ⟨i, h⟩
  exact ⟨_, by cases i <;> simp [both], h⟩

theorem starts (r : Row C) :
    start (both (base pick)) r ↔ ∃ x, Switch.start x ∧ reads (two ∘ pick) r x := by
  refine (choose _ _).trans ?_
  constructor
  · rintro ⟨i, s, h, k⟩
    exact ⟨(s, i), (facts s i).mp h, fun c => (k c).trans (observe s i (pick c))⟩
  rintro ⟨⟨s, i⟩, h, k⟩
  exact ⟨i, s, (facts s i).mpr h, fun c => (k c).trans (observe s i (pick c)).symm⟩

theorem moves (r t : Row C) :
    step (both (move pick)) r t ↔ ∃ x,
      reads (two ∘ pick) r x ∧ reads (two ∘ pick) t (swap x) := by
  refine (choose _ _).trans ?_
  constructor
  · rintro ⟨i, s, _, k⟩
    exact ⟨(s, i), fun c => (k (.inl c)).trans (observe s i (pick c)),
      fun c => (k (.inr c)).trans (observe s (!i) (pick c))⟩
  rintro ⟨⟨s, i⟩, h, k⟩
  refine ⟨i, s, fun _ m => (List.not_mem_nil m).elim, ?_⟩
  rintro (c|c)
  · exact (h c).trans (observe s i (pick c)).symm
  exact (k c).trans (observe s (!i) (pick c)).symm

variable [Fintype C]

def generated := table (both (base pick)) (both (move pick))

theorem exact_cases :
    Exact Switch.start Switch.step (two ∘ pick) (generated pick) := by
  classical
  constructor
  · intro r m
    exact (starts pick r).mp ((base_iff _ _ _).mp m)
  · intro x h
    let r : Row C := fun c => decide (two (pick c) x)
    have see : reads (two ∘ pick) r x := fun c => decide_eq_true_iff
    exact ⟨r, (base_iff _ _ r).mpr ((starts pick r).mpr ⟨x, h, see⟩), see⟩
  · intro p m
    obtain ⟨x, a, b⟩ := (moves pick p.1 p.2).mp ((edge_iff _ _ _ _).mp m)
    exact ⟨x, swap x, rfl, a, b⟩
  · intro x y e
    change y = swap x at e
    subst y
    let r : Row C := fun c => decide (two (pick c) x)
    let t : Row C := fun c => decide (two (pick c) (swap x))
    have a : reads (two ∘ pick) r x := fun c => decide_eq_true_iff
    have b : reads (two ∘ pick) t (swap x) := fun c => decide_eq_true_iff
    exact ⟨(r,t), (edge_iff _ _ _ _).mpr ((moves pick r t).mpr ⟨x, a, b⟩), a, b⟩

/-- The same verdict as the two finite, hand-listed tables. -/
theorem results :
    (∀ c, c ∈ selected (both (base (id : Bool → Bool))) (both (move id))) ∧
    () ∉ selected (both (base (fun _ : Unit => false))) (both (move (fun _ => false))) := by
  constructor
  · intro c
    apply (decides (exact_cases (id : Bool → Bool)) Finset.univ.toList
      (fun d => Finset.mem_toList.mpr (Finset.mem_univ d)) c).mpr
    apply (decides Switch.exact_table [false,true] (by intro d; cases d <;> simp) c).mp
    rw [Switch.result.1]
    cases c <;> simp
  intro h
  have sol := (decides (exact_cases (fun _ : Unit => false)) Finset.univ.toList
    (fun d => Finset.mem_toList.mpr (Finset.mem_univ d)) ()).mp h
  have kept := (decides Switch.exact_one [()] (by intro d; cases d; exact .head _) ()).mpr sol
  rw [Switch.result.2] at kept
  exact List.not_mem_nil kept

end
end ReasonProof.Alternation
