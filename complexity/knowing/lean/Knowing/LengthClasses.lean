import Knowing.CompressionDomain

/-! # Refining a polynomial equivalence relation by input length -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch Computability ComplexityTheory Cslib.BitString

variable {D : Word → Bool} {R : Related} {f : Encoder} {b : Bool}

def equalLength (R : Related) (v : Word × Word) :=
  decide (R v = true ∧ v.1.length = v.2.length)

theorem Classes.equal (cl : Classes R) : Classes (equalLength R) := by
  obtain ⟨k,cost,all⟩ := cl.few
  have id : E unary (fun n => n) := input unary
  refine ⟨?_,?_,_,cost.mul id.succ.bound,fun n => ?_⟩
  · simp only [equalLength,decide_eq_true_eq]
    exact ⟨fun x => ⟨cl.relation.refl x,rfl⟩,
      fun h => ⟨cl.relation.symm h.1,h.2.symm⟩,
      fun h k => ⟨cl.relation.trans h.1 k.1,h.2.trans k.2⟩⟩
  · have args : E paired (fun p => p) := input paired
    exact (cl.fast.test.and (args.fst.length.eq args.snd.length)).decide
  obtain ⟨T,small,hit⟩ := all n
  let valid := fun (p : Word × ℕ) (x : Word) => R (p.1,x) = true ∧ p.2 = x.length
  have chooseOne (p) : ∃ y, ∀ x, valid p x → equalLength R (y,x) = true := by
    by_cases h : ∃ x, valid p x
    · obtain ⟨y,hy⟩ := h
      exact ⟨y,fun x hx => decide_eq_true ⟨cl.link hy.1 hx.1,hy.2.symm.trans hx.2⟩⟩
    exact ⟨[],fun x hx => False.elim (h ⟨x,hx⟩)⟩
  choose rep good using chooseOne
  refine ⟨(T ×ˢ range (n+1)).image rep,card_image_le.trans ?_,fun x len => ?_⟩
  · rw [card_product,card_range]
    exact Nat.mul_le_mul_right _ small
  obtain ⟨z,hz,rel⟩ := hit x len
  exact ⟨rep (z,x.length),mem_image_of_mem rep (mem_product.mpr
    ⟨hz,mem_range.mpr (Nat.lt_succ_of_le len)⟩),good _ _ ⟨rel,rfl⟩⟩

/-- The sizes of the inputs can be required to agree exactly. The
common length, rather than the original cutoff, can be used in the
polynomial bound on the size of the family. -/
theorem exact_family (diff : NP ≠ coNP) (hard : IsNPHard raw (language D))
    (cl : Classes R) (fast : E encodeBitChunks f) (sep : Separates D b (equalLength R) f)
    {a : ℕ → ℕ} (poly : Sized unary a) (N : ℕ) :
    ∃ j ≥ N, ∃ m ≥ a j, ∃ u : Fin m → Word, Function.Injective u ∧
      (∀ i, (u i).length = j) ∧ (∀ i, D (u i) = false) ∧
      (∀ i k, R (u i,u k) = true) ∧ Recovers f u := by
  obtain ⟨p,hp⟩ := poly
  have cost : Sized unary (fun n => p.eval n) := ⟨p,fun _ => by simp⟩
  obtain ⟨n,_,u,inj,len,no,same,ok⟩ :=
    negative_family diff hard cl.equal fast sep
      ((cost.add (constSized (shortWords N).card)).add (constSized 1)) N
  let m := p.eval n + (shortWords N).card + 1
  let j := (u 0).length
  have lengths (i : Fin m) : (u i).length = j := (of_decide_eq_true (same i 0)).2
  have big : N ≤ j := by
    by_contra! lt
    have card := card_le_card (show univ.image u ⊆ shortWords N by
      intro x hx
      obtain ⟨i,_,rfl⟩ := mem_image.mp hx
      exact mem_shortWords.mpr ((lengths i).le.trans lt.le))
    rw [card_image_of_injective _ inj,card_univ,Fintype.card_fin] at card
    omega
  refine ⟨j,big,m,?_,u,inj,lengths,no,fun i k => (of_decide_eq_true (same i k)).1,ok⟩
  have le : a j ≤ p.eval j := by simpa using hp j
  exact le.trans ((p.monotone_eval_nat (len 0)).trans (by change p.eval n ≤ m; unfold m; omega))

end Knowing.Compression
