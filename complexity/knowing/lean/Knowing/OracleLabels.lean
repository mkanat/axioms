import Knowing.FiniteOracleCuts

/-! # Reachability and almost inclusion of the emitted labels -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Cuts

/-- The stamp of a triple with a first miss includes the time to compute
that event. Values on triples that never emit are arbitrary and unused. -/
structure Stamp where
  slot : ℕ × ℕ × ℕ → ℕ
  unique : Function.Injective slot
  late : ∀ z, z.1 ≤ slot z

def first (P : Test) (r a b s : ℕ) :=
  ¬At P r s a b ∧ ∀ t < s, At P r t a b

def label (P : Test) (c : Stamp) (i n : ℕ) : Prop :=
  ∃ r a b s, a ≤ r ∧ b ≤ r ∧ first P r a b s ∧
    c.slot (r,a,b) = n ∧ At P r s a i

def Almost (H J : ℕ → Prop) := ∃ k, ∀ n ≥ k, H n → J n

variable {P : Test} {i j r a b s t : ℕ} {c : Stamp}

theorem first_unique (h : first P r a b s) (k : first P r a b t) : s = t := by
  rcases lt_trichotomy s t with lt | eq | gt
  · exact (h.1 (k.2 s lt)).elim
  · exact eq
  · exact (k.1 (h.2 t gt)).elim

theorem no_zero (P : Test) (c : Stamp) (n : ℕ) : ¬label P c 0 n := by
  rintro ⟨r,a,b,s,_,hb,f,_,path⟩
  exact f.1 (path.tail ⟨Nat.zero_le _,hb,Or.inl rfl⟩)

theorem split (h : first P r a b s) (ha : a ≤ r) (hb : b ≤ r) (c : Stamp) :
    label P c a (c.slot (r,a,b)) ∧ ¬label P c b (c.slot (r,a,b)) := by
  refine ⟨⟨r,a,b,s,ha,hb,h,rfl,.refl⟩,?_⟩
  rintro ⟨r',a',b',t,_,_,k,eq,path⟩
  obtain ⟨rfl,rfl,rfl⟩ := Prod.mk.inj (c.unique eq) |>.imp_right Prod.mk.inj
  cases first_unique h k
  exact h.1 path

theorem large_split (no : ¬Reach P i j) (c : Stamp) (k : ℕ) :
    ∃ n ≥ k, label P c i n ∧ ¬label P c j n := by
  let r := k+i+j
  have ex := eventually_missed P r no
  have f : first P r i j (Nat.find ex) := by
    refine ⟨Nat.find_spec ex,fun t ht => ?_⟩
    by_contra bad
    exact (Nat.find_min ex ht) bad
  exact ⟨c.slot (r,i,j),le_trans (show k ≤ r by unfold r; omega) (c.late (r,i,j)),
    split f (by unfold r; omega) (by unfold r; omega) c⟩

theorem reach_iff_almost (P : Test) (c : Stamp) (i j : ℕ) :
    Reach P i j ↔ Almost (label P c i) (label P c j) := by
  constructor
  · intro path
    obtain ⟨k,hk⟩ := persists path
    let F := Fin (k+1)
    let d : F × F × F → ℕ := fun z => c.slot (z.1,z.2.1,z.2.2)
    refine ⟨univ.sup d + 1,?_⟩
    rintro _ hn ⟨r,a,b,s,ha,hb,f,rfl,h⟩
    have kr : k ≤ r := by
      by_contra! lt
      let z : F × F × F := (⟨r,by omega⟩,⟨a,by omega⟩,⟨b,by omega⟩)
      have le : c.slot (r,a,b) ≤ univ.sup d := le_sup (f:=d) (mem_univ z)
      omega
    exact ⟨r,a,b,s,ha,hb,f,rfl,h.trans (hk r kr s)⟩
  rintro ⟨k,hk⟩
  by_contra no
  obtain ⟨n,hn,hi,hj⟩ := large_split no c k
  exact hj (hk n hn hi)

theorem reaches_zero (P : Test) (c : Stamp) (i : ℕ) :
    Reach P i 0 ↔ ∃ k, ∀ n ≥ k, ¬label P c i n := by
  rw [reach_iff_almost P c,Almost]
  simp [no_zero]

end Cuts

end Knowing.MarkedOracle
