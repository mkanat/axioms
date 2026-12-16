import GCDSearch
import Mathlib.Topology.Algebra.Polynomial

/-! Deciding finite GCD budgets and extracting a solver. -/
noncomputable section
namespace ReasonGCD.Synthesis
open Compatibility Profiles Polynomial Filter Set
open scoped Classical Topology

section Projection
variable {I : Type} [Fintype I] (p : I → Polynomial ℝ)
    (accept : (I → Ordering) → Prop)

def signs (t : ℝ) := fun i => compare ((p i).eval t) 0

def holds (t : ℝ) := t ∈ Ioo (0:ℝ) 1 ∧ accept (signs p t)

def regular (t : ℝ) := ∀ i, p i ≠ 0 → (p i).eval t ≠ 0

def promised := {q : ℚ | holds p accept q}

def candidates := Finset.univ.biUnion fun i => (p i).roots.toFinset

theorem locally_same {x : ℝ} (hx : regular p x) :
    ∀ᶠ y in 𝓝 x, signs p y = signs p x := by
  suffices h : ∀ᶠ y in 𝓝 x, ∀ i, signs p y i = signs p x i from
    h.mono fun _ hy => funext hy
  rw [eventually_all]
  intro i
  by_cases zero : p i = 0
  · simp [signs, zero]
  rcases lt_or_gt_of_ne (hx i zero) with lt|gt
  · filter_upwards [(isOpen_lt (p i).continuous continuous_const).eventually_mem lt]
      with y hy
    exact (compare_lt_iff_lt.mpr hy).trans (compare_lt_iff_lt.mpr lt).symm
  · filter_upwards [(isOpen_lt (continuous_const (y := (0:ℝ))) (p i).continuous).eventually_mem gt]
      with y hy
    exact (compare_gt_iff_gt.mpr hy).trans (compare_gt_iff_gt.mpr gt).symm

theorem interval {x : ℝ} (ok : holds p accept x) (hx : regular p x) :
    (promised p accept).Infinite := by
  have near : ∀ᶠ y in 𝓝 x, holds p accept y := by
    filter_upwards [isOpen_Ioo.eventually_mem ok.1, locally_same p hx] with y hy e
    exact ⟨hy,e.symm ▸ ok.2⟩
  obtain ⟨ε,pos,he⟩ := Metric.eventually_nhds_iff.mp near
  have hit : ∀ a : ℝ, x < a → ∃ q ∈ promised p accept, x < (q:ℝ) ∧ (q:ℝ) < a := by
    intro a ha
    obtain ⟨q,lo,hi⟩ := exists_rat_btwn (lt_min ha (show x < x + ε by linarith))
    refine ⟨q,he ?_,lo,(lt_min_iff.mp hi).1⟩
    rw [Real.dist_eq,abs_of_pos (sub_pos.mpr lo)]
    linarith [(lt_min_iff.mp hi).2]
  intro fin
  have sub : {q ∈ promised p accept | x < (q:ℝ)}.Finite := fin.sep _
  obtain ⟨q,hq,lo,_⟩ := hit (x+1) (by linarith)
  obtain ⟨u,hu,minimal⟩ := Set.Finite.exists_minimalFor (fun r : ℚ => (r:ℝ)) _ sub ⟨q,hq,lo⟩
  obtain ⟨v,hv,hxv,hvu⟩ := hit u hu.2
  exact hvu.not_ge (minimal ⟨hv,hxv⟩ hvu.le)

theorem isolated (no : ¬ ∃ x, holds p accept x ∧ regular p x) :
    promised p accept = {q : ℚ | (q:ℝ) ∈ candidates p ∧ holds p accept q} ∧
    (promised p accept).Finite := by
  have sub : promised p accept ⊆ (fun q : ℚ => (q:ℝ)) ⁻¹' (↑(candidates p) : Set ℝ) := by
    intro q hq
    have exceptional : ¬ regular p q := fun e => no ⟨q,hq,e⟩
    unfold regular at exceptional
    push Not at exceptional
    obtain ⟨i,hi,root⟩ := exceptional
    exact Finset.mem_biUnion.mpr ⟨i,Finset.mem_univ _, Multiset.mem_toFinset.mpr
      ((mem_roots hi).mpr root)⟩
  exact ⟨Set.ext fun _ => ⟨fun h => ⟨sub h,h⟩,fun h => h.2⟩,
    ((candidates p).finite_toSet.preimage (Rat.cast_injective (α := ℝ)).injOn).subset sub⟩

