import Knowing.SupportMatching

/-! # Extend consistent prefix choices while keeping every old row fixed -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X L I : Type}

/-- Read a label from the unique incoming edge, defaulting to the old label
at any vertex with no such edge. -/
private def fill (src dst : I → X) (op : I → L → L) (old : X → L)
    (rank : X → ℕ) (later : ∀ i, rank (src i) < rank (dst i)) (x : X) : L :=
  if h : ∃ i, dst i = x then
    op h.choose (fill src dst op old rank later (src h.choose))
  else old x
termination_by rank x
decreasing_by
  exact (later h.choose).trans_eq (congrArg rank h.choose_spec)

theorem extend_labels (src dst : I → X) (op : I → L → L) (old : X → L)
    (rank : X → ℕ) (later : ∀ i, rank (src i) < rank (dst i))
    (inj : Function.Injective dst) :
    ∃ a : X → L, (∀ x, (∀ i, dst i ≠ x) → a x = old x) ∧
      ∀ i, a (dst i) = op i (a (src i)) := by
  refine ⟨fill src dst op old rank later,?_,?_⟩
  · intro x miss
    rw [fill,dite_eq_right (not_exists.mpr miss)]
  · intro i
    have h : ∃ j, dst j = dst i := ⟨i,rfl⟩
    rw [fill,dite_eq_left h,inj h.choose_spec]

structure Row (X L : Type) where
  label : L
  next : Bool → X

def Legal (g : X → Finset X) (go : X → Bool → L → L)
    (C : Finset X) (s : X → Row X L) : Prop :=
  ∀ x ∈ C, ∀ b, (s x).next b ∈ g x ∧
    (s ((s x).next b)).label = go x b (s x).label

variable [DecidableEq X] {g : X → Finset X} {go : X → Bool → L → L}
    {C U : Finset X} {s : X → Row X L}

omit [DecidableEq X] in
theorem Legal.shrink (h : Legal g go U s) (sub : C ⊆ U) :
    Legal g go C s := fun x hx => h x (sub hx)

/-- Matched destinations are all outside the old one-step neighborhood.
Label them from the incoming edges, keeping all unmatched labels fixed. -/
theorem Legal.extend_with (h : Legal g go C s) (fresh : Fresh g C U)
    (fillAll : ∀ f : (↥(U \ C) × Bool) → X, Function.Injective f →
      (∀ i, f i ∈ g i.1.val) → ∃ a : X → L,
        (∀ x, (∀ i, f i ≠ x) → a x = (s x).label) ∧
        ∀ i, a (f i) = go i.1.val i.2 (a i.1.val)) :
    ∃ t, Legal g go U t ∧ ∀ x ∈ C, t x = s x := by
  obtain ⟨f,inj,ok⟩ := fresh
  obtain ⟨a,keep,edges⟩ := fillAll f inj (fun i => (ok i).1)
  have same (x) (hx : x ∈ neighborhood g C) : a x = (s x).label := by
    exact keep x (fun i e => (ok i).2 (e.symm ▸ hx))
  let pick (x : X) (b : Bool) :=
    if k : x ∈ U \ C then f (⟨x,k⟩,b) else (s x).next b
  let t (x : X) : Row X L := ⟨a x,pick x⟩
  have old (x) (hx : x ∈ C) : t x = s x := by
    have miss : x ∉ U \ C := fun e => (mem_sdiff.mp e).2 hx
    have p : pick x = (s x).next := by funext b; exact dite_eq_right miss
    exact congrArg₂ Row.mk (same x (mem_union_left _ hx)) p
  refine ⟨t,?_,old⟩
  intro x hx b
  by_cases before : x ∈ C
  · rw [old x before]
    obtain ⟨hit,eq⟩ := h x before b
    have inside : (s x).next b ∈ neighborhood g C :=
      mem_union_right _ (mem_biUnion.mpr ⟨x,before,hit⟩)
    exact ⟨hit,(same _ inside).trans eq⟩
  · have k := mem_sdiff.mpr (show x ∈ U ∧ x ∉ C from ⟨hx,before⟩)
    let i : ↥(U \ C) × Bool := (⟨x,k⟩,b)
    have val : (t x).next b = f i := dite_eq_left k
    rw [val]
    exact ⟨(ok i).1,edges i⟩

/-- In layered graphs every new target has strictly larger rank. -/
theorem Legal.extend (h : Legal g go C s) (fresh : Fresh g C U)
    (rank : X → ℕ) (later : ∀ x ∈ U, ∀ y ∈ g x, rank x < rank y) :
    ∃ t, Legal g go U t ∧ ∀ x ∈ C, t x = s x := by
  apply h.extend_with fresh
  intro f inj ok
  exact extend_labels (fun i : ↥(U \ C) × Bool => i.1.val) f
    (fun i => go i.1.val i.2) (fun x => (s x).label) rank
    (fun i => later _ (mem_sdiff.mp i.1.property).1 _ (ok i)) inj

end Knowing.PrefixProof
