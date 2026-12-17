import Knowing.LengthClasses

/-! # The exact-length, distinct-input promise -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory

variable {D : Word → Bool} {R : Related} {f : Encoder} {b : Bool}
    {P : Domain} {B : Set Word}

/-- P can enforce an arity schedule. The polynomial size bound on a
successful arity need not be the schedule used by the verifier. -/
theorem exact_compression (hard : IsNPHard raw (language D)) (cl : Classes R)
    (fast : E encodeBitChunks f) (test : Test encodeBitChunks P)
    (ok : Restricted D b (equalLength R) f B P)
    {a : ℕ → ℕ} (poly : Sized unary a) (c N : ℕ)
    (short : ∀ n ≥ N, ∃ t, 0 < t ∧ t ≤ a n ∧ ∀ l : List Word, l.length = t →
      l.Nodup → (∀ x ∈ l, x.length = n) → Together R l → (∀ x ∈ l, D x = false) →
      P l ∧ (f l).length ≤ t*(c*logWidth n)) : NP = coNP := by
  by_contra diff
  obtain ⟨n,le,m,big,u,one,len,no,rel,recov⟩ :=
    exact_family diff hard cl (tag_time test fast) (ok.separates cl.equal)
      (poly.mul (blocks (c+1))) N
  obtain ⟨t,pos,cap,valid⟩ := short n le
  obtain ⟨v,inj,long⟩ := recov.long ((Nat.mul_le_mul_right _ cap).trans big) pos
  let l := List.ofFn (u ∘ v)
  have lengths : ∀ x ∈ l, x.length = n := by
    simpa [l,List.mem_ofFn] using show ∀ i, (u (v i)).length = n from fun _ => len _
  have links : Together R l := by
    simpa [l,Together,List.mem_ofFn] using
      show ∀ i j, R (u (v i),u (v j)) = true from fun _ _ => rel _ _
  have none : ∀ x ∈ l, D x = false := by
    simpa [l,List.mem_ofFn] using show ∀ i, D (u (v i)) = false from fun _ => no _
  obtain ⟨legal,small⟩ := valid l List.length_ofFn (List.nodup_ofFn.mpr (one.comp inj))
    lengths links none
  apply (Nat.not_le_of_lt long)
  have hp : 0 < logWidth n := (Nat.lt_clog_iff_pow_lt (by decide : 1 < 2)).mpr (by simp; omega)
  change (tag P f l).length ≤ _
  rw [tag,ite_eq_left legal,List.length_cons,Nat.add_mul,one_mul,Nat.mul_add]
  exact Nat.add_le_add small (Nat.mul_pos pos hp)

end Knowing.Compression