theorem rational_test : (promised p accept).Nonempty ↔
    (∃ x, holds p accept x ∧ regular p x) ∨
    (∃ q : ℚ, (q:ℝ) ∈ candidates p ∧ holds p accept q) := by
  constructor
  · intro yes
    by_cases h : ∃ x, holds p accept x ∧ regular p x
    · exact .inl h
    rw [(isolated p accept h).1] at yes
    exact .inr yes
  · rintro (⟨_,ok,h⟩|⟨q,_,hq⟩)
    · exact (interval p accept ok h).nonempty
    · exact ⟨q,hq⟩

end Projection

/-- The cached search costs no logarithmic factor in the exponent for
the ordering of a block of reads. -/
theorem key_bound (b : ℕ) :
    Fintype.card (ReasonGCD.Search.Key (3+b) b) ≤ 2^(32*(3+b)^3*(b+1)) := by
  apply (ReasonGCD.Search.keys _ _).trans
  have small : ReasonGCD.Search.alphabet (3+b) ≤ 2^(9*(3+b)^3) := by
    refine le_trans ?_ Nat.lt_two_pow_self.le
    unfold ReasonGCD.Search.alphabet
    nlinarith [Nat.zero_le (b^3),Nat.zero_le (b^2)]
  calc
    _ ≤ 2*(2^(9*(3+b)^3))^(3*b)*4^(2*(3+b)^3*(b+1)) := by gcongr
    _ = 2^(1+9*(3+b)^3*(3*b)+2*(2*(3+b)^3*(b+1))) := by
      rw [pow_add, pow_add, pow_one, pow_mul 2 (9*(3+b)^3), pow_mul 2 2]
      rfl
    _ ≤ _ := by
      apply Nat.pow_le_pow_right (by decide)
      nlinarith [Nat.zero_le (b^3),Nat.zero_le (b^2),Nat.zero_le (b^4)]

/-- Discard interval projections and collect the rest over any finite
index of histories. Each history may use its own support of signs. -/
theorem finite_pool {J : Type} [Finite J] {I : J → Type} [∀ j, Fintype (I j)]
    (p : ∀ j, I j → Polynomial ℝ) (accept : ∀ j, (I j → Ordering) → Prop) :
    ∃ D : Set ℚ, D.Finite ∧ ∀ j, (promised (p j) (accept j)).Finite →
      promised (p j) (accept j) ⊆ D := by
  let pool (j : J) := {q : ℚ | (q:ℝ) ∈ candidates (p j)}
  have each (j : J) : (pool j).Finite :=
    (candidates (p j)).finite_toSet.preimage (Rat.cast_injective (α := ℝ)).injOn
  refine ⟨⋃ j, pool j,Set.finite_iUnion each,fun j fin => ?_⟩
  have no : ¬ ∃ x, holds (p j) (accept j) x ∧ regular (p j) x := by
    rintro ⟨x,h,r⟩
    exact interval _ _ h r fin
  rw [(isolated _ _ no).1]
  exact fun _ h => Set.mem_iUnion.mpr ⟨j,h.1⟩


/-- The open case and an isolated rational cut. Zero polynomials
must not be treated as a constraint on the input. -/
theorem open_example :
    (promised (fun _ : Unit => 0) (fun _ => True)).Infinite := by
  apply interval _ _ (x := 1/2)
  · norm_num [holds]
  · simp [regular]

theorem cut_example :
    promised (fun _ : Unit => Polynomial.X - C (1/3:ℝ)) (fun v => v () = .eq) =
      {(1/3:ℚ)} := by
  ext q
  simp only [promised,Set.mem_ofPred_eq,holds,signs,eval_sub,eval_X,eval_C,compare_eq_iff_eq,
    sub_eq_zero,Set.mem_singleton_iff]
  constructor
  · rintro ⟨_,h⟩
    apply Rat.cast_injective (α := ℝ)
    simpa using h
  · rintro rfl
    norm_num


section Planning
variable {W A O : Type} (g : Rules W A O) (b : Limits)

def uniformReads (n : ℕ) : Limits := fun x => (b x).map fun t => {t with r := n}

