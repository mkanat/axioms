import Inference.Records
import ReasonSpace.Consequences.Decisions.Comparisons
import Inference.Realization
import Mathlib.Basic.Sign.Basic
import Mathlib.Topology.Algebra.Order.Field

/-! Part IV. What a list of answers can leave open. An answer is the sign of a
score. Negative favors the left alternative, zero favors neither, and positive
favors the right. Individuals have distinct marks in any finite dimension.
Placing two universes in perpendicular subspaces adds their scores, which is
the idea behind every rule about Collections. -/

noncomputable section
namespace Inference.Consequences

open ReasonSpace (Term)
open Finset Heights ReasonSpace.Term Filter Topology
open SignType (sign)

variable {I : Type} [Fintype I]

/-- Exactly one answer is possible. -/
def Forced (K : Answers I) (q : Question I) (σ : SignType) : Prop :=
  ∀ τ, Possible K q τ ↔ τ = σ

def equalities (K : Answers I) : Answers I := K.filter (·.2 = 0)

variable {K L : Answers I} {q : Question I} {σ τ : SignType}

theorem Consistent.possible (h : Consistent K) (q : Question I) : ∃ τ, Possible K q τ := by
  obtain ⟨D,_,p,inj,hp⟩ := consistent_iff.mp h
  exact ⟨_,possible_iff.mpr ⟨D,_,p,inj,hp,rfl⟩⟩

theorem Possible.mono (h : Possible L q τ) (sub : K ⊆ L) : Possible K q τ := by
  rw [possible_iff] at h ⊢
  obtain ⟨D,_,p,inj,hp,eq⟩ := h
  exact ⟨D,_,p,inj,fun c hc => hp c (sub hc),eq⟩

/-! ### Entities only -/

/-- A question about three different individuals. -/
def Individual (q : Question I) : Prop :=
  ∃ a b c legal, a ≠ b ∧ a ≠ c ∧ b ≠ c ∧ q = ⟨point a,point b,point c,legal⟩

theorem same_iff {V : Type*} {r s : V → ℝ} {x y : V} :
    Same r s x y ↔ sign (s x - s y) = sign (r x - r y) := by
  simp only [Same,sign_apply,sub_pos,sub_neg]
  split_ifs <;> simp <;> grind

/-- Comparisons of ranks leave every answer open unless they force one. -/
theorem free {V : Type*} {r : V → ℝ} {K : Finset (V × V)} {x y : V}
    (h : ¬ Forces r K x y) (τ : SignType) :
    ∃ s, Agrees r s K ∧ sign (s x - s y) = τ := by
  have up {x y : V} (h : ¬ Forces r K x y) (le : r x ≤ r y) (t : ℝ) (ht : 0 ≤ t) :
      ∃ s, Agrees r s K ∧ s x - s y = r x - r y + t := by
    obtain ⟨S,L,sub,hx,closed,_,paths⟩ := grow r K x
    have hy : y ∉ S := fun hy => by
      obtain ⟨_,_,p⟩ := paths y hy
      exact h (p.mono sub).correct.2
    classical
    exact ⟨_,closed.shift ht,by simp [hx,hy]; ring⟩
  have main {x y : V} (h : ¬ Forces r K x y) (le : r x ≤ r y) (τ : SignType) :
      ∃ s, Agrees r s K ∧ sign (s x - s y) = τ := by
    cases τ with
    | zero =>
      obtain ⟨s,hs,eq⟩ := up h le (r y - r x) (by linarith)
      exact ⟨s,hs,sign_eq_zero_iff.mpr (by linarith)⟩
    | pos =>
      obtain ⟨s,hs,eq⟩ := up h le (r y - r x + 1) (by linarith)
      exact ⟨s,hs,sign_pos (by linarith)⟩
    | neg =>
      rcases le.lt_or_eq with lt | eq
      · exact ⟨r,fun _ _ => by simp [Same],sign_neg (by linarith)⟩
      obtain ⟨s,hs,eq⟩ := up (fun f => h f.symm) eq.ge 1 zero_le_one
      exact ⟨s,hs,sign_neg (by linarith)⟩
  rcases le_total (r x) (r y) with le | le
  · exact main h le τ
  obtain ⟨s,hs,eq⟩ := main (fun f => h f.symm) le (-τ)
  exact ⟨s,hs,by rw [← neg_sub, Left.sign_neg, eq, neg_neg]⟩

