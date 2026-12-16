import Knowing.ProbeClass

/-! # An oracle bound in terms of the parts any path can reach -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Computability ComplexityTheory Patterns

def visits (q : ℕ) (a : Addresses) (ask : Processor) (x : Word) (y : Sheet) :=
  (marked q a ask x y).image (address ask x y)

def pool (a : ℕ → Addresses) (F : ℕ → Finset Addresses) (n : ℕ) :=
  (range (n+1)).biUnion fun i => ((F i).filter (· ⊆ a i)).image (Prod.mk i)

variable {q h k : ℕ → ℕ} {a : ℕ → Addresses} {F : ℕ → Finset Addresses}
    {ask : Processor} {post : Output} {D : Word → Bool}

/-- Count positions whose questions have positive answers, including
any whose answers were withheld. The family contains all subsets of
the corresponding addresses. Only paths with no false positives matter. -/
def Local (q h : ℕ → ℕ) (a : ℕ → Addresses) (F : ℕ → Finset Addresses)
    (ask : Processor) : Prop :=
  ∀ (x : Word) y, y ⊆ marked (q x.length) (a x.length) ask x y →
    (marked (q x.length) (a x.length) ask x y).card ≤ h x.length ∧
    ∀ t ⊆ visits (q x.length) (a x.length) ask x y, t ∈ F x.length

theorem pool_size (few : Sized unary fun n => (F n).card) :
    ∃ b : ℕ → ℕ, E unary b ∧ ∀ n, (pool a F n).card ≤ b n := by
  obtain ⟨p,le⟩ := few
  have cost : Sized unary (fun n => (n+1)*p.eval n) :=
    ⟨(Polynomial.X+1)*p,fun n => by simp⟩
  obtain ⟨b,t,bound⟩ := cost.majorant
  refine ⟨_,t,fun n => card_biUnion_le.trans (le_trans ?_ (bound n))⟩
  have each (i) (hi : i ∈ range (n+1)) :
      (((F i).filter (· ⊆ a i)).image (Prod.mk i)).card ≤ p.eval n := by
    have s : (F i).card ≤ p.eval i := by simpa using le i
    exact card_image_le.trans ((card_filter_le ..).trans
      (s.trans (p.monotone_eval_nat (Nat.le_of_lt_succ (mem_range.mp hi)))))
  simpa using sum_le_sum each

theorem Local.member (ok : Local q h a F ask) {x : Word} {n : ℕ} (hx : x.length ≤ n)
    {t : Term} (ht : t ∈ terms (q x.length) (h x.length)) :
    (x.length,support ask x t) ∈ pool a F n ↔ support ask x t ⊆ a x.length := by
  simp only [pool,mem_biUnion,mem_range,mem_image,mem_filter,Prod.mk.injEq]
  constructor
  · rintro ⟨i,_,u,⟨_,sub⟩,rfl,rfl⟩
    exact sub
  intro sub
  obtain ⟨y,z⟩ := t
  obtain ⟨hy,hz⟩ := mem_product.mp ht
  obtain ⟨u,v⟩ := (support_iff (mem_small.mp hy).1 (mem_small.mp hz).1).mp sub
  exact ⟨_,Nat.lt_succ_of_le hx,_,⟨(ok x y u).2 _
    (image_mono _ (union_subset u v)),sub⟩,rfl,rfl⟩

theorem Local.kernel (ok : Local q h a F ask) (hq : E unary q) (hh : E unary h)
    (work : Sized unary (binomial q h)) (few : Sized unary fun n => (F n).card)
    (queries : Point raw ask) (out : Point raw post)
    (answers : ∀ x : Word,
      D x = post x (transcript (lookup (a x.length)) ask x (q x.length))) :
    KernelTest D := by
  obtain ⟨b,time,few'⟩ := pool_size (a:=a) few
  apply Atoms.kernel (a:=series q h ask post) (row_cost hq hh work)
    (label_cost queries) (weight_cost hq out) (fun x t _ => unit_weights x t) time
  intro n
  refine ⟨_,few' n,fun x hx => ?_⟩
  rw [answers]
  refine Eq.trans ?_ (expanded post (fun y sub => (ok x y sub).1))
  refine sum_congr rfl fun t ht => ?_
  simp only [series,ok.member hx (show t ∈ terms (q x.length) (h x.length) from ht)]

theorem Local.collapse (ok : Local q h a F ask) (hq : E unary q) (hh : E unary h)
    (work : Sized unary (binomial q h)) (few : Sized unary fun n => (F n).card)
    (queries : Point raw ask) (out : Point raw post)
    (answers : ∀ x : Word,
      D x = post x (transcript (lookup (a x.length)) ask x (q x.length)))
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP :=
  equal_of_walsh_hard (ok.kernel hq hh work few queries out answers).pairs.walsh hard


/-- Both the number of queries and the overall number of positive
addresses can be large. The second binomial now involves h, not q. -/
theorem limited_hits (hq : E unary q) (hh : E unary h)
    (work : Sized unary (binomial q h)) (few : Sized unary (binomial k h))
    (queries : Point raw ask) (out : Point raw post)
    (size : ∀ n, (a n).card ≤ k n)
    (hits : ∀ (x : Word) y, y ⊆ marked (q x.length) (a x.length) ask x y →
      (marked (q x.length) (a x.length) ask x y).card ≤ h x.length)
    (answers : ∀ x : Word,
      D x = post x (transcript (lookup (a x.length)) ask x (q x.length)))
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := by
  let family := fun n => small (a n) (h n)
  have ok : Local q h a family ask := by
    intro x y sub
    have hx := hits x y sub
    refine ⟨hx,fun t st => mem_small.mpr ⟨?_,(card_le_card st).trans
      (card_image_le.trans hx)⟩⟩
    intro z hz
    obtain ⟨i,hi,rfl⟩ := mem_image.mp (st hz)
    exact (mem_filter.mp hi).2
  apply ok.collapse hq hh work _ queries out answers hard
  exact few.le (fun n => (count_small ..).trans
    (Nat.choose_le_choose _ (Nat.add_le_add_right (size n) _)))

end Knowing.Probes
