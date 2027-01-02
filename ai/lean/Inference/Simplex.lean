import Inference.Realization

/-! A regular simplex requires at least one less than the number of
differences, even with arbitrary nesting. Each supplied score is linear
in the squared distances. Fix one distance and take a kernel vector for
all scores. Realization turns this vector into a new drawing with the
original scores multiplied by a common positive factor. -/

noncomputable section
namespace Inference.Simplex

open ReasonSpace (Term)
open Heights ReasonSpace.Term Finset

variable {I : Type} [Fintype I] [DecidableEq I]

abbrev Edge (I : Type) [Fintype I] := ↥((univ : Finset I).powersetCard 2)
abbrev Drawing (I : Type) := (Finset I ⊕ I) → I → ℝ

def value (r : Edge I → ℝ) (x : Finset I) :=
  if h : x ∈ univ.powersetCard 2 then r ⟨x,h⟩ else 0

def Represents (p : Drawing I) (r : Edge I → ℝ) :=
  ∀ i j, i ≠ j → squared p (point i) (point j) = value r {i,j}

omit [DecidableEq I] in
private theorem average (p : Drawing I) (a b c : Term I) :
    squared p (joint a b) c =
      (1/2:ℝ) * (squared p a c + squared p b c) - (1/4:ℝ) * squared p a b := by
  unfold squared
  rw [← sum_add_distrib, mul_sum, mul_sum, ← sum_sub_distrib]
  apply sum_congr rfl
  intro d _
  simp only [coord, LinearMap.smul_apply,LinearMap.add_apply,smul_eq_mul]
  ring

omit [DecidableEq I] in
private theorem sym (p : Drawing I) (a b : Term I) :
    squared p a b = squared p b a := by
  apply sum_congr rfl
  intro d _
  exact sub_sq_comm _ _

private def size : Term I → ℕ
  | .point _ => 1
  | .joint a b => size a + size b + 1

private def LinearDistance (a b : Term I) :=
  ∃ f : (Edge I → ℝ) →ₗ[ℝ] ℝ, ∀ p r, Represents p r → squared p a b = f r

private theorem combine {a b c : Term I}
    (ac : LinearDistance a c) (bc : LinearDistance b c) (ab : LinearDistance a b) :
    LinearDistance (joint a b) c := by
  obtain ⟨f,hf⟩ := ac
  obtain ⟨g,hg⟩ := bc
  obtain ⟨j,hj⟩ := ab
  refine ⟨(1/2:ℝ) • (f + g) - (1/4:ℝ) • j, fun p r h => ?_⟩
  rw [average,hf p r h,hg p r h,hj p r h]
  rfl

private theorem linear (a b : Term I) : LinearDistance a b := by
  induction h : size a + size b using Nat.strong_induction_on generalizing a b with
  | ind n ih =>
    cases a with
    | joint a c =>
      simp only [size] at h
      exact combine (ih _ (by omega) a b rfl) (ih _ (by omega) c b rfl)
        (ih _ (by omega) a c rfl)
    | point i =>
      cases b with
      | joint a b =>
        simp only [size] at h
        obtain ⟨f,hf⟩ := combine (ih _ (by simp [size]; omega) a (point i) rfl)
          (ih _ (by simp [size]; omega) b (point i) rfl) (ih _ (by omega) a b rfl)
        exact ⟨f, fun p r h => (sym p _ _).trans (hf p r h)⟩
      | point j =>
        by_cases ne : i = j
        · subst j
          exact ⟨0, by simp [squared]⟩
        have mem : {i,j} ∈ univ.powersetCard 2 := by simp [ne]
        refine ⟨LinearMap.proj (⟨{i,j},mem⟩ : Edge I), fun p r h => ?_⟩
        rw [h i j ne,value,dite_eq_left mem]
        rfl

theorem score_linear (q : Question I) :
    ∃ f : (Edge I → ℝ) →ₗ[ℝ] ℝ, ∀ p r, Represents p r → score p q = f r := by
  obtain ⟨f,hf⟩ := linear q.judge q.left
  obtain ⟨g,hg⟩ := linear q.judge q.right
  exact ⟨f-g,fun p r h => by rw [score,hf p r h,hg p r h]; rfl⟩

private theorem draw (r : Edge I → ℝ) :
    ∃ (p : Drawing I) (c : ℝ), Function.Injective (fun i d => p d i) ∧
      Represents p (c • (1 : Edge I → ℝ) + (2:ℝ) • r) := by
  obtain ⟨p,c,inj,h⟩ := realize (value r)
  refine ⟨p,c,inj,fun i j ne => ?_⟩
  have mem : {i,j} ∈ univ.powersetCard 2 := by simp [ne]
  rw [h i j ne]
  simp [value,mem]

