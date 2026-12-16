import Knowing.Diagonal
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
# How much can the number of present edges tell a monotone circuit?

A label depending only on the count may freely select any of a list
of monotone circuits. If two widely separated counts get the same
label, one of the circuits solves a smaller matching problem outright.
-/

noncomputable section
namespace Knowing.Inversions
open Finset Matching
open scoped Classical

variable {V W I : Type} [Fintype V] [Fintype W] [DecidableEq V] [DecidableEq W]

def edges (g : Graph V) := ∑ i, ∑ j, if g i j then (1:ℕ) else 0

omit [DecidableEq V] [DecidableEq W] in
theorem count_diagonal (g : Graph V) (h : Graph W) :
    edges (diagonal g h) = edges g + edges h := by
  simp [edges,Fintype.sum_sum_type,diagonal,-sum_boole]
  apply congrArg₂ Nat.add <;> apply sum_congr rfl <;> intro i _ <;>
    apply sum_congr rfl <;> intro j _ <;> split_ifs <;> grind

omit [DecidableEq V] in
theorem count_total (g : Graph V) : edges g ≤ Fintype.card V * Fintype.card V := by
  have le : edges g ≤ ∑ _i : V, ∑ _j : V, (1:ℕ) :=
    sum_le_sum fun i _ => sum_le_sum fun j _ => by split <;> decide
  simpa using le

theorem count_perm (σ : Equiv.Perm V) :
    edges (fun i j => σ i = j) = Fintype.card V := by
  have e (i : V) : ∑ j, (if σ i = j then (1:ℕ) else 0) = 1 := by simp
  unfold edges
  rw [show Fintype.card V = ∑ _ : V, (1:ℕ) by simp]
  apply sum_congr rfl
  intro i _
  refine Eq.trans ?_ (e i)
  exact sum_congr rfl fun j _ => by split_ifs <;> rfl

def fill (A : Finset (W × W)) : Graph W := fun i j => (i,j) ∈ A