/-- **The Rule of Unforced Entity Answers.** -/
theorem unforced_entity (consistent : Consistent K)
    (known : ∀ c ∈ K, Individual c.1) (asked : Individual q) :
    (∃ σ, Forced K q σ) ∨ ∀ τ, Possible K q τ := by
  classical
  obtain ⟨D,_,p,inj,hp⟩ := consistent_iff.mp consistent
  let rank {D : Type} [Fintype D] (p : D → I → ℝ) (e : Finset I) : ℝ :=
    (∑ i ∈ e, ∑ j ∈ e, squared p (point i) (point j)) / 2
  have pair {D : Type} [Fintype D] (p : D → I → ℝ) {i j : I} (ne : i ≠ j) :
      rank p {i,j} = squared p (point i) (point j) := by
    have self (i : I) : squared p (point i) (point i) = 0 := by simp [squared]
    have swap : squared p (point j) (point i) = squared p (point i) (point j) :=
      sum_congr rfl fun _ _ => by ring
    simp only [rank,sum_pair ne,self,swap]
    ring
  let ends (q : Question I) : Finset I × Finset I :=
    match q with
    | ⟨.point a,.point b,.point c,_⟩ => ({a,b},{a,c})
    | _ => (∅,∅)
  have read {D : Type} [Fintype D] (p : D → I → ℝ) {q : Question I} (h : Individual q) :
      score p q = rank p (ends q).1 - rank p (ends q).2 := by
    obtain ⟨a,b,c,_,ab,ac,_,rfl⟩ := h
    simp only [ends,pair p ab,pair p ac,score]
  let M := (K.map fun c => ends c.1).toFinset
  have mem {c} (hc : c ∈ K) : ends c.1 ∈ M := List.mem_toFinset.mpr (List.mem_map_of_mem hc)
  by_cases f : Forces (rank p) M (ends q).1 (ends q).2
  · left
    refine ⟨sign (score p q),fun τ => ?_⟩
    rw [possible_iff]
    constructor
    · rintro ⟨D',_,p',_,hp',rfl⟩
      rw [read p' asked,read p asked]
      apply same_iff.mp (f _ ?_)
      intro e he
      obtain ⟨c,hc,rfl⟩ := List.mem_map.mp (List.mem_toFinset.mp he)
      rw [same_iff,← read p' (known c hc),← read p (known c hc),hp' c hc,hp c hc]
    · rintro rfl
      exact ⟨D,_,p,inj,hp,rfl⟩
  right
  intro τ
  obtain ⟨s,hs,eq⟩ := free f τ
  obtain ⟨p',c,inj',dist⟩ := realize s
  have score' {q : Question I} (h : Individual q) :
      sign (score p' q) = sign (s (ends q).1 - s (ends q).2) := by
    obtain ⟨a,b,d,legal,ab,ad,_,rfl⟩ := h
    have : score p' ⟨point a,point b,point d,legal⟩ = 2 * (s {a,b} - s {a,d}) := by
      rw [score,dist a b ab,dist a d ad]
      ring
    rw [this,sign_mul,sign_pos two_pos,one_mul]
  apply possible_iff.mpr
  refine ⟨_,inferInstance,p',inj',fun c hc => ?_,(score' asked).trans eq⟩
  rw [score' (known c hc),same_iff.mp (hs _ (mem hc)),← read p (known c hc),hp c hc]

/-! ### Collections -/

/-- Put scaled copies of two universes in perpendicular subspaces. -/
def join {D D' : Type} (a : ℝ) (p : D → I → ℝ) (b : ℝ) (p' : D' → I → ℝ) :
    D ⊕ D' → I → ℝ := Sum.elim (fun d => a • p d) (fun d => b • p' d)

section Join
variable {D D' : Type} [Fintype D] [Fintype D'] {p : D → I → ℝ} {p' : D' → I → ℝ} {a b : ℝ}

omit [Fintype I] [Fintype D] [Fintype D'] in
theorem join_injective (ha : a ≠ 0) (h : Function.Injective fun i d => p d i) :
    Function.Injective fun i d => join a p b p' d i := by
  intro i j eq
  apply h
  funext d
  exact mul_left_cancel₀ ha (congrFun eq (.inl d))

omit [Fintype I] in
theorem join_score (q : Question I) :
    score (join a p b p') q = a^2 * score p q + b^2 * score p' q := by
  have h (x y : Term I) :
      squared (join a p b p') x y = a^2 * squared p x y + b^2 * squared p' x y := by
    simp only [squared,Fintype.sum_sum_type,join,Sum.elim_inl,Sum.elim_inr,map_smul,
      smul_eq_mul,mul_sum]
    congr 1 <;> exact sum_congr rfl fun _ _ => by ring
  simp only [score,h]
  ring

end Join

/-- If either preference is possible, so is equality. -/
theorem between (left : Possible K q (-1)) (right : Possible K q 1) : Possible K q 0 := by
  rw [possible_iff] at left right ⊢
  obtain ⟨D,_,p,inj,hp,hq⟩ := left
  obtain ⟨D',_,p',_,hp',hq'⟩ := right
  rw [sign_eq_neg_one_iff] at hq
  rw [sign_eq_one_iff] at hq'
  have ha := Real.sqrt_pos.mpr hq'
  have hb := Real.sqrt_pos.mpr (neg_pos.mpr hq)
  refine ⟨_,inferInstance,join √(score p' q) p √(-score p q) p',join_injective ha.ne' inj,?_,?_⟩
  · intro c hc
    have h := hp c hc
    have h' := hp' c hc
    rw [join_score]
    have ha := pow_pos ha 2
    have hb := pow_pos hb 2
    generalize c.2 = τ at h h'
    cases τ with
    | zero =>
      change sign _ = 0 at h h'
      rw [sign_eq_zero_iff.mp h,sign_eq_zero_iff.mp h']
      simp
    | neg =>
      exact sign_neg (add_neg (mul_neg_of_pos_of_neg ha (sign_eq_neg_one_iff.mp h))
        (mul_neg_of_pos_of_neg hb (sign_eq_neg_one_iff.mp h')))
    | pos =>
      exact sign_pos (add_pos (mul_pos ha (sign_eq_one_iff.mp h))
        (mul_pos hb (sign_eq_one_iff.mp h')))
  · rw [join_score,Real.sq_sqrt hq'.le,Real.sq_sqrt (neg_pos.mpr hq).le]
    exact sign_eq_zero_iff.mpr (by ring)

theorem signs {P : SignType → Prop} : (∀ τ, P τ) ↔ P 0 ∧ P (-1) ∧ P 1 :=
  ⟨fun h => ⟨h _,h _,h _⟩,fun ⟨a,b,c⟩ τ => by cases τ <;> assumption⟩

/-- **The Rule of Unforced Collection Answers.** Marks may be nested to any
depth, both in the question and in the answers already known. -/
theorem unforced_collection (consistent : Consistent K) (q : Question I) :
    (∃ σ, Forced K q σ) ∨ (∀ τ, Possible K q τ) ∨
      (∀ τ, Possible K q τ ↔ τ = 0 ∨ τ = -1) ∨ (∀ τ, Possible K q τ ↔ τ = 0 ∨ τ = 1) := by
  obtain ⟨σ,hσ⟩ := consistent.possible q
  have := between (K := K) (q := q)
  have some : Possible K q 0 ∨ Possible K q (-1) ∨ Possible K q 1 := by
    cases σ
    · exact .inl hσ
    · exact .inr (.inl hσ)
    · exact .inr (.inr hσ)
  simp only [Forced,signs]
  by_cases h : Possible K q 0 <;> by_cases l : Possible K q (-1) <;>
    by_cases r : Possible K q 1 <;> simp_all

/-- An unforced question can always be a tie. -/
theorem unforced_tie (consistent : Consistent K) (h : ¬ ∃ σ, Forced K q σ) :
    Possible K q 0 := by
  rcases unforced_collection consistent q with f | f | f | f
  · exact (h f).elim
  all_goals simp [f]

/-- If a tie is possible, only the known equalities restrict the answer. Add a
small perpendicular copy of a universe satisfying just the equalities. It is
too small to disturb a preference, but it breaks the tie as we like. -/
theorem perturb (tie : Possible K q 0) (h : Possible (equalities K) q τ) :
    Possible K q τ := by
  rw [possible_iff] at tie h ⊢
  obtain ⟨D,_,p,inj,hp,hq⟩ := tie
  obtain ⟨D',_,p',_,hp',hq'⟩ := h
  have small : ∀ᶠ ε : ℝ in 𝓝[>] 0, ∀ c ∈ {c | c ∈ K},
      sign (score p c.1 + ε^2 * score p' c.1) = c.2 := by
    rw [eventually_all_finite K.finite_toSet]
    intro c hc
    have h := hp c hc
    have lim : Tendsto (fun ε : ℝ => score p c.1 + ε^2 * score p' c.1) (𝓝[>] 0)
        (𝓝 (score p c.1)) := by
      have : Continuous fun ε : ℝ => score p c.1 + ε^2 * score p' c.1 := by fun_prop
      simpa using (this.tendsto 0).mono_left nhdsWithin_le_nhds
    rcases lt_trichotomy (score p c.1) 0 with s | s | s
    · filter_upwards [lim.eventually_lt_const s] with ε hε
      rw [← h,sign_neg s,sign_neg hε]
    · have zero : c.2 = 0 := by rw [← h,s,sign_zero]
      have := hp' c (List.mem_filter.mpr ⟨hc,by simpa using zero⟩)
      rw [zero,sign_eq_zero_iff] at this
      simp [s,this,zero]
    · filter_upwards [lim.eventually_const_lt s] with ε hε
      rw [← h,sign_pos s,sign_pos hε]
  obtain ⟨ε,keep,pos⟩ := (small.and self_mem_nhdsWithin).exists
  refine ⟨_,inferInstance,join 1 p ε p',join_injective one_ne_zero inj,fun c hc => ?_,?_⟩
  · rw [join_score,one_pow,one_mul]
    exact keep c hc
  · rw [join_score,sign_eq_zero_iff.mp hq,mul_zero,zero_add,sign_mul,
      sign_pos (pow_pos pos 2),one_mul,hq']

/-- **The Rule of Forced Equality.** -/
theorem forced_equality (h : Forced K q 0) : Forced (equalities K) q 0 := by
  have tie := (h 0).mpr rfl
  refine fun τ => ⟨fun p => (h τ).mp (perturb tie p),?_⟩
  rintro rfl
  exact tie.mono (List.filter_subset_self K)

/-- **The Rule of Partial Knowledge.** If learning a preference rules out any
answer, it forces the answer. -/
theorem partial_knowledge {c : Question I × SignType} (preference : c.2 ≠ 0)
    (consistent : Consistent (c :: K)) (before : Possible K q τ)
    (after : ¬ Possible (c :: K) q τ) : ∃ σ, Forced (c :: K) q σ := by
  by_contra h
  apply after (perturb (unforced_tie consistent h) _)
  apply before.mono
  simp [equalities,preference]

/-- All partial knowledge comes from the equalities. Without the preferences,
an unforced question has exactly the same possible answers. -/
theorem partial_equalities (consistent : Consistent K) (h : ¬ ∃ σ, Forced K q σ) :
    Possible K q τ ↔ Possible (equalities K) q τ :=
  ⟨fun p => p.mono (List.filter_subset_self K),perturb (unforced_tie consistent h)⟩

/-! ### Exactly two answers do occur

The three individuals A, B and C are 0, 1 and 2. -/

/-- Put A at (0,0), B at (b,c) and C at (2,0). -/
def plane (b c : ℝ) : Fin 2 → Fin 3 → ℝ := ![![0,b,2],![0,c,0]]

/-- Ask A about B and the midpoint of A and C. -/
def halfway : Question (Fin 3) :=
  ⟨point 0,point 1,joint (point 0) (point 2), by
    apply (ReasonSpace.Paper.permitted_iff ..).mpr
    exact (ReasonSpace.Paper.midpoint_questions (a := (0 : Fin 3)) (t := 1) (b := 2)
      (by decide) (by decide) (by decide)).2⟩

/-- Ask B about A and C. -/
def middle : Question (Fin 3) :=
  ⟨point 1,point 0,point 2, by
    apply (ReasonSpace.Paper.permitted_iff ..).mpr
    exact ReasonSpace.Paper.ask_atoms (i := (1 : Fin 3)) (j := 0) (a := 2)
      (by decide) (by decide) (by decide)⟩

/-- Both scores compare with the same square, so each tie limits the other. -/
theorem halfway_middle {D : Type} [Fintype D] (p : D → Fin 3 → ℝ) :
    score p halfway * 2 - score p middle =
      ∑ d, (p d 0 + p d 2 - 2 * p d 1)^2 / 2 := by
  simp only [score,squared,halfway,middle,coord,← sum_sub_distrib,sum_mul]
  refine sum_congr rfl fun d _ => ?_
  simp
  ring

/-- Exactly two answers can remain when a known answer involves a Collection,
and also when only the question does. -/
theorem two_answers_remain :
    (∀ τ, Possible [(halfway,0)] middle τ ↔ τ = 0 ∨ τ = -1) ∧
    (∀ τ, Possible [(middle,0)] halfway τ ↔ τ = 0 ∨ τ = 1) := by
  simp only [possible_iff]
  have distinct (b c : ℝ) (h0 : b ≠ 0) (h2 : b ≠ 2) :
      Function.Injective fun i d => plane b c d i := by
    intro i j eq
    have := congrFun eq 0
    fin_cases i <;> fin_cases j <;> simp_all [plane,eq_comm]
  have half (b c : ℝ) : score (plane b c) halfway = b^2 + c^2 - 1 := by
    simp [score,squared,halfway,coord,plane,Fin.sum_univ_two]
  have mid (b c : ℝ) : score (plane b c) middle = 4 * (b - 1) := by
    simp [score,squared,middle,coord,plane,Fin.sum_univ_two]
    ring
  have bound {D : Type} [Fintype D] (p : D → Fin 3 → ℝ) :
      score p middle ≤ score p halfway * 2 := by
    rw [← sub_nonneg,halfway_middle]
    exact sum_nonneg fun _ _ => by positivity
  constructor
  · refine signs.mpr ⟨?_,?_,?_⟩
    · simp only [true_or,iff_true]
      exact ⟨_,inferInstance,plane 1 0,distinct _ _ (by norm_num) (by norm_num),
        by simp [Holds,half],by simp [mid]⟩
    · simp only [or_true,iff_true]
      exact ⟨_,inferInstance,plane (-1) 0,distinct _ _ (by norm_num) (by norm_num),
        by simp [Holds,half],by rw [mid]; exact sign_neg (by norm_num)⟩
    · refine iff_of_false ?_ (by decide)
      rintro ⟨D,_,p,_,hp,hq⟩
      have h : score p halfway = 0 := by simpa [Holds] using hp
      linarith [bound p,sign_eq_one_iff.mp hq]
  · refine signs.mpr ⟨?_,?_,?_⟩
    · simp only [true_or,iff_true]
      exact ⟨_,inferInstance,plane 1 0,distinct _ _ (by norm_num) (by norm_num),
        by simp [Holds,mid],by simp [half]⟩
    · refine iff_of_false ?_ (by decide)
      rintro ⟨D,_,p,_,hp,hq⟩
      have h : score p middle = 0 := by simpa [Holds] using hp
      linarith [bound p,sign_eq_neg_one_iff.mp hq]
    · simp only [or_true,iff_true]
      exact ⟨_,inferInstance,plane 1 1,distinct _ _ (by norm_num) (by norm_num),
        by simp [Holds,mid],by rw [half]; exact sign_pos (by norm_num)⟩

end Inference.Consequences
