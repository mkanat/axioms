import Knowing.GraphKeys

/-! # Combining the sampled edge tests and controlling false positives -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset Patterns

variable {X E : Type} [DecidableEq X] [Fintype X]
    {n r t d h D B : ℕ} {W : Finset X} {f : Edge n → Test X} {a : Noise D} {e : ℝ}

omit [DecidableEq X] in
theorem many_misses {p : ℝ} (pos : 0 ≤ p) (one : p ≤ 1) (S : Finset E)
    (bad : E → Test X) {u : Test X}
    (part : ∀ Y, u Y → ∃ i ∈ S, bad i Y)
    (est : ∀ i ∈ S, bernProb univ p (bad i) ≤ e) :
    bernProb univ p u ≤ S.card * e := by
  refine (bernProb_mono pos one (fun y _ => part y)).trans
    ((bernProb_exists_le S univ pos one bad).trans ?_)
  simpa using sum_le_sum est

def slack (n h : ℕ) (eps : ℝ) := (n^2:ℕ) * ((3:ℝ)^h * eps)

theorem localKeys.combine {F : Choice n}
    (key : localKeys a h d r f W) (good : ∀ i, narrow t (f i))
    (steps : n^2 < 2^h) (start : 0 < B) (pos : 0 < r)
    (few : (W.card + d).choose d ≤ B^r) (room : h*B*d ≤ D) (yes : gate F f W) :
    hasKey a.p h (slack n h a.eps) D (gate F f) W := by
  obtain ⟨U,hu,yes⟩ := yes
  have ne : (small W d).Nonempty :=
    ⟨∅,mem_small.mpr ⟨empty_subset _,by simp⟩⟩
  obtain ⟨C,sub,sz,cover⟩ := all_covered _ _ _ ne pos start (key.tuples (U:=U) yes)
    ((Probes.count_small W d).trans few) ((edges_le U).trans_lt steps)
  let T := C.biUnion id
  have bound (i) (hi : i ∈ C) : i ⊆ W ∧ i.card ≤ d := mem_small.mp (sub hi)
  refine ⟨T,biUnion_subset.mpr (fun i hi => (bound i hi).1),?_,?_⟩
  · exact (card_biUnion_le_card_mul C id d (fun i hi => (bound i hi).2)).trans
      ((Nat.mul_le_mul_right d sz).trans room)
  obtain ⟨u,v,_⟩ := rate_le a.pos.le a.one h
  have tiny := a.tiny
  unfold force miss slack
  refine le_trans (many_misses u v (U ×ˢ U) (fun i Y => ¬f i (T ∪ Y)) ?_ ?_)
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (edges_le U)) (by positivity))
  · intro Y no
    by_contra! ok
    exact no ⟨U,hu,fun i hi => ok i hi⟩
  intro i hi
  obtain ⟨c,hc,hit⟩ := cover i hi
  have st : c ⊆ T := subset_biUnion_of_mem id hc
  exact extend_force a.pos.le a.one hit (f:=f i) (g:=f i) (W:=T)
    (fun _ => (good i).1 (union_subset_union st Subset.rfl))

theorem small_trigger (p : ℝ) (h : ℕ) (e : ℝ) (t : ℕ) (g : Test X) :
    narrow t (hasKey p h e t g) := by
  constructor
  · rintro A B sub ⟨T,u,k,w⟩
    exact ⟨T,u.trans sub,k,w⟩
  rintro W ⟨T,sub,k,w⟩
  exact ⟨T,sub,k,T,Subset.rfl,k,w⟩

theorem force.larger {p z : ℝ} {g : Test X} (u : 0 ≤ p) (v : p ≤ 1)
    (le : rate p h ≤ z) (top : z ≤ 1) (mon : Monotone g) (hit : force p h e g W) :
    miss z g W ≤ e := by
  have b := bernProb_le_of_le univ (rate_le u v h).1 le top
    (E:=fun Y => g (W ∪ Y)) (fun _ _ _ _ s => mon (union_subset_union Subset.rfl s))
  unfold force miss at hit
  unfold miss
  rw [bernProb_compl] at hit ⊢
  exact (sub_le_sub_left b _).trans hit

theorem spurious {p : ℝ} {g : Test X} (u : 0 ≤ p) (v : p ≤ 1)
    (le : rate p h ≤ 1/4) (mon : Monotone g) (e0 : 0 ≤ e) (t : ℕ) :
    bernProb univ (1/4) (fun Y => hasKey p h e t g Y ∧ ¬g Y) ≤
      ((Fintype.card X + t).choose t : ℝ) * e := by
  let S := (small univ t).filter (force p h e g)
  have sz : S.card ≤ (Fintype.card X + t).choose t := by
    simpa using (card_filter_le (small (univ : Finset X) t) (force p h e g)).trans
      (Probes.count_small _ _)
  refine le_trans (many_misses (by norm_num) (by norm_num) S (fun T Y => ¬g (T ∪ Y)) ?_ ?_)
    (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr sz) e0)
  · rintro Y ⟨⟨T,sub,k,w⟩,no⟩
    exact ⟨T,mem_filter.mpr ⟨mem_small.mpr ⟨subset_univ _,k⟩,w⟩,
      by rwa [union_eq_right.mpr sub]⟩
  intro T hT
  exact force.larger u v le (by norm_num) mon (mem_filter.mp hT).2

end Knowing.Packing.Smaller
