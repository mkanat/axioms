import Knowing.GridInterpolation
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-! # A lossless expander and a list bound for intermediate addresses -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open Polynomial
variable {L V W : Type} {m J b : ℕ} {S : Finset L}

section Counts
variable [DecidableEq V] [DecidableEq L]

def locations (S : Finset L) (tag : W → L → L → V) (x : W) :=
  (S ×ˢ S).image (fun p => (p.1,p.2,tag x p.1 p.2))

theorem location_count (tag : W → L → L → V) (x : W) :
    (locations S tag x).card = S.card^2 := by
  unfold locations
  rw [card_image_of_injective,card_product,sq]
  intro p q h
  exact Prod.ext (congrArg (fun y : L × L × V => y.1) h) (congrArg (fun y : L × L × V => y.2.1) h)

theorem frequent (tag : W → L → L → V) (x : W) {T : Finset (L × L × V)}
    (many : 2*m*S.card < (locations S tag x ∩ T).card) :
    Enough S m (fun s t => (s,t,tag x s t) ∈ T) := by
  let hits (t : L) := S.filter (fun s => (s,t,tag x s t) ∈ T)
  let imageAt (t : L) := (hits t).image (fun s => (s,t,tag x s t))
  have upper : locations S tag x ∩ T ⊆ S.biUnion imageAt := by
    intro y hy
    obtain ⟨a,e⟩ := mem_inter.mp hy
    obtain ⟨⟨s,t⟩,h,rfl⟩ := mem_image.mp a
    obtain ⟨hs,ht⟩ := mem_product.mp h
    exact mem_biUnion.mpr ⟨t,ht,mem_image.mpr ⟨s,mem_filter.mpr ⟨hs,e⟩,rfl⟩⟩
  by_contra bad
  have few : (S.filter (fun t => m ≤ (hits t).card)).card < m := by
    by_contra! strong
    apply bad
    apply strong.trans
    apply card_le_card
    intro t ht
    obtain ⟨ht,room⟩ := mem_filter.mp ht
    refine mem_filter.mpr ⟨ht,room.trans (le_of_eq ?_)⟩
    unfold hits
    congr
  have count := (many.trans_le (card_le_card upper)).trans_le card_biUnion_le
  apply count.not_ge
  calc
    _ ≤ ∑ t ∈ S, (m + if m ≤ (hits t).card then S.card else 0) := by
      apply sum_le_sum
      intro t _
      refine (card_image_le (s := hits t)).trans ?_
      split
      · exact (card_filter_le _ _).trans (Nat.le_add_left _ _)
      · omega
    _ ≤ _ := by
      rw [sum_add_distrib,← sum_filter,sum_const,sum_const,smul_eq_mul,smul_eq_mul]
      exact (Nat.add_le_add_left (Nat.mul_le_mul_right S.card few.le) _).trans_eq (by ring)

end Counts

variable [Field L] [Fintype L] {u : L}

def kernel (w : Fin m → L) : L[X] := ∑ i, C (w i) * X^i.val

omit [Fintype L] in
theorem kernel_ne {w : Fin m → L} (nz : ∃ i, w i ≠ 0) : kernel w ≠ 0 := by
  obtain ⟨i,hi⟩ := nz
  intro h
  have eq := congrArg (fun p : L[X] => p.coeff i.val) h
  simp [kernel,Fin.val_inj,hi] at eq

omit [Fintype L] in
theorem kernel_degree (pos : 0 < m) (w : Fin m → L) : (kernel w).natDegree < m := by
  have bound : (kernel w).natDegree ≤ m - 1 := by
    apply natDegree_sum_le_of_forall_le
    intro i _
    exact (natDegree_C_mul_le _ _).trans (by rw [natDegree_X_pow]; omega)
  omega

/-- The only algebraic premises are separate degree bounds on the
tests and the power identities at the common outside point. -/
structure Powers (u : L) (m b : ℕ) (tag : W → L → L → V)
    (test : V → Fin m → L) (key : W → L) : Prop where
  left : ∀ x i t, Low b (fun s => test (tag x s t) i)
  right : ∀ x i s, Low b (fun t => test (tag x s t) i)
  value : ∀ x i, test (tag x u u) i = key x ^ i.val

variable {tag : W → L → L → V} {test : V → Fin m → L} {key : W → L}

theorem Powers.decode (p : Powers u m b tag test key) (outside : u ∉ S)
    (T : Finset (L × L × V)) (small : T.card < J * (J * m)) :
    ∃ f : L[X], f ≠ 0 ∧ f.natDegree < m ∧
      ∀ x, Enough S (J+b) (fun s t => (s,t,tag x s t) ∈ T) → f.eval (key x) = 0 := by
  obtain ⟨w,nz,zero⟩ := relation (J := J) outside tag test p.left p.right T
    (by rwa [Fintype.card_fin])
  have pos : 0 < m := by
    obtain ⟨i,_⟩ := nz
    exact i.pos
  refine ⟨kernel w,kernel_ne nz,kernel_degree pos w,?_⟩
  intro x hx
  simpa only [kernel,eval_finsetSum,eval_mul,eval_C,eval_pow,eval_X,p.value] using zero x hx

theorem Powers.expand [DecidableEq L] [DecidableEq V] {A : Finset W} {tests : V → Fin A.card → L}
    (p : Powers u A.card b tag tests key)
    (outside : u ∉ S) (rich : J+b ≤ S.card) (inj : Set.InjOn key ↑A) :
    J * (J * A.card) ≤ (A.biUnion (locations S tag)).card := by
  by_contra! few
  obtain ⟨f,nz,degree,all⟩ := p.decode outside _ few
  apply nz
  apply eq_zero_of_natDegree_lt_card_of_eval_eq_zero' f (A.image key)
  · intro z hz
    obtain ⟨x,hx,rfl⟩ := mem_image.mp hz
    refine all x (Enough.every rich ?_)
    intro s hs t ht
    exact mem_biUnion.mpr ⟨x,hx,mem_image.mpr ⟨(s,t),mem_product.mpr ⟨hs,ht⟩,rfl⟩⟩
  · rwa [card_image_of_injOn inj]

end Knowing.CoreGap