theorem count_fill (A : Finset (W × W)) : edges (fill A) = A.card := by
  unfold edges
  rw [← Fintype.sum_prod_type' (fun i j => if fill A i j then (1:ℕ) else 0)]
  simp [fill]

def diag (W : Type) [Fintype W] [DecidableEq W] :=
  univ.image (fun w : W => (w,w))

theorem full {A : Finset (W × W)} (h : diag W ⊆ A) : perfect (fill A) :=
  ⟨Equiv.refl _, fun i => h (mem_image.mpr ⟨i, mem_univ _,rfl⟩)⟩

omit [DecidableEq W] in
theorem per_count {z : ℕ} {A : Finset (W × W)} (lo : A.card ≤ z)
    (hi : z ≤ Fintype.card W * Fintype.card W) :
    ∃ B : Finset (W × W), A ⊆ B ∧ B.card = z := by
  obtain ⟨B,h,_,eq⟩ := exists_subsuperset_card_eq (subset_univ A) lo (by simpa)
  exact ⟨B,h,eq⟩

variable {s x y : ℕ}

theorem two_counts {f : Signal (Graph (V ⊕ W))}
    (cost : Computes (inputs (V ⊕ W)) s f)
    (lo : Fintype.card V + Fintype.card W ≤ x)
    (gap : x + Fintype.card V * Fintype.card V ≤ y + Fintype.card V)
    (hi : y ≤ Fintype.card W * Fintype.card W)
    (first : ∀ g, edges g = x → (f g ↔ perfect g))
    (last : ∀ g, edges g = y → (f g ↔ perfect g)) :
    Computes (inputs V) s perfect := by
  have ux : x ≤ y := by
    have : Fintype.card V ≤ Fintype.card V * Fintype.card V := by
      exact Nat.le_mul_self _
    omega
  have count : (diag W).card = Fintype.card W := by
    rw [diag,card_image_of_injective _ (by intro i j e; simpa using e),card_univ]
  obtain ⟨A,sub,sz⟩ := per_count (z:=x-Fintype.card V)
    (A:=diag W) (by omega) (by omega)
  let r := fun g : Graph V => diagonal g (fill A)
  have proj : Projection r := diagonal_proj (by exact fun _ h => h) (const_proj' _)
  have ok : f ∘ r = perfect := by
    obtain ⟨D,run,hout⟩ := cost
    funext g
    apply propext
    constructor
    · intro yes
      have n := count_total g
      obtain ⟨B,sup,eq⟩ := per_count (z:=y-edges g) (A:=A) (by omega) (by omega)
      have grow : ∀ i j, r g i j → diagonal g (fill B) i j := by
        rintro (i|i) (j|j) <;> simp [r,diagonal,fill]
        exact fun h => sup h
      have later := mono run _ _ grow f hout yes
      have he : edges (diagonal g (fill B)) = y := by
        rw [count_diagonal,count_fill]
        omega
      exact ((same ..).mp ((last _ he).mp later)).1
    rintro ⟨σ,yes⟩
    let p : Graph V := fun i j => σ i = j
    have pm : perfect p := ⟨σ,fun _ => rfl⟩
    have he : edges (r p) = x := by
      rw [show r p = diagonal p (fill A) from rfl,count_diagonal,count_perm σ,count_fill]
      omega
    have grow : ∀ i j, r p i j → r g i j := by
      rintro (i|i) (j|j) <;> simp [r,diagonal,p]
      exact fun h => h ▸ yes _
    exact mono run _ _ grow f hout ((first _ he).mpr ((same ..).mpr ⟨pm, full sub⟩))
  rw [← ok]
  exact cost.restrict _ proj
where
  const_proj' (h : Graph W) : Projection (V:=V) (fun _ => h) :=
    fun a _ => .inl ⟨a h,fun _ => Iff.rfl⟩

/-- Even choosing the circuit itself, with no charge for the choice, needs
many distinct labels. The spacing m² here can be reduced to m²-m. -/
theorem labels [Fintype I] (code : ℕ → I) (F : I → Signal (Graph (V ⊕ W)))
    (each : ∀ i, Computes (inputs (V ⊕ W)) s (F i))
    (ok : ∀ g, F (code (edges g)) g ↔ perfect g)
    (hard : ¬Computes (inputs V) s perfect) :
    Fintype.card W * Fintype.card W <
      Fintype.card V + Fintype.card W + Fintype.card I * (Fintype.card V * Fintype.card V) := by
  by_contra! small
  let a := Fintype.card V + Fintype.card W
  let d := Fintype.card V * Fintype.card V
  let q := Fintype.card I
  let weight := fun i : Fin (q+1) => a + i.val * d
  have separate (i j : Fin (q+1)) (lt : i.val < j.val) :
      code (weight i) ≠ code (weight j) := by
    intro eq
    have gap : i.val*d + d ≤ j.val*d := by
      rw [← Nat.succ_mul]
      exact Nat.mul_le_mul_right _ lt
    have top := Nat.mul_le_mul_right d (show j.val ≤ q by omega)
    apply hard
    refine two_counts (x:=weight i) (y:=weight j) (each (code (weight i))) ?_ ?_ ?_ ?_ ?_
    · exact Nat.le_add_right ..
    · unfold weight
      omega
    · exact (Nat.add_le_add_left top a).trans small
    · intro g hg
      rw [← hg]
      exact ok g
    · intro g hg
      rw [eq,← hg]
      exact ok g
  have inj : Function.Injective (code ∘ weight) := by
    intro i j e
    rcases lt_trichotomy i.val j.val with lt|eq|gt
    · exact (separate i j lt e).elim
    · exact Fin.ext eq
    · exact (separate j i gt e.symm).elim
  have le := Fintype.card_le_of_injective _ inj
  rw [Fintype.card_fin] at le
  exact (Nat.not_succ_le_self _) le

end Knowing.Inversions
