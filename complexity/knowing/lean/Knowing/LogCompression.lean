import Knowing.RecoveredImages

/-! # Any constant times the logarithm per instance -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory Cslib.BitString

variable {D : Word → Bool} {R : Related} {f : Encoder} {b : Bool}
    {m n p t : ℕ}

theorem Recovers.long {u : Fin m → Word} (ok : Recovers f u)
    (room : t * 2^(p+1) ≤ m) (pos : 0 < t) :
    ∃ a : Fin t → Fin m, Function.Injective a ∧ t*p < (f (List.ofFn (u ∘ a))).length := by
  have card := ok.product (r:=p+1) (t:=t) (by simpa using room)
  have large : (shortWords (t*p)).card < (outputs f u t).card :=
      (card_shortWords_lt _).trans_le ((Nat.pow_le_pow_right (by decide : 0 < 2)
        (show t*p+1 ≤ t*(p+1) by rw [Nat.mul_add,Nat.mul_one]; omega)).trans card)
  obtain ⟨w,mem,h⟩ := exists_mem_notMem_of_card_lt_card large
  obtain ⟨a,uniq,rfl⟩ := mem_outputs mem
  exact ⟨a,uniq,lt_of_not_ge (mt mem_shortWords.mpr h)⟩

theorem Family.long (family : Family D R f n (Fin m))
    (room : t * 2^(p+1) ≤ m) (pos : 0 < t) :
    ∃ l : List Word, l.length = t ∧ l.Nodup ∧ (∀ x ∈ l, x.length ≤ n) ∧
      Together R l ∧ (∀ x ∈ l, D x = false) ∧ t*p < (f l).length := by
  obtain ⟨u,one,len,no,same,ok⟩ := family
  obtain ⟨a,uniq,large⟩ := ok.long room pos
  refine ⟨_,List.length_ofFn,List.nodup_ofFn.mpr (one.comp uniq),?_,?_,?_,large⟩
  · simpa [List.mem_ofFn] using show ∀ i, (u (a i)).length ≤ n from fun _ => len _
  · simpa [Together,List.mem_ofFn] using
      show ∀ i j, R (u (a i),u (a j)) = true from fun _ _ => same _ _
  simpa [List.mem_ofFn] using show ∀ i, D (u (a i)) = false from fun _ => no _

theorem blocks (c : ℕ) : Sized unary (fun n => 2^(c*logWidth n+1)) := by
  have id : E unary (fun n => n) := input unary
  have time := (((id.add (fixed 2)).round.pow_const c).mul (fixed 2)).bound
  apply time.le
  intro n
  rw [pow_succ,mul_comm c,pow_mul]
  exact le_rfl

/-- For infinitely many cutoffs the same lower bound holds at every
positive arity up to a prescribed polynomial. All instances in any
one witnessing list are distinct, related and negative. -/
theorem long_lists (diff : NP ≠ coNP)
    (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (sep : Separates D b R f)
    {a : ℕ → ℕ} (poly : Sized unary a) (c N : ℕ) :
    ∃ n ≥ N, ∀ t, 0 < t → t ≤ a n →
      ∃ l : List Word, l.length = t ∧ l.Nodup ∧ (∀ x ∈ l, x.length ≤ n) ∧
        Together R l ∧ (∀ x ∈ l, D x = false) ∧ t*(c*logWidth n) < (f l).length := by
  obtain ⟨n,le,h⟩ := negative_family diff hard cl fast sep (poly.mul (blocks c)) N
  exact ⟨n,le,fun _ pos ht => h.long (Nat.mul_le_mul_right _ ht) pos⟩

/-- The arity need only exist at each sufficiently large cutoff. -/
theorem logarithmic (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (sep : Separates D b R f)
    {a : ℕ → ℕ} (poly : Sized unary a) (c N : ℕ)
    (short : ∀ n ≥ N, ∃ t, 0 < t ∧ t ≤ a n ∧ ∀ l : List Word, l.length = t →
      l.Nodup → (∀ x ∈ l, x.length ≤ n) → Together R l → (∀ x ∈ l, D x = false) →
      (f l).length ≤ t*(c*logWidth n)) : NP = coNP := by
  by_contra diff
  obtain ⟨n,hn,all⟩ := long_lists diff hard cl fast sep poly c N
  obtain ⟨t,ht,size,ok⟩ := short n hn
  obtain ⟨l,len,nd,small,rel,no,large⟩ := all t ht size
  exact (Nat.not_lt_of_le (ok l len nd small rel no)) large

end Knowing.Compression
