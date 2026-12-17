import Knowing.DigitSearch
import Knowing.CutBound

/-! # A single table answering every ordered query by digit comparisons -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {b x y d j : ℕ}

/-- The second component includes the entire more significant prefix of the cut.
Each table can still use at most b of these addresses at each level. -/
def key (b y j : ℕ) := (j,y / b^j)

def table (b d x : ℕ) :=
  (range d).biUnion fun j =>
    ((range b).filter fun t =>
      if j % 2 = 0 then t ≤ x / b^j % b else x / b^j % b ≤ t).image
      fun t => (j,t + b * (x / b^(j+1)))

theorem table_size (b d x) : (table b d x).card ≤ d*b := by
  apply card_biUnion_le.trans
  exact (sum_le_sum (s:=range d) (g:=fun _ => b)
    (fun j _ => card_image_le.trans ((card_filter_le _ _).trans (card_range b).le))).trans
    (by simp)

theorem table_hit (pos : 0 < b) (lt : j < d) :
    key b y j ∈ table b d x ↔ test b x y j := by
  have decomp (z : ℕ) : z / b^j % b + b * (z / b^(j+1)) = z / b^j := by
    rw [pow_succ,← Nat.div_div_eq_div_mul,Nat.mod_add_div]
  simp only [key,table,mem_biUnion,mem_image,mem_filter,mem_range,Prod.mk.injEq]
  constructor
  · rintro ⟨i,_,t,⟨small,cmp⟩,rfl,eq⟩
    have div : y / b^(i+1) = x / b^(i+1) := by
      rw [pow_succ,← Nat.div_div_eq_div_mul,← eq,Nat.add_mul_div_left _ _ pos,
        Nat.div_eq_of_lt small,zero_add,pow_succ]
    refine ⟨div.symm,?_⟩
    have u := decomp x
    split at cmp <;> split <;> omega
  intro h
  refine ⟨j,lt,y/b^j % b,⟨Nat.mod_lt _ pos,?_⟩,rfl,by rw [h.1,decomp]⟩
  have u := decomp x
  have v := decomp y
  rw [h.1] at u
  have t := h.2
  split at t <;> split <;> omega

theorem compares (ps : List ℕ) (pos : 0 < b) :
    catalog (table b (score ps)) ps (range (b^score ps)) := by
  intro y hy
  let S := range (b ^ score ps)
  have tip (x) (hx : x ∈ S) :
      ∃ r ≤ score ps, (∀ i, test b x y i ↔ r ≤ i) ∧ (y ≤ x ↔ r % 2 = 0) :=
    transition (mem_range.mp hx) (mem_range.mp hy)
  choose! r bound reply cmp using tip
  apply batch_search (a:=0) (r:=r) ps (key b y)
  · exact fun i hi => ⟨Nat.zero_le _,by simpa using bound i hi⟩
  · intro i hi j hj
    exact (table_hit pos (by simpa using hj)).trans (reply i hi j)
  intro x hx z hz e
  rw [cmp x hx,cmp z hz,e]

theorem attainable (ps : List ℕ) (pos : 0 < b) :
    ∃ M : ℕ → Finset (ℕ × ℕ), (∀ i, (M i).card ≤ score ps * b) ∧
      catalog M ps (range (b^score ps)) :=
  ⟨_,table_size b (score ps),compares ps pos⟩

end Knowing.Comparison
