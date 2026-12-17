import Knowing.RouteBudget

/-! # An allocation remembers all answered inspections -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]

structure Stocks (X Y : Type) where
  active : Finset X
  slots : X → Finset Y

def Stocks.blocked (p : Stocks X Y) (Q : Finset Y) := Q ∪ p.active.biUnion p.slots

def Stocks.owners (p : Stocks X Y) (y : Y) :=
  p.active.filter (fun x => y ∈ p.slots x)

structure Stage (G : Board X Y) (Q : Finset Y) (p : Stocks X Y) : Prop where
  legal : Batch G p.active ∅ p.slots
  room : Room G p.active (p.blocked Q)

structure Keeps (Q : Finset Y) (p t : Stocks X Y) : Prop where
  sub : p.active ⊆ t.active
  same : ∀ x ∈ p.active, t.slots x = p.slots x
  hold : ∀ y ∈ Q, t.owners y = p.owners y

variable {G : Board X Y} {Q U : Finset Y} {p t z : Stocks X Y}

omit [DecidableEq X] in
theorem Keeps.self (Q : Finset Y) (p : Stocks X Y) : Keeps Q p p :=
  ⟨Subset.rfl,fun _ _ => rfl,fun _ _ => rfl⟩

omit [DecidableEq X] in
theorem Keeps.trans (h : Keeps Q p t) (k : Keeps U t z) (sub : Q ⊆ U) :
    Keeps Q p z :=
  ⟨h.sub.trans k.sub,fun x hx => (k.same x (h.sub hx)).trans (h.same x hx),
    fun y hy => (k.hold y (sub hy)).trans (h.hold y hy)⟩

theorem Stage.unique (st : Stage G Q p) (y : Y) : (p.owners y).card ≤ 1 := by
  apply card_le_one.mpr
  intro x hx x' hx'
  obtain ⟨h,e⟩ := mem_filter.mp hx
  obtain ⟨k,f⟩ := mem_filter.mp hx'
  by_contra ne
  exact disjoint_left.mp (st.legal.apart _ h _ k ne) e f

omit [DecidableEq X] in
theorem Stage.cost (st : Stage G Q p) :
    (p.blocked Q).card ≤ p.active.card * G.D + Q.card := by
  rw [add_comm]
  apply (card_union_le _ _).trans
  apply Nat.add_le_add_left
  apply card_biUnion_le_card_mul
  intro x hx
  rw [st.legal.size x hx]
  have margin := G.margin
  omega

def Stocks.add (p : Stocks X Y) (x : X) (P : Finset Y) : Stocks X Y :=
  ⟨insert x p.active,Function.update p.slots x P⟩

theorem Stage.add (st : Stage G Q p) {x : X} (new : x ∉ p.active)
    {P : Finset Y} (count : P.card = G.d) (good : P ⊆ G.row x \ p.blocked Q)
    (ok : Room G (insert x p.active) (p.blocked Q ∪ P)) :
    Stage G Q (p.add x P) ∧ Keeps Q p (p.add x P) := by
  have free : Disjoint P (p.blocked Q) :=
    disjoint_left.mpr (fun _ h => (mem_sdiff.mp (good h)).2)
  have apart (v) (hv : v ∈ p.active) : Disjoint P (p.slots v) :=
    free.mono_right (fun _ h => mem_union_right _ (mem_biUnion.mpr ⟨v,hv,h⟩))
  have same (v) (hv : v ∈ p.active) : (p.add x P).slots v = p.slots v := by
    exact Function.update_of_ne (show v ≠ x from fun h => new (h ▸ hv)) _ _
  have self : (p.add x P).slots x = P := Function.update_self ..
  have split {v} (h : v ∈ (p.add x P).active) : v = x ∨ v ∈ p.active := mem_insert.mp h
  have inc : p.active ⊆ (p.add x P).active := subset_insert _ _
  constructor
  · constructor
    · constructor
      · intro y hy
        rcases split hy with rfl|h
        · rw [self,count]
        · rw [same _ h,st.legal.size _ h]
      · intro y hy
        rcases split hy with rfl|h
        · rw [self,sdiff_empty]
          exact good.trans sdiff_subset
        · rw [same _ h]
          exact st.legal.good _ h
      · intro v hv w hw ne
        rcases split hv with rfl|h
        · rcases split hw with rfl|k
          · exact (ne rfl).elim
          · rw [self,same _ k]; exact apart _ k
        · rw [same _ h]
          rcases split hw with rfl|k
          · rw [self]; exact (apart _ h).symm
          · rw [same _ k]; exact st.legal.apart _ h _ k ne
    · have eq : (p.add x P).blocked Q = p.blocked Q ∪ P := by
        ext y
        simp only [Stocks.blocked,mem_union,mem_biUnion]
        constructor
        · rintro (q|⟨v,h,e⟩)
          · exact Or.inl (Or.inl q)
          rcases split h with rfl|old
          · exact Or.inr (self ▸ e)
          · exact Or.inl (Or.inr ⟨v,old,same _ old ▸ e⟩)
        · rintro ((q|⟨v,h,e⟩)|inP)
          · exact Or.inl q
          · exact Or.inr ⟨v,inc h,by rwa [same _ h]⟩
          · exact Or.inr ⟨x,mem_insert_self ..,by rwa [self]⟩
      rw [eq]
      exact ok
  · refine ⟨inc,same,?_⟩
    intro y hy
    ext v
    simp only [Stocks.owners,mem_filter]
    constructor
    · rintro ⟨h,e⟩
      rcases split h with rfl|old
      · exact (disjoint_left.mp free (self ▸ e) (mem_union_left _ hy)).elim
      · exact ⟨old,same _ old ▸ e⟩
    · rintro ⟨h,e⟩
      exact ⟨inc h,by rwa [same _ h]⟩

end Knowing.CoreGap
