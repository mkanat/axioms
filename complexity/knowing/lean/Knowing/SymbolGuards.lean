import Knowing.CircuitBanks

/-! # Why three outside vertices exclude too many guard groups -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}
abbrev Key (I S : Type) := Bool × I × S × S

def allowed (s : S) (p : S × S) := s = p.1 ∨ s = p.2

def together (g t : Key I S) := g.1 = t.1 ∧ g.2.1 ≠ t.2.1

def sees (a : Rooms X T) (c : X → I → S) (P : T → I → S × S → Prop)
    (x : X) (g : Key I S) :=
  if a.role x = some g.1 then P (a.tag x) g.2.1 g.2.2 else allowed (c x g.2.1) g.2.2

def panel (a : Rooms X T) (E : X → X → Prop) (c : X → I → S)
    (P : T → I → S × S → Prop) : X ⊕ Key I S → X ⊕ Key I S → Prop :=
  joined E together (sees a c P)

def positions (G : Finset (Key I S)) := G.image (fun g => g.2.1)

variable {G : Finset (Key I S)} {W : Finset X}

theorem common (ok : compatible together G) (ne : G.Nonempty) :
    ∃ b, ∀ g ∈ G, g.1 = b := by
  obtain ⟨g,hg⟩ := ne
  exact ⟨g.1,fun t ht => by
    by_cases e : t = g
    · exact congrArg Prod.fst e
    exact (ok _ ht _ hg e).1⟩

theorem positions_card (ok : compatible together G) : (positions G).card = G.card :=
  card_image_of_injOn fun _ hg _ ht e => by_contra fun ne => (ok _ hg _ ht ne).2 e

variable [Fintype I]

def distinct (a b d : S) := a ≠ b ∧ a ≠ d ∧ b ≠ d

def separating (c : X → I → S) (h : ℕ) :=
  ∀ x y z, x ≠ y → x ≠ z → y ≠ z →
    2*h < #(univ.filter fun i => distinct (c x i) (c y i) (c z i))

theorem two_symbols {a b d : S} {p : S × S}
    (x : allowed a p) (y : allowed b p) (z : allowed d p) : ¬distinct a b d := by
  unfold allowed at x y z
  unfold distinct
  grind

theorem no_other (sep : separating c h) {x y z : X} (ne : x ≠ y)
    (ok : ∀ i, allowed (c z i) (c x i,c y i)) : z=x ∨ z=y := by
  by_contra! bad
  have pos := sep x y z ne bad.1.symm bad.2.symm
  obtain ⟨i,hi⟩ := card_pos.mp (Nat.lt_of_le_of_lt (Nat.zero_le _) pos)
  exact two_symbols (p:=(c x i,c y i)) (Or.inl rfl) (Or.inr rfl) (ok i) (mem_filter.mp hi).2

theorem missed (sep : separating c h) (ok : compatible together G) {b : Bool}
    (role : ∀ g ∈ G, g.1 = b)
    (see : ∀ x ∈ W, ∀ g ∈ G, sees a c P x g)
    (three : 3 ≤ (outside a W b).card) :
    G.card + 2*h < Fintype.card I := by
  obtain ⟨s,sub,sz⟩ := exists_subset_card_eq three
  obtain ⟨x,y,z,xy,xz,yz,rfl⟩ := card_eq_three.mp sz
  let J := univ.filter (fun i => distinct (c x i) (c y i) (c z i))
  have dis : Disjoint (positions G) J := by
    refine disjoint_left.mpr ?_
    intro i hi hj
    obtain ⟨g,hg,rfl⟩ := mem_image.mp hi
    have all (v) (hv : v ∈ ({x,y,z} : Finset X)) : allowed (c v g.2.1) g.2.2 := by
      obtain ⟨hw,off⟩ := mem_filter.mp (sub hv)
      simpa [sees,role g hg,off] using see v hw g hg
    exact two_symbols (all x (by simp)) (all y (by simp)) (all z (by simp)) (mem_filter.mp hj).2
  have cap := card_le_univ (positions G ∪ J)
  rw [card_union_of_disjoint dis,positions_card ok] at cap
  exact lt_of_lt_of_le (Nat.add_lt_add_left (sep x y z xy xz yz) _) cap

end Knowing.CircuitBanks
