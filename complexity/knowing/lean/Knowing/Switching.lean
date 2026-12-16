import Knowing.Routes
import Mathlib.Data.Fintype.Pi

/-!
# A lower bound for one circuit from a schedule of small cuts

Use one independent sample for each possible last time. At a transition
freeze all but one of them. Every input bit is now a constant or one input
bit of the small block. The finite assumption is on monotone tests on
that block alone.
-/

noncomputable section
namespace Knowing.Inversions
open Matching Finset
open scoped Classical

variable {U V W Ω I : Type} {K L s b w z : ℕ}

private def swapSample [DecidableEq I] (i : I) (Ω : Type) :
    Equiv.Perm ((I → Ω) × Ω) :=
  let r := fun p : (I → Ω) × Ω => (Function.update p.1 i p.2,p.1 i)
  have undo : Function.Involutive r := by
    rintro ⟨x,y⟩
    simp [r]
  ⟨r,r,undo,undo⟩

/-- Resampling one coordinate of a uniform table preserves its distribution. -/
theorem recount [Fintype Ω] [Fintype I] [DecidableEq I]
    (i : I) (f : (I → Ω) → ℕ) :
    ∑ x : I → Ω, ∑ a : Ω, f (Function.update x i a) = (Fintype.card Ω) * ∑ x, f x := by
  calc
    _ = ∑ p : (I → Ω) × Ω, f p.1 := by
      rw [← Fintype.sum_prod_type' (fun x a => f (Function.update x i a))]
      exact Fintype.sum_equiv (swapSample i Ω) _ _ (fun _ => rfl)
    _ = _ := by simp [Fintype.sum_prod_type,mul_sum]

theorem Gap.vary [Fintype Ω] [Nonempty Ω] [Fintype I] [DecidableEq I]
    {x y : Ω → Graph V} {a d : (I → Ω) → Graph W} (h : Gap s K x y)
    (i : I) (freeze : ∀ θ : I → Ω, ∃ r : Graph V → Graph W, Projection r ∧
      (∀ u, a (Function.update θ i u) = r (x u)) ∧
      (∀ u, d (Function.update θ i u) = r (y u))) :
    Gap s K a d := by
  intro t le f small
  have each (θ : I → Ω) :
      K * (∑ u, bit (f (a (Function.update θ i u)))) ≤
      K * (∑ u, bit (f (d (Function.update θ i u)))) + Fintype.card Ω := by
    obtain ⟨r,hr,e,g⟩ := freeze θ
    simpa only [count,Function.comp_apply,e,g] using h.project hr t le f small
  have total := sum_le_sum (s:=univ) (fun θ _ => each θ)
  rw [sum_add_distrib,← mul_sum,← mul_sum, recount i (fun θ => bit (f (a θ))),
    recount i (fun θ => bit (f (d θ))),sum_const,card_univ,nsmul_eq_mul, Nat.cast_id,
    mul_left_comm K, mul_left_comm K, mul_comm (Fintype.card (I → Ω)),← mul_add] at total
  exact Nat.le_of_mul_le_mul_left total Fintype.card_pos

namespace Routes

variable (A : Routes U L) (x y : Ω → Graph V)

abbrev Samples (L : ℕ) (Ω : Type) := Fin (L+1) → Ω

def fill (step : ℕ) (θ : Samples L Ω) (i : Fin (L+1)) :=
  if i.val < step then y (θ i) else x (θ i)

def board (t step : ℕ) (θ : Samples L Ω) :=
  matrix (A.frame t (fill x y step θ))

def edit (t : ℕ) (θ : Samples L Ω) (g : Graph V) :=
  matrix (A.frame t (fun i => if i.val = t then g else fill x y t θ i))

theorem fixed (t : ℕ) (θ : Samples L Ω) : Projection (A.edit x y t θ) := by
  rintro f (⟨p,ok⟩|⟨⟨i,a⟩,⟨j,d⟩,ok⟩)
  · exact Or.inl ⟨p,fun _ => ok _⟩
  by_cases live : A.Started t i j
  · by_cases now : (A.last i j).val = t
    · right
      exact ⟨a,d,fun g => by simpa [edit,matrix,frame,live,now] using ok (A.edit x y t θ g)⟩
    left
    refine ⟨fill x y t θ (A.last i j) a d,fun g => ?_⟩
    simpa [edit,matrix,frame,live,now] using ok (A.edit x y t θ g)
  left
  refine ⟨a = d ∧ ((i = j ∧ i ≠ A.src) ∨ (i = A.dst ∧ j = A.src)),fun g => ?_⟩
  simpa [edit,matrix,frame,live] using ok (A.edit x y t θ g)

theorem dist [Fintype Ω] [Nonempty Ω] (hard : Gap s K x y) {t : ℕ} (ht : t < L) :
    Gap s K (A.board x y t t) (A.board x y t (t+1)) := by
  let j : Fin (L+1) := ⟨t,by omega⟩
  apply hard.vary j
  intro θ
  refine ⟨_,A.fixed x y t θ,fun u => ?_,fun u => ?_⟩
  all_goals
    unfold board edit
    apply congrArg matrix
    apply congrArg (A.frame t)
    funext i
    by_cases eq : i = j
    · subst i; simp [fill,j]
    have ne : i.val ≠ t := fun h => eq (Fin.ext h)
    simp only [fill,Function.update_of_ne eq,ne,ite_false]
  split_ifs <;> first | rfl | omega

variable [Fintype U] [Fintype V]

def experiments (good : ∀ a, perfect (x a)) (bad : ∀ a, Thin z (y a))
    (cuts : A.Cuts w) (cap : w*z < Fintype.card V) : Stages (U × V) (Samples L Ω) L where
  before t := A.board x y t t
  after t := A.board x y t (t+1)
  yes t ht θ := A.open_path ht _ (fun i hi => by simp [fill,not_lt.mpr hi,good])
  no t ht θ := A.closed_path ht _ (fun i hi => by
    simpa only [fill,Nat.lt_succ_iff,hi,ite_true] using bad (θ i)) cuts cap
  grow _ _ _ _ _ := A.extend _ _ _ _ _

/-- The integer L counts stages, not inputs or independent matching queries.
The large circuit has a single output on a single square. -/
theorem lower [Fintype Ω] [Nonempty Ω]
    (good : ∀ a, perfect (x a)) (bad : ∀ a, Thin z (y a))
    (cuts : A.Cuts w) (cap : w*z < Fintype.card V)
    (gap : Gap ((b+1)*(s+1)) (L*L+1) x y)
    [Fintype W] (size : Fintype.card U * Fintype.card V ≤ Fintype.card W)
    (run : All W s b) : L < 2^b :=
  many (A.experiments x y good bad cuts cap)
    (smaller (by simpa using size) run) (fun _ ht => A.dist x y gap ht)

end Routes
end Knowing.Inversions
