import Knowing.SupportMatching
import Mathlib.Data.Fintype.Pi
import Mathlib.Tactic.Ring

/-! # A thick subset of a grid contains many points -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

abbrev Grid (r q : ℕ) := Fin r → Fin q

variable {r q : ℕ} {x y z : Grid r q} {i : Fin r}

def line (i : Fin r) (x : Grid r q) : Finset (Grid r q) :=
  univ.image (fun a => Function.update x i a)

theorem on_line : y ∈ line i x ↔ ∀ j, j ≠ i → y j = x j := by
  constructor
  · intro h
    obtain ⟨a,_,rfl⟩ := mem_image.mp h
    exact fun _ h => Function.update_of_ne h _ _
  · intro same
    refine mem_image.mpr ⟨y i,mem_univ _,?_⟩
    funext j
    by_cases e : j = i
    · rw [e,Function.update_self]
    · exact (Function.update_of_ne e _ _).trans (same j e).symm

theorem line_size (i : Fin r) (x : Grid r q) : (line i x).card = q := by
  have inj : Function.Injective (fun a => Function.update x i a) := by
    intro a b e
    simpa using congrFun e i
  rw [line,card_image_of_injective _ inj,card_univ,Fintype.card_fin]

theorem intersecting (a : z ∈ line i x) (b : z ∈ line i y) : y ∈ line i x :=
  on_line.mpr fun j e => (on_line.mp b j e).symm.trans (on_line.mp a j e)

def slice (P : Finset (Grid r q)) (x : Grid r q) (T : Finset (Fin r)) :=
  P.filter (fun y => ∀ j, j ∉ T → y j = x j)

/-- Change the coordinates in T in any fixed order. At each step the
available lines are disjoint since their old i-th coordinates agreed. -/
theorem slice_size {t : ℕ} {P : Finset (Grid r q)} (start : x ∈ P)
    (thick : ∀ i, ∀ y ∈ P, t ≤ (P ∩ line i y).card)
    (T : Finset (Fin r)) : t ^ T.card ≤ (slice P x T).card := by
  induction T using Finset.induction_on with
  | empty =>
    rw [card_empty,pow_zero]
    exact card_pos.mpr ⟨x,mem_filter.mpr ⟨start,fun _ _ => rfl⟩⟩
  | @insert i T fresh ih =>
    let A := slice P x T
    let F (y : Grid r q) := P ∩ line i y
    have dis : (A : Set (Grid r q)).PairwiseDisjoint F := by
      intro y hy z hz ne
      refine disjoint_left.mpr fun u a b => ne ?_
      have same := on_line.mp (intersecting (mem_inter.mp b).2 (mem_inter.mp a).2)
      funext j
      by_cases e : j = i
      · rw [e,(mem_filter.mp hy).2 i fresh,(mem_filter.mp hz).2 i fresh]
      exact same j e
    have sub : A.biUnion F ⊆ slice P x (insert i T) := by
      intro u hu
      obtain ⟨y,hy,hu⟩ := mem_biUnion.mp hu
      obtain ⟨mem,step⟩ := mem_inter.mp hu
      refine mem_filter.mpr ⟨mem,fun j hj => ?_⟩
      exact (on_line.mp step j (fun e => hj (mem_insert.mpr (.inl e)))).trans
        ((mem_filter.mp hy).2 _ (fun e => hj (mem_insert.mpr (.inr e))))
    rw [card_insert_of_notMem fresh,pow_succ]
    apply (Nat.mul_le_mul_right t ih).trans
    apply le_trans _ (card_le_card sub)
    rw [card_biUnion dis]
    have cost (y) (hy : y ∈ A) : t ≤ (F y).card := thick i y (mem_filter.mp hy).1
    simpa using sum_le_sum cost

def swept (P : Finset (Grid r q)) (i : Fin r) := P.biUnion (line i)

def weight (P : Finset (Grid r q)) := ∑ i, (swept P i).card

theorem swept_mono {P S : Finset (Grid r q)} (h : P ⊆ S) (i : Fin r) :
    swept P i ⊆ swept S i := by
  intro u hu
  obtain ⟨y,hy,hit⟩ := mem_biUnion.mp hu
  exact mem_biUnion.mpr ⟨y,h hy,hit⟩

