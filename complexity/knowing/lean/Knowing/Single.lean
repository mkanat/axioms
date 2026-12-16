import Knowing.Schedule

/-! # Few negations on a single matching matrix

The hypothesis involves only monotone circuits on one smaller block.
The conclusion counts actual NOT gates of a circuit on an arbitrary
larger square.
-/

noncomputable section
namespace Knowing.Inversions.Layers
open Finset Matching
open scoped Classical

variable {k t d : ℕ} (p : 0 < k) (limit : d ≤ 2^k)

def col (x : Node k d) : ℕ := x.2.val

def Crosses (k t : ℕ) (p : 0 < k) (limit : d ≤ 2^k) (e : Node k d × Node k d) :=
  (schedule k d p limit).Started t e.1 e.2 ∧ Region k t e.1 ∧ ¬Region k t e.2

theorem classify (_ht : t < length k d) {x y : Node k d}
    (h : Crosses k t p limit (x,y)) :
    x.1.val < 3*k+1 ∧ y.1.val = x.1.val+1 ∧
    Allowed k (phase k t) (word k t) x.1.val x.2.val y.2.val ∧
      (schedule k d p limit).Spent t x y := by
  obtain ⟨⟨u,hu,le,use⟩,inside,outside⟩ := h
  obtain ⟨level,step,left,right⟩ := endpoints p limit hu use
  have e : cross k (phase k t) (word k t) x.1.val
      (address k u x.1.val) (address k u (x.1.val+1)) := by
    rw [← left,← right]
    exact ⟨inside,fun ok => outside (by change keep k _ _ y.1.val (col y); rw [step]; exact ok)⟩
  obtain ⟨allowed,done⟩ := crossed p (mod_lt _ _) (mod_lt _ _) (before le _) e
  refine ⟨level,step,by rw [left,right]; exact allowed,?_⟩
  intro j hj later
  obtain ⟨_,_,a,b⟩ := endpoints p limit hj later
  exact time_le (done _ _ (mod_lt _ _) (left.symm.trans a) (right.symm.trans b))

def code (k t : ℕ) (e : Node k d × Node k d) :=
  (e.1.1.val,decide (e.1.2.val = address k t e.1.1.val))

theorem identify (ht : t < length k d) {x y r s : Node k d}
    (a : Crosses k t p limit (x,y)) (b : Crosses k t p limit (r,s))
    (same : code k t (x,y) = code k t (r,s)) : (x,y) = (r,s) := by
  obtain ⟨_,hx,⟨hy,u⟩,_⟩ := classify p limit ht a
  obtain ⟨_,hr,⟨hs,v⟩,_⟩ := classify p limit ht b
  have level := (Prod.mk.inj same).1
  have eq : (x.2.val = address k t x.1.val) ↔ (r.2.val = address k t r.1.val) := by
    simpa [code] using (Prod.mk.inj same).2
  unfold address at eq
  change x.1.val = r.1.val at level
  change col x = _ ∨ col x = _ at u
  change col x = _ ↔ col r = _ at eq
  rw [level] at u hy hx eq
  have xeq : x.2.val = r.2.val := by
    by_cases this : r.2.val = pos k (phase k t) (word k t) r.1.val
    · exact (eq.mpr this).trans this.symm
    exact (u.resolve_left (mt eq.mp this)).trans (v.resolve_left this).symm
  exact Prod.ext (place_eq level xeq) (place_eq (hx.trans hr.symm) (hy.trans hs.symm))

theorem cuts : (schedule k d p limit).Cuts (8*k) := by
  intro t ht
  refine ⟨univ.filter (Region k t),univ.filter (Crosses k t p limit),?_,?_,?_,?_⟩
  · exact mem_filter.mpr ⟨mem_univ _, source p limit ht⟩
  · exact fun h => sink p limit ht (mem_filter.mp h).2
  · have le : (univ.filter (Crosses k t p limit)).card ≤
        (range (3*k+1) ×ˢ (univ : Finset Bool)).card := by
      apply card_le_card_of_injOn (code k t)
      · rintro ⟨x,y⟩ h
        have e := (classify p limit ht (x:=x) (y:=y) (mem_filter.mp h).2).1
        exact mem_product.mpr ⟨mem_range.mpr e,mem_univ _⟩
      rintro ⟨x,y⟩ h ⟨r,s⟩ g eq
      exact identify p limit ht (mem_filter.mp h).2 (mem_filter.mp g).2 eq
    rw [card_product,card_range,card_univ,Fintype.card_bool] at le
    omega
  intro x y active left right
  have cross : Crosses k t p limit (x,y) := ⟨active,(mem_filter.mp left).2,
    fun inside => right (mem_filter.mpr ⟨mem_univ _,inside⟩)⟩
  exact ⟨mem_filter.mpr ⟨mem_univ _,cross⟩,(classify p limit ht cross).2.2.2⟩

include p limit in
theorem single {V W Ω : Type} [Fintype V] [Fintype W] [Fintype Ω] [Nonempty Ω]
    {x y : Ω → Graph V} {b s z : ℕ}
    (good : ∀ a, perfect (x a)) (bad : ∀ a, Thin z (y a))
    (cap : 8*k*z < Fintype.card V)
    (gap : Gap ((b+1)*(s+1)) (length k d * length k d + 1) x y)
    (size : space k d*Fintype.card V ≤ Fintype.card W)
    (run : All W s b) : length k d < 2^b :=
  (schedule k d p limit).lower x y good bad (cuts p limit) cap gap
    ((Nat.mul_le_mul_right _ (nodes k d)).trans size) run

end Knowing.Inversions.Layers
