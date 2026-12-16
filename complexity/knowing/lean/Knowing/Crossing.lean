import Knowing.Piece
import Mathlib.Data.Fintype.Option

/-!
# Which signs have to change together?

Divide each coordinate by its value at a fixed fully signed point, so the
reference point is the vector of ones. A coordinate that can take both signs
can be flipped together with exactly the coordinates equal to it throughout
the set. This works for strict tests without any closure assumption.
-/

noncomputable section
namespace Knowing.Signs
open Finset
open scoped Classical

variable {V : Type} [Fintype V]

def Remains (a b : ℝ) := (0 < a → 0 < b) ∧ (a < 0 → b < 0)

theorem dominate (x y : V → ℝ) :
    ∃ t : ℝ, 0 < t ∧ ∀ i, Remains (x i) (t*x i + y i) := by
  let w := fun i => |y i| / |x i|
  have nn (i) : 0 ≤ w i := div_nonneg (abs_nonneg _) (abs_nonneg _)
  let t := (∑ i, w i) + 1
  have pos : 0 < t := add_pos_of_nonneg_of_pos (sum_nonneg fun i _ => nn i) zero_lt_one
  refine ⟨t,pos,fun i => ?_⟩
  have h : w i < t := lt_of_le_of_lt
    (single_le_sum (s:=univ) (f:=w) (fun j _ => nn j) (mem_univ i)) (lt_add_one _)
  constructor
  · intro h₁
    have b := (div_lt_iff₀ (abs_pos.mpr h₁.ne')).mp h
    rw [abs_of_pos h₁] at b
    linarith [neg_le_abs (y i)]
  · intro h₁
    have b := (div_lt_iff₀ (abs_pos.mpr h₁.ne)).mp h
    rw [abs_of_neg h₁] at b
    linarith [le_abs_self (y i)]

variable {C : Set (V → ℝ)} {i : V}

def together (C : Set (V → ℝ)) (i j : V) := ∀ x ∈ C, x i = x j

private theorem separate (mix : Mix C) (neg : ∃ x ∈ C, x i < 0) (S : Finset V) :
    ∃ x ∈ C, x i < 0 ∧ ∀ j ∈ S, ¬together C i j → x i ≠ x j := by
  induction S using Finset.induction_on with
  | empty =>
    obtain ⟨x,hx,n⟩ := neg
    exact ⟨x,hx,n,by simp⟩
  | @insert j S _ ih =>
    obtain ⟨x,hx,n,sep⟩ := ih
    by_cases easy : ¬together C i j → x i ≠ x j
    · exact ⟨x,hx,n,by simpa using And.intro easy sep⟩
    push Not at easy
    obtain ⟨y,hy,ne⟩ : ∃ y ∈ C, y i ≠ y j := by
      simpa [together] using easy.1
    let f := fun (p : V → ℝ) (a : Option V) => a.elim (p i) (fun k => p i - p k)
    obtain ⟨t,pos,keep⟩ := dominate (f x) (f y)
    let z := fun a => t*x a + 1*y a
    have l : z i < 0 := by simpa [z,f] using (keep none).2 n
    refine ⟨z,mix x hx y hy t 1 pos zero_lt_one,l,?_⟩
    intro a ha no
    rcases mem_insert.mp ha with rfl|mem
    · unfold z
      rw [easy.2]
      simpa using ne
    have k : Remains (x i-x a) (t*(x i-x a)+(y i-y a)) := keep (some a)
    unfold z
    rcases lt_or_gt_of_ne (sep a mem no) with lt|gt
    · linarith [k.2 (sub_neg.mpr lt)]
    · linarith [k.1 (sub_pos.mpr gt)]

def regular (x : V → ℝ) := ∀ i, x i ≠ 0

theorem crossing (mix : Mix C) (one : (fun _ => (1:ℝ)) ∈ C)
    (neg : ∃ x ∈ C, x i < 0) :
    ∃ a ∈ C, ∃ b ∈ C, regular a ∧ regular b ∧
      ∀ j, (0 < a j ↔ 0 < b j) ↔ ¬together C i j := by
  obtain ⟨x,hx,n,sep⟩ := separate mix neg univ
  let u := fun j => -x i * 1 + 1*x j
  have hu : u ∈ C := mix _ one _ hx _ _ (neg_pos.mpr n) zero_lt_one
  obtain ⟨p,hp,r⟩ := dominate u (fun _ => 1)
  obtain ⟨q,hq,s⟩ := dominate u x
  let a := fun j => p*u j + 1*1
  let b := fun j => q*u j + 1*x j
  have all (j : V) : a j ≠ 0 ∧ b j ≠ 0 ∧ ((0 < a j ↔ 0 < b j) ↔ ¬together C i j) := by
    by_cases eq : together C i j
    · have e := eq x hx
      have z : u j = 0 := by unfold u; linarith
      simp [a,b,z,eq,← e,not_lt.mpr n.le,n.ne]
    have ne : u j ≠ 0 := by
      have h := sep j (mem_univ j) eq
      unfold u
      intro z
      apply h
      linarith
    rcases lt_or_gt_of_ne ne with lt|gt
    · have l : a j < 0 := by simpa [a] using (r j).2 lt
      have m : b j < 0 := by simpa [b] using (s j).2 lt
      simp [eq,l.ne,m.ne,not_lt.mpr l.le,not_lt.mpr m.le]
    · have l : 0 < a j := by simpa [a] using (r j).1 gt
      have m : 0 < b j := by simpa [b] using (s j).1 gt
      simp [eq,l.ne',m.ne',l,m]
  exact ⟨a,mix _ hu _ one p 1 hp zero_lt_one,b,mix _ hu _ hx q 1 hq zero_lt_one,
    fun j => (all j).1, fun j => (all j).2.1, fun j => (all j).2.2⟩

end Knowing.Signs
