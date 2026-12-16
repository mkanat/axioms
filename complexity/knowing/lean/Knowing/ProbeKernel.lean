import Knowing.ProbeSeries

/-! # One polynomial bound on all the active labels up to a given length -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Patterns

def labels (q : ℕ → ℕ) (a : ℕ → Addresses) (n : ℕ) :=
  (range (n+1)).biUnion fun i => (small (a i) (q i)).image (Prod.mk i)

variable {q k : ℕ → ℕ} {a : ℕ → Addresses} {n : ℕ} {ask : Processor} {post : Output}

theorem label_at {t : Term} {x : Word} (hx : x.length ≤ n)
    (ht : t ∈ terms (q x.length) (k x.length)) :
    (x.length,support ask x t) ∈ labels q a n ↔ support ask x t ⊆ a x.length := by
  simp [labels,mem_small,hx,support_limit (ask:=ask) (x:=x) ht]

theorem few_labels (size : ∀ i, (a i).card ≤ k i) (small : Sized unary (binomial q k)) :
    ∃ b : ℕ → ℕ, E unary b ∧ ∀ n, (labels q a n).card ≤ b n := by
  obtain ⟨p,le⟩ := small
  have cost : Sized unary (fun n => (n+1)*p.eval n) :=
    ⟨(Polynomial.X+1)*p,fun n => by simp⟩
  obtain ⟨b,t,bound⟩ := cost.majorant
  refine ⟨_,t,fun n => card_biUnion_le.trans (le_trans ?_ (bound n))⟩
  have each (i) (hi : i ∈ range (n+1)) :
      ((Patterns.small (a i) (q i)).image (Prod.mk i)).card ≤ p.eval n := by
    have s : binomial q k i ≤ p.eval i := by simpa using le i
    refine card_image_le.trans ((count_small ..).trans ?_)
    apply le_trans _ (s.trans (p.monotone_eval_nat (Nat.le_of_lt_succ (mem_range.mp hi))))
    rw [binomial,← Nat.choose_symm_add (a:=q i) (b:=k i)]
    exact Nat.choose_le_choose _ (by have := size i; omega)
  simpa using sum_le_sum each

theorem signed_answer {x : Word} (hx : x.length ≤ n)
    (limit : ∀ y, (marked (q x.length) (a x.length) ask x y).card ≤ k x.length) :
    (series q k ask post).score x (labels q a n) =
      Pairs.sign (post x (transcript (lookup (a x.length)) ask x (q x.length))) := by
  refine Eq.trans ?_ (expanded post (fun y _ => limit y))
  refine sum_congr rfl fun t ht => ?_
  simp only [series,label_at (a:=a) hx (show t ∈ terms (q x.length) (k x.length) from ht)]

theorem probe_kernel {D : Word → Bool}
    (qcost : E unary q) (kcost : E unary k) (small : Sized unary (binomial q k))
    (queries : Point raw ask) (out : Point raw post)
    (size : ∀ n, (a n).card ≤ k n)
    (distinct : ∀ (x : Word) y, Set.InjOn (address ask x y) ↑(range (q x.length)))
    (answers : ∀ x : Word,
      D x = post x (transcript (lookup (a x.length)) ask x (q x.length))) :
    KernelTest D := by
  obtain ⟨b,time,few⟩ := few_labels size small
  apply Atoms.kernel (a:=series q k ask post) (row_cost qcost kcost small)
    (label_cost queries) (weight_cost qcost out) (fun x t _ => unit_weights x t) time
  intro n
  refine ⟨_,few n,fun x hx => ?_⟩
  rw [answers]
  exact signed_answer hx (fun y => marked_bound (size _) (distinct x y))

end Knowing.Probes
