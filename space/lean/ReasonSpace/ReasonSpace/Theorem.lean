import ReasonSpace.Recovery

/-! §26 and §29. The premise of representation contains only a finite type
of labels and the comparative laws on its finite expressions. -/
noncomputable section
namespace ReasonSpace.Paper
universe u
variable {I : Type u} [Fintype I] {s : Laws I}

theorem Base.Encodes.represents {c : Base s} {V : Type u} [NormedAddCommGroup V]
    [InnerProductSpace ℝ V] {p : I → V} (h : c.Encodes p) : RepresentsAll p s := by
  have eq : s.r = Paper.read p := by
    funext t x y
    exact propext ⟨fun a => ⟨s.domain a,(h.recover (s.domain a)).mp a⟩,
      fun a => (h.recover a.1).mpr a.2⟩
  refine ⟨?_,eq⟩
  intro i j e
  by_contra ne
  apply s.separation c.N ne
  rw [eq]
  apply sameAnswers
  simpa using e

/-- Main paper A.13. In particular no geometric space, common context law,
metric, or ranking of pair differences occurs among the premises. -/
theorem Laws.representation (t : Laws I) :
    ∃ (V : Type u) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V),
      FiniteDimensional ℝ V ∧ Module.finrank ℝ V ≤ Fintype.card I - 1 ∧
      ∃ p : I → V, RepresentsAll p t := by
  classical
  by_cases N : 3 ≤ Fintype.card I
  · let _ : Nonempty I := Fintype.card_pos_iff.mp (by omega)
    obtain ⟨b,h⟩ := exists_full (I := I)
    let c : Base t := ⟨b,h,N⟩
    obtain ⟨V,g,r,d,k,p,H⟩ := c.coordinates
    exact ⟨V,g,r,d,k,p,H.represents⟩
  have empty (V : Type u) [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : I → V) :
      t.r = Paper.read p := by
    funext a x y
    exact propext ⟨fun h => (N (t.domain h).three).elim,fun h => (N h.1.three).elim⟩
  by_cases m : Fintype.card I < 2
  · let _ := Fintype.card_le_one_iff_subsingleton.mp (show Fintype.card I ≤ 1 by omega)
    let V := EuclideanSpace ℝ (ULift.{u} (Fin 0))
    exact ⟨V,inferInstance,inferInstance,inferInstance,by simp [V],fun _ => 0,
      fun _ _ _ => Subsingleton.elim ..,empty V _⟩
  let V := EuclideanSpace ℝ (ULift.{u} (Fin 1))
  let p : I → V := fun i => WithLp.toLp 2 fun _ => ((Fintype.equivFin I i).val:ℝ)
  refine ⟨V,inferInstance,inferInstance,inferInstance,by simp [V];omega,p,?_,empty V p⟩
  intro i j e
  have a : ((Fintype.equivFin I i).val:ℝ) = (Fintype.equivFin I j).val :=
    congrArg (fun v : V => v.ofLp (ULift.up 0)) e
  exact (Fintype.equivFin I).injective (Fin.ext (Nat.cast_injective (R := ℝ) a))

/-- The two bits are weak preference in the named and reversed orders.
Both true encodes a tie. An entry must pass Participation. -/
structure Entry (I : Type*) [Fintype I] where
  subject : W I
  first : W I
  second : W I
  legal : Ask subject first second
  forward : Bool
  backward : Bool
  answer : forward ∨ backward

def Entry.holds (e : Entry I) (r : Weak I) :=
  (e.forward ↔ r e.subject e.first e.second) ∧ (e.backward ↔ r e.subject e.second e.first)

def Fits (r : Weak I) (l : List (Entry I)) := ∀ e ∈ l, e.holds r

theorem consistent_iff (l : List (Entry I)) :
    (∃ t : Laws I, Fits t.r l) ↔
    ∃ (V : Type u) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V),
      FiniteDimensional ℝ V ∧ Module.finrank ℝ V ≤ Fintype.card I - 1 ∧
      ∃ p : I → V, Function.Injective p ∧ Fits (read p) l := by
  constructor
  · rintro ⟨t,h⟩
    obtain ⟨V,g,r,d,k,p,i,e⟩ := t.representation
    exact ⟨V,g,r,d,k,p,i,by rwa [← e]⟩
  rintro ⟨V,g,r,_,_,p,i,h⟩
  exact ⟨ofDrawing p i,h⟩
end ReasonSpace.Paper
