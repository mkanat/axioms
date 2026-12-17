import ReasonProblem.Possibility.Consistency

/-! Exactly when does a cover by finite evidence admit a finite subcover?
The ambient systems are the complete systems on the fixed finite labels. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Completions Evidence
variable {J T : Type} [Fintype J] {C : Laws J → Prop}

def Uniform (C : Laws J → Prop) :=
  ∀ q : Question J, ∃ n, ∀ t, C t → By t.r q n

def FiniteCover (C : Laws J → Prop) :=
  ∀ {T : Type} (P : T → Laws J → Prop), (∀ i, Observable answer (P i)) →
    (∀ s, C s → ∃ i, P i s) → ∃ l : List T, ∀ s, C s → ∃ i ∈ l, P i s

theorem By.mono {r : Weak J} {q : Question J} {m n : ℕ}
    (a : By r q m) (le : m ≤ n) : By r q n := by
  intro h
  obtain ⟨k,p,e,g,w⟩ := a h
  exact ⟨k,p,e.trans le,g,w⟩

theorem finite_cover (closed : Observable answer (fun s => ¬C s)) (uniform : Uniform C) :
    FiniteCover C := by
  intro T P localP covers
  choose b hb using uniform
  let D : Option T → Laws J → Prop := fun i s => i.elim (C s) fun j => ¬P j s
  have failed (i : Option T) : Observable answer (fun s => ¬D i s) := by
    cases i with
    | none => exact closed
    | some i => simpa only [D,Option.elim_some,not_not] using localP i
  by_contra! bad
  have fit : Selection.Fits (requests D b) (fun _ => True) := by
    intro ds
    let l := ds.filterMap (fun k => k.elim id (fun _ => none))
    obtain ⟨s,h,v⟩ := bad l
    refine ⟨s,trivial,?_⟩
    rintro (i|q) m
    · cases i with
      | none => exact h
      | some i => exact v i (List.mem_filterMap.mpr ⟨.inl (some i),m,rfl⟩)
    exact hb q s h
  obtain ⟨s,h,_⟩ := (fixed_bounds failed b).mpr fit
  obtain ⟨i,p⟩ := covers s (h none)
  exact h (some i) p

/-- Illegal trials have the same status in every system and supply
no witness. A successful trial only needs two legal answers. -/
theorem by_open (q : Question J) (n : ℕ) :
    Observable answer (fun t => By t.r q n) := by
  intro t h
  by_cases a : t.r q.p q.y q.x
  · refine ⟨[q],fun s k e => (e ?_).elim⟩
    exact Eq.mp (congrArg Prod.snd (k q (by simp))) a
  obtain ⟨i,p,m,ok,u⟩ := h a
  let z : Question J := ⟨_,_,_,ok⟩
  refine ⟨[z],fun s k _ => ⟨i,p,m,ok,?_⟩⟩
  exact fun w => u (Eq.mpr (congrArg Prod.snd (k z (by simp))) w)

theorem FiniteCover.uniform (h : FiniteCover C) : Uniform C := by
  intro q
  have g (s : Laws J) (_ : C s) : ∃ n, By s.r q n := by
    obtain ⟨b,hb⟩ := has_bound s
    exact ⟨_,hb q⟩
  obtain ⟨l,e⟩ := h _ (by_open q) g
  refine ⟨l.sum,fun t m => ?_⟩
  obtain ⟨n,hn,k⟩ := e t m
  exact k.mono (List.single_le_sum (fun i _ => Nat.zero_le i) n hn)

theorem FiniteCover.closed (h : FiniteCover C) :
    Observable answer (fun s => ¬C s) := by
  intro t no
  let P (q : Question J) (s : Laws J) := answer s q ≠ answer t q
  have cover (s : Laws J) (ok : C s) : ∃ q, P q s :=
    not_forall.mp (fun e => no (separate e ▸ ok))
  obtain ⟨l,e⟩ := h P (fun q => Evidence.atom answer q (· ≠ answer t q)) cover
  refine ⟨l,fun s a ok => ?_⟩
  obtain ⟨q,m,f⟩ := e s ok
  exact f (a q m).symm

theorem cover_iff : FiniteCover C ↔ Observable answer (fun s => ¬C s) ∧ Uniform C :=
  ⟨fun h => ⟨h.closed,h.uniform⟩,fun h => finite_cover h.1 h.2⟩

end ReasonProblem.Possibility
