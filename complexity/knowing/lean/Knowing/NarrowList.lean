import Knowing.WalshComparable
import Knowing.OracleCollapse

/-!
# One bit of savings on a logarithmic parallel batch

A list with fewer than 2^r entries for r simultaneous replies gives a
forbidden label for a Walsh batch. Only the questions at unit vectors
are used. Both parameters and the output list have uniform clocks.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Fast Blocks Finset Batch
open scoped Classical

abbrev Requests (r : ℕ) := Fin r → Word

def NarrowList (D : Word → Bool) :=
  ∃ r : ℕ → ℕ, E unary r ∧ Sized unary (fun n => 2^r n) ∧
    ∃ L : ∀ n, Requests (r n) → Finset Word, Point unary L ∧
      ∀ n q, (∀ i, (q i).length ≤ n) →
        (L n q).card < 2^r n ∧ (List.ofFn q).map D ∈ L n q

namespace Narrow

variable {r : ℕ}

def hit (s : Finset Word) (y : Masks r) : ℕ := if List.ofFn y ∈ s then 1 else 0

def absent (r : ℕ) (s : Finset Word) : Masks r :=
  argmin univ univ_nonempty (hit s)

theorem omitted {s : Finset Word} (h : s.card < 2^r) : List.ofFn (absent r s) ∉ s := by
  let U := (univ : Finset (Masks r)).image List.ofFn
  have size : s.card < U.card := by
    unfold U
    rw [card_image_of_injective _ List.ofFn_injective]
    simpa [Masks,Fintype.card_fun] using h
  obtain ⟨w,hw,no⟩ := exists_mem_notMem_of_card_lt_card size
  obtain ⟨y,hy,rfl⟩ := mem_image.mp hw
  have good : hit s (absent r s) ≤ hit s y := least _ univ_nonempty (hit s) y hy
  intro bad
  simp [hit,bad,no] at good

theorem unit {r : ℕ} (j : Fin r) (y : Masks r) : unitMask j ⬝ᵥ y = y j := by
  rw [dotProduct,sum_eq_single_of_mem j (mem_univ _)]
  · simp [unitMask,Bool.mul_eq_and]
  intro k _ ne
  simp [unitMask,ne,Bool.mul_eq_and]; rfl

def sub (q : WalshBatch r) : Requests r := fun j => q (unitMask j)

theorem wrong {D : Word → Bool} {q : WalshBatch r} {s : Finset Word}
    (h : s.card < 2^r) (k : (List.ofFn (sub q)).map D ∈ s) :
    ∃ z, D (q z) ≠ z ⬝ᵥ absent r s := by
  by_contra! eq
  have e : D ∘ sub q = absent r s := funext fun j => (eq (unitMask j)).trans (unit j _)
  rw [List.map_ofFn,e] at k
  exact omitted h k

variable {I : Type} {e : I → Word} {n : I → ℕ}

theorem sub_cost (a : E e n) {q : ∀ i, WalshBatch (n i)} (u : E e q) :
    E e (fun i => sub (q i)) := by
  have d : Small (indexed e n) (fun x => Fin (n x.1)) := a.finset.ix n
  exact functions a ((u.ix n).apply (d.unitMask (atIndex e n)))

theorem absent_cost (a : E e n) (b : Sized e (fun i => 2^n i))
    {s : I → Finset Word} (u : E e s) : E e (fun i => absent (n i) (s i)) := by
  let V := fun i => (univ : Finset (Masks (n i)))
  have n' := a.over V
  have v := item e V
  have w := bits (f:=fun x => x.2.val) n' ((v.ix _).apply (atIndex _ _))
  exact (a.masks b).sets.argmin (fun _ => univ_nonempty) (f:=fun i => hit (s i))
    (((u.over V).mem w).choose (fixed 1) (fixed 0))

end Narrow

theorem NarrowList.walsh {D : Word → Bool} (h : NarrowList D) : WalshComparable D := by
  obtain ⟨r,a,b,L,time,ok⟩ := h
  let G := fun n => WalshBatch (r n)
  have t := (time.up G).eval (Narrow.sub_cost (a.up G) (inner _ _))
  have B := (a.pow_two b).up G
  refine ⟨r,a,b,fun n q => Narrow.absent (r n) (L n (Narrow.sub q)),
    Narrow.absent_cost (a.up G) B.bound t,fun n q le => ?_⟩
  obtain ⟨s,k⟩ := ok n (Narrow.sub q) (fun i => le _)
  exact Narrow.wrong s k

theorem equal_of_narrow (h : NarrowList Book.counter) : P = NP := walsh_iff.mp h.walsh

end Knowing