/-- Deleting one fiber loses a full line in its own direction. -/
theorem erase_line {P : Finset (Grid r q)} (hx : x ∈ P) (i : Fin r) :
    weight (P \ line i x) + q ≤ weight P := by
  let Q := P \ line i x
  have le (j) : (swept Q j).card ≤ (swept P j).card :=
    card_le_card (swept_mono sdiff_subset _)
  have dis : Disjoint (swept Q i) (line i x) := by
    refine disjoint_left.mpr fun u a b => ?_
    obtain ⟨y,hy,hit⟩ := mem_biUnion.mp a
    exact (mem_sdiff.mp hy).2 (intersecting b hit)
  have sub : swept Q i ∪ line i x ⊆ swept P i :=
    union_subset (swept_mono sdiff_subset _) (fun _ m => mem_biUnion.mpr ⟨x,hx,m⟩)
  have loss := card_le_card sub
  rw [card_union_of_disjoint dis,line_size] at loss
  have rest : ∑ j ∈ univ.erase i, (swept Q j).card ≤
      ∑ j ∈ univ.erase i, (swept P j).card := sum_le_sum fun j _ => le j
  change weight Q + q ≤ weight P
  unfold weight
  rw [← sum_erase_add _ _ (mem_univ i),← sum_erase_add univ (fun j => (swept P j).card)
      (mem_univ i),add_assoc]
  exact Nat.add_le_add rest loss

def moves (x : Grid r q) := univ.biUnion (fun i => line i x)

/-- A side of length q permits at most r q children per row. -/
theorem moves_size (x : Grid r q) : (moves x).card ≤ r * q := by
  simpa [moves] using card_biUnion_le_card_mul univ (fun i => line i x) q
    (fun i _ => (line_size i x).le)

theorem swept_bound (P : Finset (Grid r q)) :
    weight P ≤ r * (P.biUnion moves).card := by
  have bound (i : Fin r) : (swept P i).card ≤ (P.biUnion moves).card := by
    apply card_le_card
    intro y hy
    obtain ⟨x,hx,hit⟩ := mem_biUnion.mp hy
    exact mem_biUnion.mpr ⟨x,hx,mem_biUnion.mpr ⟨i,mem_univ _,hit⟩⟩
  simpa [weight] using sum_le_sum (s:=univ) (fun i _ => bound i)

/-- A set expanding by less than k contains a nonempty thick subset.
Minimize the difference between the line cost and the number of points. -/
theorem grid_expansion {t k : ℕ} {S : Finset (Grid r q)} (pos : 0 < q)
    (room : t * r * k ≤ q) (small : S.card < t ^ r) :
    k * S.card ≤ (S.biUnion moves).card := by
  by_contra! fail
  let cost (P : Finset (Grid r q)) : ℤ := (t * weight P : ℕ) - (q * P.card : ℕ)
  have tr : 0 < t*r := by
    have nonzero : S.card ≠ 0 := by intro e; rw [e,mul_zero] at fail; omega
    by_cases e : t * r = 0
    · have zero : t = 0 ∨ r = 0 := Nat.mul_eq_zero.mp e
      rcases zero with h|h
      · by_cases er : r = 0
        · simp only [er,pow_zero] at small
          omega
        simp [h,er] at small
      · simp only [h,pow_zero] at small
        omega
    omega
  have neg : cost S < 0 := by
    have b := calc
      t * weight S ≤ t * (r * (S.biUnion moves).card) := Nat.mul_le_mul_left _ (swept_bound S)
      _ = t * r * (S.biUnion moves).card := by ring
      _ < t * r * (k * S.card) := Nat.mul_lt_mul_of_pos_left fail tr
      _ = t * r * k * S.card := by ring
      _ ≤ q * S.card := Nat.mul_le_mul_right _ room
    unfold cost
    omega
  obtain ⟨P,mem,best⟩ := S.powerset.exists_min_image cost ⟨S,mem_powerset.mpr Subset.rfl⟩
  have sub := mem_powerset.mp mem
  have bad := (best S (mem_powerset.mpr Subset.rfl)).trans_lt neg
  have alive : P.Nonempty := by
    by_contra! e
    simp [cost,e,weight,swept] at bad
  obtain ⟨u,hu⟩ := alive
  have thick (j) (v) (hv : v ∈ P) : t ≤ (P ∩ line j v).card := by
    let Q := P \ line j v
    have lower := best Q (mem_powerset.mpr (sdiff_subset.trans sub))
    have loss : t * weight Q + t * q ≤ t * weight P := by
      rw [← mul_add]
      exact Nat.mul_le_mul_left t (erase_line hv j)
    have split : q * Q.card + q * (P ∩ line j v).card = q * P.card := by
      rw [← mul_add,card_sdiff_add_card_inter]
    apply Nat.le_of_mul_le_mul_left _ pos
    rw [mul_comm q t]
    unfold cost at lower
    omega
  have many := slice_size hu thick univ
  rw [card_univ,Fintype.card_fin] at many
  exact small.not_ge (many.trans (card_le_card ((filter_subset _ _).trans sub)))

end Knowing.PrefixProof
