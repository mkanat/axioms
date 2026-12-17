import Knowing.SupportMatching

/-! # Finding a small set of requests near the blocked positions -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]

/-- Each request has D positions and needs d of them. The expansion
assumption has additive loss at most e per request, up to size K. -/
structure Board (X Y : Type) [DecidableEq Y] where
  row : X → Finset Y
  D : ℕ
  d : ℕ
  e : ℕ
  K : ℕ
  pos : 0 < e
  margin : d + 3 * e ≤ D
  regular : ∀ x, (row x).card = D
  expand : ∀ A : Finset X, A.card ≤ K →
    D * A.card ≤ (A.biUnion row).card + e * A.card

variable {G : Board X Y} {A T U : Finset X} {F : Finset Y}

/-- A is the active set. F includes all blocked positions and any
extra positions we are considering blocking now. -/
structure Near (G : Board X Y) (A : Finset X) (F : Finset Y) (T : Finset X) : Prop where
  outside : Disjoint T A
  small : T.card < G.K
  budget : G.e * T.card ≤ F.card
  stops : ∀ x, x ∉ A → x ∉ T → (G.row x ∩ (F ∪ T.biUnion G.row)).card < 2 * G.e

def Spent (G : Board X Y) (F : Finset Y) (T : Finset X) :=
  (T.biUnion G.row \ F).card + (2 * G.e) * T.card ≤ G.D * T.card

omit [DecidableEq X] in
theorem Spent.bound (spent : Spent G F T) (size : T.card ≤ G.K) :
    G.e * T.card ≤ F.card := by
  have grow := G.expand T size
  have upper := card_le_card (show T.biUnion G.row ⊆ F ∪ (T.biUnion G.row \ F) by
    intro y hy
    by_cases h : y ∈ F
    · exact mem_union_left _ h
    · exact mem_union_right _ (mem_sdiff.mpr ⟨hy,h⟩))
  have h := upper.trans (card_union_le _ _)
  unfold Spent at spent
  rw [mul_assoc] at spent
  omega

theorem Spent.step {x : X} (spent : Spent G F T) (new : x ∉ T)
    (hits : 2 * G.e ≤ (G.row x ∩ (F ∪ T.biUnion G.row)).card) :
    Spent G F (insert x T) := by
  let B := F ∪ T.biUnion G.row
  have split := card_sdiff_add_card_inter (G.row x) B
  rw [G.regular] at split
  have cost : ((insert x T).biUnion G.row \ F).card ≤
      (T.biUnion G.row \ F).card + (G.row x \ B).card := by
    apply le_trans _ (card_union_le _ _)
    apply card_le_card
    intro y hy
    obtain ⟨hy,free⟩ := mem_sdiff.mp hy
    by_cases hit : y ∈ T.biUnion G.row
    · exact mem_union_left _ (mem_sdiff.mpr ⟨hit,free⟩)
    obtain ⟨z,hz,edge⟩ := mem_biUnion.mp hy
    rcases mem_insert.mp hz with rfl | old
    · exact mem_union_right _ (mem_sdiff.mpr ⟨edge,fun h => (mem_union.mp h).elim free hit⟩)
    · exact (hit (mem_biUnion.mpr ⟨z,old,edge⟩)).elim
  change 2 * G.e ≤ (G.row x ∩ B).card at hits
  unfold Spent at *
  rw [card_insert_of_notMem new,mul_add,mul_one,mul_add,mul_one]
  omega

/-- Greedily add one request with many hits. The budget holds even
on the last iteration, so the process cannot reach size K. -/
theorem close (G : Board X Y) (A : Finset X) (F : Finset Y)
    (room : F.card < G.e * G.K) : ∃ T, Near G A F T := by
  suffices ∀ n, ∀ V : Finset X, G.K ≤ V.card + n → Disjoint V A →
      V.card ≤ G.K → Spent G F V → ∃ W, Near G A F W from
    this G.K ∅ (by simp) (by simp) (by simp) (by simp [Spent])
  intro n
  induction n with
  | zero =>
    intro V few _ size bill
    have h := (bill.bound size).trans_lt room
    exact (h.not_ge (Nat.mul_le_mul_left _ (by omega))).elim
  | succ n ih =>
    intro V few clear size bill
    have upper := bill.bound size
    have short : V.card < G.K := Nat.lt_of_mul_lt_mul_left (upper.trans_lt room)
    by_cases stop : ∀ x, x ∉ A → x ∉ V →
        (G.row x ∩ (F ∪ V.biUnion G.row)).card < 2 * G.e
    · exact ⟨V,clear,short,upper,stop⟩
    push Not at stop
    obtain ⟨x,notA,new,hit⟩ := stop
    refine ih (insert x V) ?_ ?_ ?_ (bill.step new hit)
    · rw [card_insert_of_notMem new]; omega
    · rw [disjoint_insert_left]
      exact ⟨notA,clear⟩
    · rwa [card_insert_of_notMem new]

omit [DecidableEq X] in
/-- Every small set of requests outside the closure retains all the
capacity it needs even after discarding the entire closure neighborhood. -/
theorem Near.fresh (near : Near G A F T) (left : Disjoint U A) (out : Disjoint U T)
    (size : U.card ≤ G.K) :
    G.d * U.card ≤ (U.biUnion G.row \ (F ∪ T.biUnion G.row)).card := by
  let B := F ∪ T.biUnion G.row
  have few : (U.biUnion G.row ∩ B).card ≤ U.card * (2 * G.e) := by
    apply le_trans _ (card_biUnion_le_card_mul U (fun x => G.row x ∩ B) (2*G.e)
      (fun x hx => (near.stops x (disjoint_left.mp left hx) (disjoint_left.mp out hx)).le))
    apply card_le_card
    intro y hy
    obtain ⟨hy,hB⟩ := mem_inter.mp hy
    obtain ⟨x,hx,e⟩ := mem_biUnion.mp hy
    exact mem_biUnion.mpr ⟨x,hx,mem_inter.mpr ⟨e,hB⟩⟩
  have split := card_sdiff_add_card_inter (U.biUnion G.row) B
  have margin := Nat.mul_le_mul_right U.card G.margin
  have grow := G.expand U size
  change G.d * U.card ≤ (U.biUnion G.row \ B).card
  rw [mul_comm, mul_assoc] at few
  rw [add_mul,mul_assoc] at margin
  omega

end Knowing.CoreGap
