import ReasonProblem.Recognition.Diagonal

/-! In every infinite family we can keep an infinite part and
reserve a nonempty disjoint piece. Only the proof makes these choices. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Evidence
noncomputable section
open Classical
variable {J : Type} [Fintype J]

structure Region (C : Laws J → Prop) where
  holds : Laws J → Prop
  local_test : Observable answer holds
  many : {s | C s ∧ holds s}.Infinite

variable {C : Laws J → Prop}

structure Split (a : Region C) where
  keep : Region C
  nested : ∀ s, keep.holds s → a.holds s
  part : Laws J → Prop
  local_test : Observable answer part
  hit : ∃ s, C s ∧ part s
  within : ∀ s, part s → a.holds s
  apart : ∀ s, part s → ¬keep.holds s

theorem splittable (a : Region C) : Nonempty (Split a) := by
  obtain ⟨s,cs,hs⟩ := a.many.nonempty
  obtain ⟨t,⟨ct,ht⟩,d⟩ := a.many.exists_notMem_finset {s}
  have ne : t ≠ s := by simpa using d
  obtain ⟨q,e⟩ := not_forall.mp (mt separate ne)
  let L (u : Laws J) := a.holds u ∧ answer u q = answer s q
  let R (u : Laws J) := a.holds u ∧ answer u q ≠ answer s q
  have l : Observable answer L := meet a.local_test (atom answer q (· = answer s q))
  have r : Observable answer R := meet a.local_test (atom answer q (· ≠ answer s q))
  by_cases k : {x | C x ∧ L x}.Infinite
  · exact ⟨⟨⟨L,l,k⟩,fun _ g => g.1,R,r,⟨t,ct,ht,e⟩,fun _ g => g.1,
      fun _ g h => g.2 h.2⟩⟩
  have b : {x | C x ∧ R x}.Infinite := by
    intro j
    apply a.many
    apply (Set.Finite.union (not_not.mp k) j).subset
    rintro u ⟨c,h⟩
    by_cases f : answer u q = answer s q
    · exact Or.inl ⟨c,h,f⟩
    exact Or.inr ⟨c,h,f⟩
  exact ⟨⟨⟨R,r,b⟩,fun _ g => g.1,L,l,⟨s,cs,hs,rfl⟩,fun _ g => g.1,
    fun _ g h => h.2 g.2⟩⟩

def splitAt (a : Region C) : Split a := Classical.choice (splittable a)

theorem infinite_gap (q : Question J) (h : ¬Finite {s // C s}) :
    ∃ P, Observable answer P ∧ Eludes C P := by
  let a : Region C :=
    ⟨fun _ => True,fun _ _ => ⟨[],fun _ _ => trivial⟩,by
      simp only [and_true]
      exact fun f => h (Set.Finite.to_subtype f)⟩
  let r (n : ℕ) := Nat.rec (motive := fun _ => Region C) a (fun _ u => (splitAt u).keep) n
  let D (i : ℕ) := (splitAt (r i)).part
  have nested (i j : ℕ) (le : i ≤ j) (s : Laws J) :
      (r j).holds s → (r i).holds s := by
    induction le with
    | refl => exact id
    | @step j _ ih => exact fun g => ih ((splitAt (r j)).nested s g)
  have diff (i j : ℕ) (lt : i < j) (s : Laws J) (u : D i s) (v : D j s) : False :=
    (splitAt (r i)).apart s u (nested _ _ lt s ((splitAt (r j)).within s v))
  have unique (i j : ℕ) (s : Laws J) (u : D i s) (v : D j s) : i = j := by
    rcases lt_trichotomy i j with k|k|k
    · exact (diff _ _ k _ u v).elim
    · exact k
    exact (diff _ _ k _ v u).elim
  obtain ⟨pick,bad⟩ := diagonal q D (fun i => (splitAt (r i)).hit) unique
  exact ⟨_,marks_open (D := D) (fun i => (splitAt (r i)).local_test) pick,bad⟩

theorem positive_iff (q : Question J) : RecognizesAll C ↔ Finite {s // C s} := by
  constructor
  · intro a
    by_contra h
    obtain ⟨P,g,b⟩ := infinite_gap q h
    apply b.1
    apply a
    intro s _ p
    obtain ⟨l,k⟩ := g s p
    exact ⟨l,fun t _ => k t⟩
  intro h P _
  exact ((either_side q).mp (finite_decides q h P)).1

end
end ReasonProblem.Recognition
