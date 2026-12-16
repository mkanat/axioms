import Knowing.CheckSeparation

/-! # Polynomial time verification for every fixed number of rounds -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {V : Type} {e : V → Word} {X Y J Z I H : V → Type}
    [∀ i, Code (X i)] [∀ i, Code (Y i)] [∀ i, Code (J i)] [∀ i, Code (Z i)]
    [∀ i, Code (I i)] [∀ i, Code (H i)]
    [∀ i, Fintype (J i)] [∀ i, Fintype (Z i)] [∀ i, Fintype (I i)]

structure FastProtocol (e : V → Word) (P : ∀ i, Protocol (X i) (Y i) (I i) (Z i) (H i)) : Prop where
  queries : Point e (fun i (a : H i × I i × X i) => (P i).query a.1 a.2.1 a.2.2)
  updates : Point e (fun i (a : H i × Z i) => (P i).advance a.1 a.2)
  final : Point e (fun i (a : H i × X i) => (P i).answer a.1 a.2)

variable {P : ∀ i, Protocol (X i) (Y i) (I i) (Z i) (H i)}
    {target : ∀ i, X i → Bool} {h : ∀ i, H i}

omit [∀ i, Fintype (Z i)] [∀ i, Fintype (I i)] in
theorem FastProtocol.up (fast : FastProtocol e P) (B : V → Type) [∀ i, Code (B i)] :
    FastProtocol (extra e B) (fun x => P x.1) :=
  ⟨fast.queries.up B,fast.updates.up B,fast.final.up B⟩

set_option maxHeartbeats 800000 in
theorem valid_cost {d : ℕ} (js : Small e J) (zs : Small e Z) (slots : Small e I)
    (fast : FastProtocol e P) (goal : Point e target) (start : E e h)
    {T : ∀ i, Tree (J i) (Z i) (X i) d} (read : E e T) :
    Test e (fun i => Valid (P i) (target i) (h i) (T i)) := by
  induction d generalizing V with
  | zero => exact ((fast.final.eval (start.pair read)).eq (goal.eval read)).not
  | succ n ih =>
    let B := fun i => J i × Z i
    let A := fun x : Sigma I => X x.1
    have pair := ((inner e I).up A).pair (inner _ _)
    have query := ((fast.queries.up I).up A).eval (((start.up I).up A).pair pair)
    have groups := (group_cost js zs read).up I
    have one := sep_cost (js.sets.up I) groups (f:=fun x : Sigma I =>
      (P x.1).query (h x.1) x.2) query
    have top := slots.forallAll (q:=fun i a =>
      separated ((P i).query (h i) a) univ (group (T i))) one
    have arg := inner e B
    have next := (fast.updates.up B).eval ((start.up B).pair arg.snd)
    have below := ih (js.sets.up B) (zs.sets.up B) (slots.sets.up B) (fast.up B)
      (goal.up B) next ((read.up B).apply arg)
    exact top.and ((js.pair zs).forallAll (q:=fun i a =>
      Valid (P i) (target i) ((P i).advance (h i) a.2) (T i a)) below)

theorem before_cost {w : V → ℕ} {s : ∀ i, Slot (w i)} (time : E e s) :
    E e (fun i => before (s i)) := by
  let n := fun i => (s i).1.val
  have j := (atIndex e n).val.fin (n:=fun x => w x.1) (fun x => x.2.isLt.trans (s x.1).1.isLt)
  exact bits (f:=fun i k => (s i).2 ⟨k.val,k.isLt.trans (s i).1.isLt⟩)
    time.fst.val ((time.snd.ix n).apply j)

theorem first_cost {v : V → Word} {q : V → ℕ} (word : E e v) (time : E e q) :
    E e (fun i => firstBits (q i) (v i)) :=
  bits (f:=fun i => readBits (q i) (v i)) time ((word.ix q).bit (atIndex _ _).val)

open Probes

theorem circuit_cost {w : V → ℕ} {word : ∀ i, X i → Word} {ask : Processor} {post : Output}
    {q : ℕ → ℕ} (width : E e w) (words : Point e word) (questions : Point raw ask)
    (last : Point raw post) (count : E unary q) :
    FastProtocol e (fun i => circuit (w i) (word i) ask post q) := by
  constructor
  · let B := fun i => Word × Slot (w i) × X i
    have a := inner e B
    have x := (words.up B).eval a.snd.snd
    exact x.length.pair ((questions.pull _ x).eval (a.fst.concat (before_cost a.snd.fst)))
  · let B := fun i => Word × Masks (w i)
    have a := inner e B
    exact a.fst.concat (bits (f:=fun x : Sigma B => x.2.2) (width.up B)
      ((a.snd.ix _).apply (atIndex _ _)))
  let B := fun i => Word × X i
  have a := inner e B
  have x := (words.up B).eval a.snd
  exact (last.pull _ x).eval (first_cost a.fst (count.pull _ x.length.write))

end Knowing.RoundProof
