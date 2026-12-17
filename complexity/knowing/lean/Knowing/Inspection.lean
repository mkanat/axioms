import Knowing.ReservationMoves

/-! # Remembering an owner and at most two neighboring requests per inspected position -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y] {G : Board X Y} {w : ℕ}
    {p t : Stocks X Y} {Q U : Finset Y}

/-- Each inspected location may require the bundles of its owner and
up to two others. This covers both a tree vertex and a route between
adjacent tree vertices. The root bundle is always present. -/
structure Desk (G : Board X Y) (w : ℕ) where
  root : X
  need : Y → Finset X → Finset X
  remembers : ∀ y C, C.card ≤ 1 → C ⊆ need y C
  limit : ∀ y C, C.card ≤ 1 → (need y C).card ≤ 3
  space : (1+3*(3*w))*G.D + 3*w + G.D < G.e*G.K

structure Ready (desk : Desk G w) (Q : Finset Y) (p : Stocks X Y) : Prop where
  stage : Stage G Q p
  root : desk.root ∈ p.active
  seen : ∀ y ∈ Q, desk.need y (p.owners y) ⊆ p.active
  small : p.active.card ≤ 1+3*Q.card

variable {desk : Desk G w}

omit [DecidableEq X] in
theorem Desk.capacity (desk : Desk G w) {n k : ℕ} (size : n ≤ 1+3*k) (limit : k ≤ 3*w) :
    n*G.D + k + G.D < G.e*G.K := by
  have bound : n ≤ 1+3*(3*w) := by omega
  exact lt_of_le_of_lt (by gcongr) desk.space

theorem Desk.opening (desk : Desk G w) : ∃ p, Ready desk ∅ p := by
  let p : Stocks X Y := ⟨∅,fun _ => ∅⟩
  have st : Stage G ∅ p := by
    constructor
    · constructor <;> simp [p]
    · simpa [p,Stocks.blocked] using start G
  obtain ⟨t,stage,_,size⟩ := st.grow {desk.root}
    (desk.capacity (by simp [p]) (by simp))
  exact ⟨t,stage,by simp [size],by simp,by simp [size,p]⟩

/-- Restrict the set of remembered positions, keeping just its root,
owners and direct dependencies. -/
theorem Ready.trim (h : Ready desk Q p) (sub : U ⊆ Q) :
    ∃ z, Ready desk U z ∧ Keeps U z p := by
  let needs y := desk.need y (p.owners y)
  let A := insert desk.root (U.biUnion needs)
  have inc (y) (hy : y ∈ U) : needs y ⊆ A :=
    fun _ e => mem_insert_of_mem (mem_biUnion.mpr ⟨y,hy,e⟩)
  have part : A ⊆ p.active := by
    apply insert_subset h.root
    intro x hx
    obtain ⟨y,hy,e⟩ := mem_biUnion.mp hx
    exact h.seen _ (sub hy) e
  have hold (y) (hy : y ∈ U) : p.owners y ⊆ A :=
    (desk.remembers _ _ (h.stage.unique y)).trans (inc _ hy)
  obtain ⟨s,k⟩ := h.stage.drop sub part hold
  refine ⟨⟨A,p.slots⟩,⟨s,mem_insert_self ..,?_,?_⟩,k⟩
  · intro y hy
    rw [← k.hold y hy]
    exact inc _ hy
  · have room := card_biUnion_le_card_mul U needs 3 (fun y _ => desk.limit _ _ (h.stage.unique y))
    exact (card_insert_le ..).trans (by omega)

theorem Ready.one (h : Ready desk Q p) {y : Y} (new : y ∉ Q)
    (space : (insert y Q).card ≤ 3*w) :
    ∃ z, Ready desk (insert y Q) z ∧ Keeps Q p z := by
  have larger := card_insert_of_notMem new
  have bound := desk.capacity h.small (show Q.card ≤ 3*w by omega)
  have pos : 0 < G.D := by have := G.margin; have := G.pos; omega
  have cost := h.stage.cost
  obtain ⟨t,s,k,extra⟩ := h.stage.look y (by omega)
  let B := desk.need y (t.owners y)
  have stub : t.active ∪ B ⊆ p.active ∪ B :=
    union_subset (extra.trans (union_subset_union_right (desk.remembers _ _ (s.unique y))))
      subset_union_right
  have small : (t.active ∪ B).card ≤ 1+3*(insert y Q).card := by
    have count := (card_le_card stub).trans (card_union_le _ _)
    have old := h.small
    have fresh : B.card ≤ 3 := desk.limit _ _ (s.unique y)
    omega
  obtain ⟨z,zs,extend,eq⟩ := s.grow B (desk.capacity small space)
  have same := k.trans extend (subset_insert _ _)
  refine ⟨z,⟨zs,same.sub h.root,?_,by rwa [eq]⟩,same⟩
  intro v hv
  rcases mem_insert.mp hv with rfl|old
  · rw [extend.hold _ (mem_insert_self ..),eq]
    exact subset_union_right
  · rw [same.hold v old]
    exact (h.seen _ old).trans same.sub

theorem Ready.extend (h : Ready desk Q p) (sub : Q ⊆ U) (space : U.card ≤ 3*w) :
    ∃ z, Ready desk U z ∧ Keeps Q p z := by
  suffices ∀ B : Finset Y, (B ∪ Q).card ≤ 3*w →
      ∃ z, Ready desk (B ∪ Q) z ∧ Keeps Q p z by
    simpa only [union_eq_left.mpr sub] using this U (by rwa [union_eq_left.mpr sub])
  intro B
  induction B using Finset.induction_on with
  | empty =>
    rw [empty_union]
    exact fun _ => ⟨p,h,Keeps.self ..⟩
  | @insert y B _ ih =>
    rw [insert_union]
    intro room
    obtain ⟨t,r,k⟩ := ih ((card_le_card (subset_insert _ _)).trans room)
    by_cases old : y ∈ B ∪ Q
    · rw [insert_eq_of_mem old]
      exact ⟨t,r,k⟩
    obtain ⟨z,done,more⟩ := r.one old room
    exact ⟨z,done,k.trans more subset_union_right⟩

end Knowing.CoreGap
