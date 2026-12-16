import Knowing.BinaryBits

/-!
# A two-entry carry table

Read from high to low. The two entries are the sum of the high parts
and the sum with an additional carry. One new pair of bits suffices to
advance both entries.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Binary

namespace Binary

def totals (x y : ℤ) := (x+y,x+y+1)

def advance (p : ℤ × ℤ) (a b : Bool) :=
  if a && b then (attach p.2 false,attach p.2 true)
  else if a || b then (attach p.1 true,attach p.2 false)
  else (attach p.1 false,attach p.1 true)

theorem advance_ok (x y : ℤ) (a b : Bool) :
    advance (totals x y) a b = totals (attach x a) (attach y b) := by
  cases a <;> cases b <;> simp [advance,totals,attach] <;> omega

def sums (a b : ℤ) (n j : ℕ) := totals (high a (n-j)) (high b (n-j))

theorem sums_step (a b : ℤ) {j n : ℕ} (h : j < n) :
    advance (sums a b n j) (digit a (n-(j+1))) (digit b (n-(j+1))) = sums a b n (j+1) := by
  rw [sums,sums,advance_ok,show n-j = n-(j+1)+1 by omega,attach_high,attach_high]

theorem high_width (a : ℤ) (k : ℕ) : width (high a k) ≤ width a+1 := by
  apply width_of_lt
  rw [pow_succ]
  have := (high_le a k).trans (fit_width a)
  have : 0 < 2^width a := by positivity
  omega

theorem length_sums (a b : ℤ) (n j : ℕ) :
    (put (sums a b n j)).length ≤ 100 * (width a + width b + 10) := by
  rw [sums,totals,pair_length,int_length,int_length]
  have u := high_width a (n-j)
  have v := high_width b (n-j)
  have w := width_add (high a (n-j)) (high b (n-j))
  have z := width_add (high a (n-j)+high b (n-j)) 1
  have : width 1 = 1 := rfl
  omega

end Binary

variable {I : Type} {e : I → Word} {a b : I → ℤ} {t u : I → Bool}

theorem E.advanceSum {p : I → ℤ × ℤ} (h : E e p) (k : E e t) (l : E e u) :
    E e (fun i => Binary.advance (p i) (t i) (u i)) := by
  have and := (k.test.and l.test).iff (q:=fun i => (t i && u i) = true) fun i => by simp
  have or := (k.test.or l.test).iff (q:=fun i => (t i || u i) = true) fun i => by simp
  exact and.choose ((h.snd.attach (fixed false)).pair (h.snd.attach (fixed true)))
    (or.choose ((h.fst.attach (fixed true)).pair (h.snd.attach (fixed false)))
      ((h.fst.attach (fixed false)).pair (h.fst.attach (fixed true))))

theorem E.sums_init (h : E e a) (k : E e b) {n : I → ℕ}
    (u : ∀ i, Binary.width (a i) ≤ n i) (v : ∀ i, Binary.width (b i) ≤ n i) :
    E e (fun i => sums (a i) (b i) (n i) 0) := by
  simp only [sums,Nat.sub_zero,high_top (u _),high_top (v _)]
  apply h.side.byBit (fun i x => totals (if x then -1 else 0) (if Binary.side (b i) then -1 else 0))
  · exact k.side.byBit (fun _ y => totals 0 (if y then -1 else 0)) (fixed _) (fixed _)
  exact k.side.byBit (fun _ y => totals (-1) (if y then -1 else 0)) (fixed _) (fixed _)

theorem E.zadd (h : E e a) (k : E e b) : E e (fun i => a i + b i) := by
  let n := fun i => Binary.width (a i) + Binary.width (b i)
  have steps : E e n := h.width.add k.width
  let z := fun i => sums (a i) (b i) (n i)
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have off := (steps.ix n).sub (atIndex e n).val.succ
  have next := (state (indexed e n) prev).advanceSum (((h.ix n).digit off).more prev)
    (((k.ix n).digit off).more prev)
  have time := run z steps (h.sums_init k (fun _ => Nat.le_add_right ..)
    (fun _ => Nat.le_add_left ..)) (next.congr (fun x => sums_step _ _ x.2.isLt))
    ((constSized 100).mul (steps.bound.add (constSized 10))) (fun _ _ _ => length_sums ..)
  exact time.fst.congr fun _ => by simp [z,sums,totals,high_zero]

theorem E.zneg (h : E e a) : E e (fun i => -a i) :=
  (h.complement.zadd (fixed (1:ℤ))).congr fun _ => by ring

theorem E.zsub (h : E e a) (k : E e b) : E e (fun i => a i - b i) :=
  (h.zadd k.zneg).congr fun _ => by ring

theorem E.zlt (h : E e a) (k : E e b) : Test e (fun i => a i < b i) :=
  (h.zsub k).negative.iff fun _ => sub_neg

theorem E.zle (h : E e a) (k : E e b) : Test e (fun i => a i ≤ b i) :=
  (k.zlt h).not.iff fun _ => not_lt

end Knowing.Fast