theorem same_value (n d : ℕ) (s : Cases W) (p : Bill) :
    value g (uniformReads b n) (fun _ => 0) d s p = value g b (fun _ => 0) d s p := by
  have finishEq (u : Cases W) (q : Bill) :
      finish g (uniformReads b n) (fun _ => 0) u q = finish g b (fun _ => 0) u q := by
    unfold finish
    simp only [uniformReads,Option.map_eq_none_iff]
    split
    · rfl
    split
    · apply le_antisymm <;> simp only [iSup_le_iff,live]
      · rintro x t ⟨eq,h⟩
        obtain ⟨v,hv,_⟩ := Option.map_eq_some_iff.mp eq
        exact le_iSup_of_le x (le_iSup_of_le v (le_iSup_of_le ⟨hv,h⟩ le_rfl))
      · rintro x t ⟨eq,h⟩
        exact le_iSup_of_le x (le_iSup_of_le {t with r := n}
          (le_iSup_of_le ⟨by simp [uniformReads,eq],h⟩ le_rfl))
    · rfl
  have leg (u : Cases W) (q : Bill) :
      legal g (uniformReads b n) u q = legal g b u q := by
    funext a
    simp [legal,affordable,uniformReads,Option.map_eq_some_iff]
  induction d generalizing s p with
  | zero => exact finishEq s p
  | succ d ih =>
    rw [value, value, finishEq, leg]
    simp_rw [ih]

def solves (n d : ℕ) (s : Cases W) (p : Bill) :=
  ∃ plan, ∀ x w, (x,w) ∈ s → runs g (uniformReads b n) x w p d plan

theorem threshold (n d : ℕ) (s : Cases W) (p : Bill) :
    solves g b n d s p ↔ value g b (fun _ => 0) d s p ≤ ↑n := by
  rw [← same_value g b n, value_iff g (uniformReads b n) _ n]
  · rfl
  · intro x t eq
    obtain ⟨v,_,rfl⟩ := Option.map_eq_some_iff.mp eq
    simp

theorem minimum (n d : ℕ) (s : Cases W) (p : Bill) :
    value g b (fun _ => 0) d s p = ↑n ↔
      solves g b n d s p ∧ ∀ j < n, ¬ solves g b j d s p := by
  simp_rw [threshold]
  cases e : value g b (fun _ => 0) d s p with
  | top => simp
  | coe v =>
    change ((v : WithTop ℕ) = ↑n ↔ (v : WithTop ℕ) ≤ ↑n ∧ ∀ j < n, ¬ (v : WithTop ℕ) ≤ ↑j)
    constructor
    · intro he
      have heq : v = n := WithTop.coe_injective he
      subst n
      exact ⟨le_rfl,fun _ h ge => h.not_ge (WithTop.coe_le_coe.mp ge)⟩
    · rintro ⟨le,h⟩
      have heq : v = n := (WithTop.coe_le_coe.mp le).antisymm (le_of_not_gt fun lt => h _ lt le_rfl)
      rw [heq]
def trim : ℕ → Plan A O → Plan A O
  | _, .resume => .resume
  | _, .report o => .report o
  | 0, .act .. => .resume
  | d+1, .act a next => .act a (fun i => trim d (next i))

def nodes : Plan A O → ℕ
  | .resume | .report _ => 1
  | .act _ next => 1 + ∑ i, nodes (next i)

theorem size (d : ℕ) (t : Plan A O) : 2 * nodes (trim d t) + 1 ≤ 3^(d+1) := by
  induction d generalizing t with
  | zero => cases t <;> simp [trim,nodes]
  | succ d ih =>
    have big : 1 ≤ 3^(d+1) := Nat.one_le_pow _ _ (by decide)
    cases t with
    | resume | report => simp [trim,nodes,pow_succ (3:ℕ) (d+1)]; omega
    | act a next =>
      rw [trim,nodes,Fin.sum_univ_three,pow_succ (3:ℕ) (d+1)]
      have := ih (next 0)
      have := ih (next 1)
      have := ih (next 2)
      omega

theorem trim_run (d : ℕ) (t : Plan A O) (x : Input) (w : W) (p : Bill)
    (ok : runs g b x w p d t) : runs g b x w p d (trim d t) := by
  induction d generalizing t w p with
  | zero => cases t <;> simp_all [trim,runs]
  | succ d ih =>
    cases t with
    | resume | report => exact ok
    | act a next =>
      rw [runs] at ok
      rw [trim,runs]
      exact ⟨ok.1,ok.2.1,fun i v h => ih _ _ _ (ok.2.2 i v h)⟩

theorem synthesize (n d : ℕ) (s : Cases W) (p : Bill)
    (eq : value g b (fun _ => 0) d s p = ↑n) :
    ∃ plan, 2 * nodes plan + 1 ≤ 3^(d+1) ∧
      ∀ x w, (x,w) ∈ s → runs g (uniformReads b n) x w p d plan := by
  obtain ⟨t,ok⟩ := ((minimum g b n d s p).mp eq).1
  exact ⟨trim d t,size d t,fun x w h => trim_run _ _ _ _ _ _ _ (ok x w h)⟩

