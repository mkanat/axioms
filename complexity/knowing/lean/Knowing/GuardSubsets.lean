import Knowing.PaidBank

/-! # A threshold clique must use two outsiders and every true guard -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open CliqueBits CircuitBanks
abbrev Position (I : Type) := Bool × I

variable {X T I : Type} {r k h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {N : X → Finset (Position I)} {P : T → Position I → Prop}
    {Y G : Finset (Position I)} {W : Finset X}

def oneSide (G : Finset (Position I)) (b : Bool) := ∀ j ∈ G, j.1 = b

def sideEq (i j : Position I) := i.1 = j.1

def seesGuard (a : Rooms X T) (N : X → Finset (Position I))
    (P : T → Position I → Prop) (x : X) (j : Position I) :=
  if a.role x = some j.1 then P (a.tag x) j else j ∈ N x

def board (a : Rooms X T) (E : X → X → Prop)
    (N : X → Finset (Position I)) (P : T → Position I → Prop) :=
  joined E sideEq (seesGuard a N P)

def passes (a : Rooms X T) (E : X → X → Prop)
    (N : X → Finset (Position I)) (P : T → Position I → Prop) (r k : ℕ) :=
  ∃ S, compatible (board a E N P) S ∧ r+k+2 ≤ S.card

def Triple (a : Rooms X T) (N : X → Finset (Position I)) (k h : ℕ) :=
  ∀ b G, oneSide (I:=I) G b → ∀ A : Finset X, A.card = 3 →
    (∀ x ∈ A, a.role x ≠ some b ∧ G ⊆ N x) → G.card+h < k+2

def reports (a : Rooms X T) (E : X → X → Prop)
    (N : X → Finset (Position I)) (Y : Finset (Position I)) :=
  ∃ b x y, oneSide Y b ∧ x ≠ y ∧ E x y ∧ E y x ∧ a.role x ≠ some b ∧
    a.role y ≠ some b ∧ Y ⊆ N x ∧ Y ⊆ N y

theorem pay_at (law : Local a E U) (budget : Pays U P Y r)
    (cl : compatible E W) {b : Bool} (same : oneSide G b)
    (see : ∀ x ∈ W, ∀ j ∈ G, seesGuard a N P x j) :
    (zone a W (some b)).card + (G \ Y).card ≤ r := by
  obtain ⟨ok,size⟩ := project law cl b
  rw [← size]
  have eq : (fun a b : Position I => Classical.propDecidable (a = b)) =
      (inferInstance : DecidableEq (Position I)) := Subsingleton.elim _ _
  unfold Pays at budget
  rw [eq] at budget
  apply budget _ G ok
  intro t ht j hj
  obtain ⟨x,hx,rfl⟩ := mem_image.mp ht
  obtain ⟨hw,hb⟩ := mem_filter.mp hx
  simpa [seesGuard,hb,same _ hj] using see x hw j hj

theorem outside_sees {b : Bool} (same : oneSide G b)
    (see : ∀ x ∈ W, ∀ j ∈ G, seesGuard a N P x j) :
    ∀ x ∈ outside a W b, a.role x ≠ some b ∧ G ⊆ N x := by
  intro x hx
  obtain ⟨hw,hb⟩ := mem_filter.mp hx
  exact ⟨hb,fun j hj => by simpa [seesGuard,same _ hj,hb] using see x hw j hj⟩

theorem recover_guards (law : Local a E U) (budget : Pays U P Y r)
    (cap : Capped E (r+h)) (small : h < k+2) (few : Triple a N k h)
    (sparse : Y.card ≤ k) (yes : passes a E N P r k) :
    Y.card = k ∧ reports a E N Y := by
  obtain ⟨W,G,cl,gg,see,full⟩ := (parts _).mp yes
  have upper := cap _ cl
  obtain ⟨g,hg⟩ := card_pos.mp (show 0 < G.card by omega)
  let b := g.1
  have same : oneSide G b := fun j hj => by
    rcases eq_or_ne j g with rfl|ne
    · rfl
    exact gg _ hj _ hg ne
  have visible := outside_sees same see
  have limit : (outside a W b).card ≤ 2 := by
    by_contra! bad
    obtain ⟨A,sub,num⟩ := exists_subset_card_eq (show 3 ≤ (outside a W b).card by omega)
    have := few b G same A num (fun _ hx => visible _ (sub hx))
    omega
  have cost := pay_at law budget cl same see
  have := split_at a W b
  have sum : (G \ Y).card + (G ∩ Y).card = G.card := card_sdiff_add_card_inter _ _
  have inc : G ∩ Y ⊆ Y := inter_subset_right
  have := card_le_card inc
  have all : Y ⊆ G := (eq_of_subset_of_card_le inc (by omega)).symm.subset.trans
    inter_subset_left
  have two : (outside a W b).card = 2 := by omega
  obtain ⟨x,y,ne,eq⟩ := card_eq_two.mp two
  have hx : x ∈ outside a W b := by simp [eq]
  have hy : y ∈ outside a W b := by simp [eq]
  have l := (mem_filter.mp hx).1
  have t := (mem_filter.mp hy).1
  exact ⟨by omega,b,x,y,fun _ hj => same _ (all hj),ne,cl _ l _ t ne,cl _ t _ l ne.symm,
    (visible _ hx).1,(visible _ hy).1,all.trans (visible _ hx).2,all.trans (visible _ hy).2⟩


theorem from_report (law : Local a E U) (size : Y.card = k)
    (room : ∀ b x y, a.role x ≠ some b → a.role y ≠ some b → x ≠ y →
      ∃ L, compatible U L ∧ L.card = r ∧ (∀ t ∈ L, ∀ i ∈ Y, P t i) ∧
        ∀ t ∈ L, neighbor a E x y b t)
    (hit : reports a E N Y) : passes a E N P r k := by
  obtain ⟨b,x,y,same,ne,xy,yx,offx,offy,lx,ly⟩ := hit
  obtain ⟨L,cl,full,see,fit⟩ := room _ _ _ offx offy ne
  obtain ⟨V,ok,num,partsV⟩ := lift_pair law ne xy yx offx offy cl full fit
  apply (parts _).mpr
  refine ⟨V,Y,ok,fun _ hi _ hj _ => (same _ hi).trans (same _ hj).symm,?_,by omega⟩
  intro w hw i hi
  rcases partsV _ hw with rfl|rfl|⟨hb,tag⟩
  · simpa [seesGuard,same _ hi,offx] using lx hi
  · simpa [seesGuard,same _ hi,offy] using ly hi
  simpa [seesGuard,same _ hi,hb] using see _ tag i hi

end Knowing.GuardProfile
