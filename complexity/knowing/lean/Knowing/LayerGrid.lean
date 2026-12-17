import Knowing.ThickGrid
import Knowing.LocalInference
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! # Expansion between consecutive prefix layers -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X : Type} [DecidableEq X]

theorem assemble {g : X → Finset X} {rank : X → ℕ} {S : Finset X} {k : ℕ}
    (next : ∀ x ∈ S, ∀ y ∈ g x, rank y = rank x + 1)
    (one : ∀ i, k * (S.filter (fun x => rank x = i)).card ≤
      ((S.filter (fun x => rank x = i)).biUnion g).card) :
    k * S.card ≤ (S.biUnion g).card := by
  let I := S.image rank
  let B (i) := S.filter (fun x => rank x = i)
  let N (i) := (B i).biUnion g
  have level {i} {y} (h : y ∈ N i) : rank y = i+1 := by
    obtain ⟨x,hx,hit⟩ := mem_biUnion.mp h
    obtain ⟨mem,r⟩ := mem_filter.mp hx
    exact (next x mem y hit).trans (by rw [r])
  have dis : (I : Set ℕ).PairwiseDisjoint N := by
    intro i _ j _ ne
    exact disjoint_left.mpr (fun _ a b => ne (Nat.succ.inj ((level a).symm.trans (level b))))
  have sub : I.biUnion N ⊆ S.biUnion g := by
    intro y hy
    obtain ⟨i,_,mem⟩ := mem_biUnion.mp hy
    obtain ⟨x,hx,e⟩ := mem_biUnion.mp mem
    exact mem_biUnion.mpr ⟨x,(mem_filter.mp hx).1,e⟩
  apply le_trans _ (card_le_card sub)
  rw [card_biUnion dis,card_eq_sum_card_fiberwise (s:=S) (t:=I) (f:=rank)
     (fun _ h => mem_image_of_mem _ h),mul_sum]
  exact sum_le_sum (fun i _ => one i)

abbrev Cell (p r q : ℕ) := Fin (p+2) × Grid r q
abbrev Bits := ℕ → Bool

variable {p r q : ℕ}

def layer (x : Cell p r q) : ℕ := x.1.val
def advance (i : Fin (p+2)) : Fin (p+2) :=
  if h : i.val < p+1 then ⟨i.val+1,by omega⟩ else i

def children (x : Cell p r q) :=
  (moves x.2).image (Prod.mk (advance x.1))

def branch (x : Cell p r q) (b : Bool) (v : Bits) : Bits :=
  Function.update v (layer x) b

theorem child_next {x y : Cell p r q} (within : layer x ≤ p) (hit : y ∈ children x) :
    layer y = layer x + 1 := by
  obtain ⟨v,_,rfl⟩ := mem_image.mp hit
  have e : x.1.val < p+1 := Nat.lt_succ_of_le within
  simp [layer,advance,e]

theorem layer_expansion {t k : ℕ} {S : Finset (Cell p r q)} (pos : 0 < q)
    (room : t*r*k ≤ q) (small : S.card < t^r)
    (real : ∀ x ∈ S, layer x ≤ p) : k*S.card ≤ (S.biUnion children).card := by
  apply assemble (rank:=layer) (fun x hx _ h => child_next (real x hx) h)
  intro i
  let B := S.filter (fun x => layer x = i)
  let P := B.image Prod.snd
  have size : P.card = B.card := by
    apply card_image_of_injOn
    intro x hx y hy e
    exact Prod.ext (Fin.ext (((mem_filter.mp hx).2).trans (mem_filter.mp hy).2.symm)) e
  have bound : P.card < t^r := size.trans_lt
    ((card_le_card (filter_subset _ _)).trans_lt small)
  have sub : P.biUnion moves ⊆ (B.biUnion children).image Prod.snd := by
    intro z hz
    obtain ⟨v,hv,hit⟩ := mem_biUnion.mp hz
    obtain ⟨x,hx,rfl⟩ := mem_image.mp hv
    exact mem_image.mpr ⟨(advance x.1,z),mem_biUnion.mpr
      ⟨x,hx,mem_image.mpr ⟨z,hit,rfl⟩⟩,rfl⟩
  have h := (grid_expansion pos room bound).trans ((card_le_card sub).trans card_image_le)
  rwa [size] at h

/-- Layer p+1 is reserved for the unobserved destinations of leaf rows. -/
def gridLayout (p r q t w : ℕ) (degree : 1 ≤ r*q) (positive : 0 < q)
    (room : t*r*4 ≤ q) (budget : 2*(r*q*w)+w < t^r) : Layout (Cell p r q) Bits where
  rows := univ.filter (fun x => layer x ≤ p)
  g := children
  go := branch
  rank := layer
  D := r*q
  w := w
  pos := degree
  degree x _ := card_image_le.trans (moves_size x.2)
  extend sub before fresh := before.extend fresh layer (fun _ h _ hit =>
    Nat.lt_of_lt_of_eq (Nat.lt_succ_self _) (child_next (mem_filter.mp (sub h)).2 hit).symm)
  expand _ sub small := layer_expansion positive room (small.trans_lt budget)
    (fun _ hx => (mem_filter.mp (sub hx)).2)

end Knowing.PrefixProof
