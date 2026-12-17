import Knowing.CollisionCheck

/-! # A uniform tape verifier for guessed collisions -/

noncomputable section
namespace Knowing.Compression
open Finset
open scoped Classical

open Blocks Fast Batch RoundProof Computability

variable {V : Type} {e : V → Word} {r m : V → ℕ}
    {R : Related} {f : Encoder}

theorem read_index (len : E e m) : Readable e (fun i => Fin (m i+1)) := by
  let read := fun i (w : Word) =>
    (⟨min w.length (m i),Nat.lt_succ_of_le (min_le_right ..)⟩ : Fin (m i+1))
  have a := (inner e (Proofs V)).length.min (len.up _)
  refine ⟨read,m,a,len.bound,fun i j => ⟨unary j.val,⟨?_,by simp⟩,?_⟩⟩
  · simpa using Nat.le_of_lt_succ j.isLt
  apply Fin.ext
  simp [read,min_eq_left (Nat.le_of_lt_succ j.isLt)]

theorem read_evidence (width : E e r) (len : E e m) :
    Readable e (fun i => Evidence (Masks (r i)) (m i)) := by
  have index := read_index len
  have table := (mask_reader width).table (T:=fun i => Fin (m i+1)) len.succ.finset
  exact index.pair (index.pair (table.pair table))

variable {X : V → Type} [∀ i, Code (X i)] [∀ i, Fintype (X i)]
  {q : ∀ i, X i → Word} {w : ∀ i, Evidence (X i) (m i)}

theorem emit {a : ∀ i, Fin (m i+1) → X i} {t : ∀ i, Fin (m i+1)}
    (fast : E encodeBitChunks f) (given : E e q) (ar : E e t) (slots : E e a) :
    E e (fun i => f (contents (q i) (t i) (a i))) := by
  let n := fun i => (t i).val+1
  have j := (atIndex e n).val.fin (n:=fun x : Σ i, Fin (n i) => m x.1+1)
    (fun x => Nat.lt_of_lt_of_le x.2.isLt (Nat.succ_le_of_lt (t x.1).isLt))
  exact fast.pull _ (chunks (f:=fun i j => q i (restrictTo (t i) (a i) j))
    ar.val.succ ((given.ix n).apply ((slots.ix n).apply j)))

omit [∀ i, Fintype (X i)] in
theorem answer_cost (h : E e w) : E e (fun i => answer (w i)) :=
  h.snd.snd.fst.apply h.snd.fst

theorem check_cost (rel : E paired R) (fast : E encodeBitChunks f) (len : E e m)
    (data : E e q) (packet : E e w) : Test e (fun i => Pass (q i) R f (w i)) := by
  have t := packet.fst
  have j := packet.snd.fst
  have a := packet.snd.snd.fst
  have c := packet.snd.snd.snd
  have eq := (emit fast data t a).eq (emit fast data t c)
  let n := fun i => m i+1
  have k := atIndex e n
  have target := (answer_cost packet).ix n
  have pivot := (data.ix n).apply target
  have l := (a.ix n).apply k
  have v := (c.ix n).apply k
  have left := (rel.pull (fun x : Σ i, Fin (n i) => (q x.1 (answer (w x.1)),q x.1 ((w x.1).2.2.1 x.2)))
    (pivot.pair ((data.ix n).apply l)).write).test
  have right := (rel.pull (fun x : Σ i, Fin (n i) => (q x.1 (answer (w x.1)),q x.1 ((w x.1).2.2.2 x.2)))
    (pivot.pair ((data.ix n).apply v)).write).test
  have positions := ((k.eq (j.ix n)).not.imp (l.eq target).not).and (v.eq target).not
  have all := (k.val.le (t.ix n).val).imp (left.and (right.and positions))
  have positions : Small e (fun i => Fin (n i)) := len.succ.finset
  refine (j.val.le t.val).and (Test.and ?_ eq)
  exact positions.forallAll all

end Knowing.Compression
