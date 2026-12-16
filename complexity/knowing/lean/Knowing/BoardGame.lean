import Knowing.CliqueRoom
import Knowing.Transcript

/-! # Finite averages for a test on distributed input blocks -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {X Y I : Type}

structure Draw (X : Type) where
  sample : Type
  trials : Finset sample
  wt : sample → ℝ
  nonneg : ∀ u, 0 ≤ wt u
  mass : ∑ u ∈ trials, wt u = 1
  val : sample → X

namespace Draw
variable (p : Draw X)

def map (f : X → Y) : Draw Y :=
  ⟨p.sample,p.trials,p.wt,p.nonneg,p.mass,f ∘ p.val⟩

def ev (f : X → ℝ) := ∑ u ∈ p.trials, p.wt u * f (p.val u)

theorem mapped (r : X → Y) (f : Y → ℝ) :
    (p.map r).ev f = p.ev (fun x => f (r x)) := rfl

@[simp] theorem const (c : ℝ) : p.ev (fun _ => c) = c := by
  unfold ev
  rw [← sum_mul,p.mass,one_mul]

theorem add (f g : X → ℝ) :
    p.ev (fun x => f x + g x) = p.ev f + p.ev g := by
  simp only [ev,mul_add,sum_add_distrib]

theorem sub (f g : X → ℝ) :
    p.ev (fun x => f x - g x) = p.ev f - p.ev g := by
  simp only [ev,mul_sub,sum_sub_distrib]

theorem mono {f g : X → ℝ} (le : ∀ x, f (p.val x) ≤ g (p.val x)) :
    p.ev f ≤ p.ev g :=
  sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (le i) (p.nonneg i)

theorem lower {f : X → ℝ} {a : ℝ} (le : ∀ x, a ≤ f (p.val x)) : a ≤ p.ev f :=
  (p.const a).symm.le.trans (p.mono le)

theorem upper {f : X → ℝ} {a : ℝ} (le : ∀ x, f (p.val x) ≤ a) : p.ev f ≤ a :=
  (p.mono (g:=fun _ => a) le).trans_eq (p.const a)

theorem sums (T : Finset I) (f : I → X → ℝ) :
    p.ev (fun x => ∑ i ∈ T, f i x) = ∑ i ∈ T, p.ev (f i) := by
  simp only [ev,mul_sum]
  rw [sum_comm]

theorem commute (q : Draw Y) (f : X → Y → ℝ) :
    p.ev (fun x => q.ev (f x)) = q.ev (fun y => p.ev (fun x => f x y)) := by
  simp only [ev,mul_sum]
  rw [sum_comm]
  apply sum_congr rfl
  intro u _
  apply sum_congr rfl
  intro v _
  ring
end Draw

def ind (p : Prop) : ℝ := if p then 1 else 0

@[simp] theorem ind_true {p} (h : p) : ind p = 1 := ite_eq_left h
@[simp] theorem ind_false {p} (h : ¬p) : ind p = 0 := ite_eq_right h

structure Trial (B : Set (Signal X)) (f : Signal X) (o : X) (δ : ℝ) where
  yes : Draw X
  no : Draw X
  accept : ∀ z, f (yes.val z)
  reject : ∀ z, ¬ f (no.val z)
  base : ¬ f o
  low : leastWire B o
  fixed : constants B
  gap : ∀ {t : ℕ} {g : Signal X}, Computes B t g →
    yes.ev (fun x => ind (g x)) ≤ no.ev (fun x => ind (g x)) + (t+1 : ℝ)*δ

end Knowing.Packing
