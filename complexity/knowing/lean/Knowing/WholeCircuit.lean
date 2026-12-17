import Knowing.SymbolGuards

/-! # Extracting one full circuit and one edge from every large clique -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}
variable [Fintype I]

def reaches (a : Rooms X T) (E : X → X → Prop) (c : X → I → S)
    (P : T → I → S × S → Prop) (r : ℕ) :=
  ∃ M, compatible (panel a E c P) M ∧ r+Fintype.card I+2 ≤ M.card

def verifies (U : T → T → Prop) (P : T → I → S × S → Prop)
    (r : ℕ) (p : I → S × S) :=
  ∃ W, compatible U W ∧ W.card = r ∧ ∀ t ∈ W, ∀ i, P t i (p i)

theorem fill_of_cap {W : Finset X} {G : Finset (Key I S)}
    (law : Local a E U) (cap : Capped U r) (budget : Capped E (r+2*h))
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (full : r+Fintype.card I+2 ≤ W.card+G.card)
    (cl : compatible E W) (ok : compatible together G)
    (see : ∀ x ∈ W, ∀ g ∈ G, sees a c P x g) :
    ∃ b, (∀ g ∈ G, g.1 = b) ∧ (outside a W b).card = 2 ∧
      (zone a W (some b)).card = r ∧ G.card = Fintype.card I := by
  have upper := budget W cl
  have guard := card_le_univ (positions G)
  rw [positions_card ok] at guard
  obtain ⟨b,mode⟩ := common ok (card_pos.mp (by omega))
  have few : (outside a W b).card ≤ 2 := by
    by_contra! bad
    have := missed sep ok mode see bad
    omega
  have := bank_cap law cap cl b
  have := split_at a W b
  exact ⟨b,mode,by omega,by omega,by omega⟩

theorem extract_of_cap (law : Local a E U) (cap : Capped U r) (budget : Capped E (r+2*h))
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (yes : reaches a E c P r) :
    ∃ x y, x ≠ y ∧ E x y ∧ E y x ∧ ∃ p, verifies U P r p ∧
      ∀ i, allowed (c x i) (p i) ∧ allowed (c y i) (p i) := by
  obtain ⟨W,G,cl,ok,see,full⟩ := parts _ |>.mp yes
  obtain ⟨b,mode,two,high,all⟩ := fill_of_cap law cap budget sep many full cl ok see
  obtain ⟨x,y,ne,e⟩ := card_eq_two.mp two
  have hx : x ∈ outside a W b := by simp [e]
  have hy : y ∈ outside a W b := by simp [e]
  have u := (mem_filter.mp hx).1
  have v := (mem_filter.mp hy).1
  have occurs (i : I) : ∃ d, (b,i,d) ∈ G := by
    have whole : positions G = univ := eq_univ_of_card _ ((positions_card ok).trans all)
    obtain ⟨⟨b',i',d⟩,hg,rfl⟩ :=
      mem_image.mp (show i ∈ positions G by rw [whole]; simp)
    have hh : b' = b := mode _ hg
    exact ⟨d,hh ▸ hg⟩
  choose p hp using occurs
  obtain ⟨pair,num⟩ := project law cl b
  refine ⟨x,y,ne,cl x u y v ne,cl y v x u ne.symm,p,⟨_,pair,num.trans high,?_⟩,?_⟩
  · intro t ht i
    obtain ⟨z,hz,rfl⟩ := mem_image.mp ht
    obtain ⟨zw,zb⟩ := mem_filter.mp hz
    simpa [sees,zb] using see _ zw _ (hp i)
  intro i
  constructor
  · simpa [sees,(mem_filter.mp hx).2] using see x u _ (hp i)
  simpa [sees,(mem_filter.mp hy).2] using see y v _ (hp i)

theorem fill {W : Finset X} {G : Finset (Key I S)}
    (law : Local a E U) (cap : Capped U r) (small : Small a E h)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (full : r+Fintype.card I+2 ≤ W.card+G.card)
    (cl : compatible E W) (ok : compatible together G)
    (see : ∀ x ∈ W, ∀ g ∈ G, sees a c P x g) :
    ∃ b, (∀ g ∈ G, g.1 = b) ∧ (outside a W b).card = 2 ∧
      (zone a W (some b)).card = r ∧ G.card = Fintype.card I :=
  fill_of_cap law cap (fun _ cl => total_cap law cap small cl) sep many full cl ok see

theorem extract (law : Local a E U) (cap : Capped U r) (small : Small a E h)
    (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (yes : reaches a E c P r) :
    ∃ x y, x ≠ y ∧ E x y ∧ E y x ∧ ∃ p, verifies U P r p ∧
      ∀ i, allowed (c x i) (p i) ∧ allowed (c y i) (p i) :=
  extract_of_cap law cap (fun _ cl => total_cap law cap small cl) sep many yes

end Knowing.CircuitBanks