end Planning

section Separation

def fits (l m h : ℕ) (t : Compatibility.Search) :=
  ∀ i : Key, depth t i ≤ ↑(![l,m,h] i)

theorem requests (z : ℕ) (hz : 3 ≤ z) :
    (¬ ∃ t, fits 1 1 z t) ∧ fits 2 1 z (tree 0) ∧ fits 1 2 z (tree 1) := by
  unfold fits
  rw [exact_rows]
  simp_rw [attained]
  norm_cast
  constructor
  · rintro ⟨i,h⟩
    have a := h 0
    have b := h 1
    fin_cases i <;> simp [row] at a b
  · constructor <;> intro k <;> fin_cases k <;> simp [row] <;> omega

def first : Compatibility.Search → Option Key
  | .fallback => none
  | .ask i _ _ => some i

theorem forced (t : Compatibility.Search) (i : Key) (h : depth t i ≤ 1) :
    first t = some i := by
  cases t with
  | fallback => simp [depth] at h
  | ask j l r =>
    by_cases e : i = j
    · simp [first,e]
    obtain ⟨a,ha⟩ := dominates (if i < j then l else r)
    have p : ∀ u k, 1 ≤ row u k := by decide
    have lo : (1 : WithTop ℕ) ≤ depth (if i < j then l else r) i :=
      (WithTop.coe_le_coe.mpr (p a i)).trans (ha i)
    simp only [depth, e, ↓reduceIte] at h
    rw [apply_ite (fun s => depth s i)] at lo
    exact False.elim ((by decide : ¬ (1:WithTop ℕ)+1 ≤ 1)
      ((add_le_add le_rfl lo).trans h))

theorem different (z : ℕ) (u v : Compatibility.Search)
    (hu : fits 2 1 z u) (hv : fits 1 2 z v) : first u ≠ first v := by
  rw [forced u 1 (hu 1), forced v 0 (hv 0)]
  decide

/-- A connected family of drawings with one fixed answer cannot span
two samples separated by an input on which that answer is forbidden. -/
theorem separate {X : Type} [TopologicalSpace X] {n : ℕ}
    {J : Type} [Fintype J] (pieces : J → Set X) (t : X → ℝ)
    (connected : ∀ j, IsPreconnected (pieces j))
    (cont : Continuous t) (pts : Fin n → X)
    (cover : ∀ i, ∃ j, pts i ∈ pieces j)
    (gap : ∀ i k, i < k → ∃ y ∈ Icc (t (pts i)) (t (pts k)),
      ∀ j, y ∉ t '' pieces j) : n ≤ Fintype.card J := by
  choose tag hit using cover
  have inj : Function.Injective tag := by
    have diff : ∀ i k, i < k → tag i ≠ tag k := by
      intro i k lt eq
      obtain ⟨y,mid,avoid⟩ := gap i k lt
      exact avoid (tag k) ((connected _).intermediate_value (eq ▸ hit i) (hit k)
        cont.continuousOn mid)
    intro i k eq
    exact le_antisymm (le_of_not_gt fun h => diff _ _ h eq.symm)
      (le_of_not_gt fun h => diff _ _ h eq)
  simpa using Fintype.card_le_of_injective tag inj

end Separation

section Words

def word : List Bool → ℝ
  | [] => 1/2
  | false :: w => word w / 2
  | true :: w => (1 + word w) / 2

theorem inside (w : List Bool) : 0 < word w ∧ word w < 1 := by
  induction w with
  | nil => norm_num [word]
  | cons b w ih => cases b <;> rw [word] <;> constructor <;> linarith

theorem update (w : List Bool) :
    word (false :: w) < 1/2 ∧ 1/2 < word (true :: w) ∧
    word (false :: w) ≠ word w ∧ word (true :: w) ≠ word w ∧
    2 * word (false :: w) = word w ∧ 2 * word (true :: w) - 1 = word w := by
  have := inside w
  simp only [word]
  refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith

theorem ordered (pre u v : List Bool) :
    word (pre ++ false :: u) < word (pre ++ true :: v) := by
  induction pre with
  | nil => exact (update u).1.trans (update v).2.1
  | cons b w ih =>
    cases b <;> simp only [List.cons_append,word] <;> linarith

end Words
end ReasonGCD.Synthesis
