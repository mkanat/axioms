import Knowing.LengthBucket

/-! # Sparse parity reductions with a different hidden table at each length -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Fast Blocks Batch Hash

structure Limits where
  b : ℕ → ℕ
  h : ℕ → ℕ
  k : ℕ → ℕ
  bTime : E unary b
  hTime : E unary h
  kTime : E unary k
  budget : ∀ n, Budget (b n) (h n) (k n)
  short : ∃ C, ∀ n, b n * (h n + 1) ≤ C * logWidth n

variable (L : Limits)

def Limits.room (L : Limits) (n : ℕ) := count (L.b n) (L.h n)

theorem Limits.clock : E unary (fun n => scale (L.b n) (L.h n)) := by
  obtain ⟨C,pay⟩ := L.short
  apply scale_time L.bTime L.hTime
  apply ((((sized_input unary).add (constSized 2)).pow 2).pow C).le
  intro n
  apply (Nat.pow_le_pow_right (by decide : 0 < 2) (pay n)).trans
  rw [mul_comm C,pow_mul,length_unary]
  exact Nat.pow_le_pow_left (log_double n) C

theorem Limits.cap :
    ∃ p, E unary p ∧ ∀ n j, j ≤ n → L.room j ≤ p n := by
  have print : E unary L.room := ((fixed 4).mul L.hTime).mul L.clock.sq
  obtain ⟨q,le⟩ := print.bound
  have size : Sized unary (fun n => q.eval n) := ⟨q,fun _ => by simp⟩
  obtain ⟨p,time,good⟩ := size.majorant
  exact ⟨_,time,fun n j hj => (le j).trans (by
    rw [length_unary]; exact (q.monotone_eval_nat hj).trans (good n))⟩

abbrev Printer := Word → Finset Word

def Via (D : Word → Bool) : Prop :=
  ∃ f : Printer, E raw f ∧ ∃ z : Word → Bool, E raw z ∧
    ∃ a : ℕ → Finset Word, (∀ n, (a n).card ≤ L.k n) ∧
    (∀ x, (f x).card ≤ L.h x.length ^ 2) ∧
    ∀ x, D x + z x = evaluate (f x) (a x.length)

variable {m : ℕ}

def screen (n : ℕ) (f : Printer) (z : Word → Bool) (q : Requests m) (y : Masks m) :=
  let j := busiest q n
  accepts (f ∘ q) (bucket q j) (L.b j) (L.h j) (L.k j) (y + z ∘ q)

theorem setting {p n : ℕ} {q : Requests m} {f : Printer}
    (size : ∀ j, j ≤ n → L.room j ≤ p)
    (width : ∀ x, (f x).card ≤ L.h x.length ^ 2)
    (len : ∀ i, (q i).length ≤ n) (big : (n+1)*p ≤ m) :
    let j := busiest q n
    Valid (f ∘ q) (bucket q j) (L.b j) (L.h j) (L.k j) := by
  obtain ⟨small,many⟩ := large_bucket len big
  refine ⟨L.budget _,(size _ small).trans many,fun i hi => ?_⟩
  exact (width _).trans_eq (by rw [(mem_filter.mp hi).2])

theorem screen_time {I : Type} {e : I → Word} {m n : I → ℕ}
    {f : Printer} {z : Word → Bool} {q : ∀ i, Requests (m i)} {y : ∀ i, Masks (m i)}
    (hm : E e m) (hn : E e n) (hf : E raw f) (hz : E raw z) (hq : E e q) (hy : E e y) :
    E e (fun i => screen L (n i) f z (q i) (y i)) := by
  let j := fun i => busiest (q i) (n i)
  have size := busiest_time hm hq hn
  have words := (hq.ix m).apply (atIndex e m)
  have board := functions (g:=fun i => f ∘ q i) hm (hf.pull _ words)
  have off := functions (g:=fun i => z ∘ q i) hm (hz.pull _ words)
  exact accepts_time hm board (bucket_time hm hq size)
    (L.bTime.pull j size.write) (L.hTime.pull j size.write)
    (L.clock.pull j size.write) (L.kTime.pull j size.write) (translate_time hm hy off)

end Knowing.SparseParity
