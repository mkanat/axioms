import Knowing.LogWidth

/-!
# A uniform clock for querying indexed patterns

The reduction compiles one predicate of a label of width j, independent
of the eventual width r(n). Its length is polynomial in the input and j.
If the number of labels is polynomial in n, there is a polynomially
computable length cutoff n covering this very computation at j = r(n).
-/

noncomputable section
namespace Knowing.Fast
open Blocks Batch Finset
open scoped Classical

variable {I : Type} {e : I → Word} {r : I → ℕ}
  {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]

abbrev PatternInput (T : Type) (r : ℕ) := (T → Masks r) × Masks r

theorem Small.patternBound (d : Small e T) (h : E e r) :
    ∃ b, Sized e b ∧ ∀ i (a : PatternInput (T i) (r i)), (put a).length ≤ b i := by
  have u := h.bound.maskSize
  refine ⟨_,(d.card.bound.cells (d.sets.length_bound.duo u)).duo u,fun i a => ?_⟩
  rw [pair_length]
  have m := table_size (f:=a.1) (n:=maskSize (r i))
    (fun k => key_le (mem_univ k)) (fun _ => mask_le _)
  have z := mask_le a.2
  unfold duo cells
  omega

abbrev widthArg (I : Type) := Σ _ : I, ℕ
abbrev widthInput (e : I → Word) := extra e (fun _ => ℕ)

theorem Sized.fit {m : widthArg I → ℕ} (h : Sized (widthInput e) m)
    {a : ℕ → ℕ} (time : E unary a) (count : Sized unary (fun n => 2^a n)) :
    ∃ n : I → ℕ, E e n ∧ ∀ i, m ⟨i,a (n i)⟩ ≤ n i := by
  obtain ⟨p,hp⟩ := h
  obtain ⟨d,_,major⟩ := poly_exponent p
  let k := fun t : ℕ => (6*t+3*t^2+3)^d
  have id : E unary (fun t => t) := input unary
  have fast : E unary k := ((((fixed 6).mul id).add ((fixed 3).mul id.sq)).add
    (fixed 3)).pow_const d
  obtain ⟨q,hq⟩ := ((time.pow_two count).pull k fast.write).bound
  obtain ⟨b,_,bound⟩ := poly_exponent q
  have le (t : ℕ) (big : 2*b+2 ≤ t) : a (k t) ≤ t^2 := by
    have small : 2^a (k t) ≤ (t+2)^b := (hq t).trans (by simpa using bound t)
    apply (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp
    refine small.trans ((Nat.pow_le_pow_left (Nat.le_pow_clog (by decide : 1 < 2) _) b).trans ?_)
    rw [← pow_mul]
    apply Nat.pow_le_pow_right (by decide)
    exact (Nat.mul_le_mul_right _ (clog_le _)).trans (by nlinarith)
  let t := fun i => (e i).length + (2*b+2)
  have clk : E e t := (input e).length.add (fixed _)
  refine ⟨_,fast.pull t clk.write,fun i => (hp _).trans ((major _).trans ?_)⟩
  unfold k
  apply Nat.pow_le_pow_left
  change (put (e i,a (k (t i)))).length + 2 ≤ _
  rw [pair_length,length_nat]
  have h1 := le (t i) (Nat.le_add_left _ _)
  have h2 : (e i).length ≤ t i := Nat.le_add_right _ _
  change 6*(e i).length + 3*a (k (t i)) + 1 + 2 ≤ 6*t i + 3*t i^2 + 3
  omega

end Knowing.Fast