private theorem positive {p : Drawing I} {r : Edge I → ℝ}
    (inj : Function.Injective (fun i d => p d i)) (h : Represents p r) (e : Edge I) :
    0 < r e := by
  obtain ⟨x,hx⟩ := e
  obtain ⟨i,j,ne,rfl⟩ := card_eq_two.mp (mem_powersetCard.mp hx).2
  have eq := h i j ne
  rw [value,dite_eq_left hx] at eq
  rw [← eq]
  have diff : ∃ d, p d i ≠ p d j := by
    by_contra! bad
    exact ne (inj (funext bad))
  obtain ⟨d,hd⟩ := diff
  exact sum_pos' (fun _ _ => sq_nonneg _) ⟨d,mem_univ _,sq_pos_of_ne_zero (sub_ne_zero.mpr hd)⟩

def Tied (p : Drawing I) := ∀ a b c, a ≠ b → a ≠ c → b ≠ c →
  squared p (point a) (point b) = squared p (point a) (point c)

private theorem constant {p : Drawing I} {r : Edge I → ℝ}
    (rep : Represents p r) (h : Tied p) (e f : Edge I) : r e = r f := by
  have step (a b c : I) (ab : a ≠ b) (ac : a ≠ c) :
      value r {a,b} = value r {a,c} := by
    by_cases bc : b = c
    · rw [bc]
    rw [← rep a b ab,← rep a c ac,h a b c ab ac bc]
  obtain ⟨x,hx⟩ := e
  obtain ⟨y,hy⟩ := f
  obtain ⟨a,b,ab,rfl⟩ := card_eq_two.mp (mem_powersetCard.mp hx).2
  obtain ⟨c,d,cd,rfl⟩ := card_eq_two.mp (mem_powersetCard.mp hy).2
  suffices eq : value r {a,b} = value r {c,d} by
    rwa [value,value,dite_eq_left hx,dite_eq_left hy] at eq
  by_cases ac : a = c
  · subst c
    exact step a b d ab cd
  rw [step a b c ab ac,pair_comm a c,step c a d (Ne.symm ac) cd]

/-- A single regular drawing works against every shorter description.
Even preserving all supplied scores up to the same positive multiplier
is insufficient if there are fewer than (n choose 2) - 1 questions. -/
theorem worst_case (I : Type) [Fintype I] [DecidableEq I] :
    ∃ base : Drawing I, Function.Injective (fun i d => base d i) ∧ Tied base ∧
      ∀ (k : ℕ) (qs : Fin k → Question I),
        (∀ p : Drawing I, Function.Injective (fun i d => p d i) →
          ∀ scale : ℝ, 0 < scale → (∀ j, score p (qs j) = scale * score base (qs j)) →
          Tied p) → (Fintype.card I).choose 2 - 1 ≤ k := by
  obtain ⟨base,d,inj,rep⟩ := draw (0 : Edge I → ℝ)
  simp only [smul_zero,add_zero] at rep
  refine ⟨base,inj,?_,?_⟩
  · intro a b c ab ac _
    rw [rep a b ab,rep a c ac]
    simp [value,ab,ac]
  intro k qs force
  have count : Fintype.card (Edge I) = (Fintype.card I).choose 2 := by simp [Edge]
  rw [← count]
  by_cases small : Fintype.card (Edge I) = 0
  · simp [small]
  obtain ⟨e⟩ := Fintype.card_pos_iff.mp (Nat.pos_of_ne_zero small)
  have hd : 0 < d := by simpa using positive inj rep e
  choose row eval using fun j => score_linear (qs j)
  let rows : (Edge I → ℝ) →ₗ[ℝ] (Fin k → ℝ) := LinearMap.pi row
  let f := rows.prod (LinearMap.proj e : (Edge I → ℝ) →ₗ[ℝ] ℝ)
  have inject : Function.Injective f := by
    rw [← LinearMap.ker_eq_bot,eq_bot_iff]
    intro r hr
    have zero : (rows r,r e) = (0,0) := hr
    simp only [Prod.mk.injEq] at zero
    obtain ⟨p,c,distinct,distances⟩ := draw r
    have hc : 0 < c := by simpa [zero.2] using positive distinct distances e
    have ties : Tied p := by
      apply force p distinct (c/d) (div_pos hc hd)
      intro j
      have hj : row j r = 0 := congrFun zero.1 j
      rw [eval j p _ distances,eval j base _ rep,map_add,map_smul,map_smul,map_smul,hj]
      simp only [smul_eq_mul,mul_zero,add_zero]
      rw [← mul_assoc,div_mul_cancel₀ _ hd.ne']
    change r = 0
    funext x
    have eq := constant distances ties x e
    simp [zero.2] at eq
    simpa using eq
  have bound := LinearMap.finrank_le_finrank_of_injective inject
  simp [Module.finrank_prod] at bound
  omega

end Inference.Simplex
