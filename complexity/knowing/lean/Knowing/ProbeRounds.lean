import Knowing.RoundCertificate

/-! # Reading consecutive groups of adaptive questions -/

noncomputable section
namespace Knowing.RoundProof
open Blocks Fast Batch
open Finset
open scoped Classical

variable {X : Type} {w d q : ℕ}
open Probes

abbrev Slot (w : ℕ) := Fin w × Masks w

def readBits (q : ℕ) (v : Word) : Masks q := fun i => v.getD i.val false
def firstBits (q : ℕ) (v : Word) := List.ofFn (readBits q v)
def before (s : Slot w) := List.ofFn fun i : Fin s.1.val => s.2 ⟨i.val,i.isLt.trans s.1.isLt⟩

theorem bits_of_length {x : Word} (len : x.length = q) : firstBits q x = x := by
  apply List.ext_getElem
  · simp [firstBits,len]
  intro i _ h
  simp [firstBits,readBits,List.getD_eq_getElem?_getD,h]

theorem before_word (i : Fin w) (x : Word) (len : x.length = i.val) :
    before (i,readBits w x) = x := bits_of_length len

theorem trim (f : Word → Bool) (n : ℕ) (le : q ≤ n) :
    firstBits q ((fun z : Word => z ++ [f z])^[n] []) =
      (fun z : Word => z ++ [f z])^[q] [] := by
  let a := fun z : Word => z ++ [f z]
  have len (m) : (a^[m] []).length = m := by
    induction m with
    | zero => rfl
    | succ m ih => rw [Function.iterate_succ_apply']; simp [a] at ih ⊢; exact ih
  induction n,le using Nat.le_induction with
  | base => exact bits_of_length (len _)
  | succ n le ih =>
    change firstBits q (a^[n+1] []) = a^[q] []
    rw [Function.iterate_succ_apply',← ih]
    apply congrArg List.ofFn
    funext i
    have valid : i.val < (a^[n] []).length := by rw [len]; exact i.isLt.trans_le le
    simp only [readBits, List.getD_eq_getElem?_getD]
    rw [show a (a^[n] []) = a^[n] [] ++ [f (a^[n] [])] from rfl,
      List.getElem?_append_left valid]

def circuit (w : ℕ) (word : X → Word) (ask : Processor) (post : Output)
    (q : ℕ → ℕ) : Protocol X (ℕ × Word) (Slot w) (Masks w) Word where
  query h s x := ((word x).length,ask (word x) (h ++ before s))
  advance h z := h ++ List.ofFn z
  answer h x := post (word x) (firstBits (q (word x).length) h)

def suffix (a : ℕ → Addresses) (ask : Processor) (h x : Word) (m : ℕ) :=
  transcript (lookup (a x.length)) (fun v t => ask v (h ++ t)) x m

def chunk (w : ℕ) (word : X → Word) (a : ℕ → Addresses) (ask : Processor)
    (h : Word) (x : X) : Masks w :=
  readBits w (suffix a ask h (word x) w)

def joint (a : ℕ → Addresses) (n : ℕ) :=
  (range (n+1)).biUnion fun m => (a m).image (Prod.mk m)

theorem joint_mem (a : ℕ → Addresses) {n m : ℕ} (h : m ≤ n) (u : Word) :
    (m,u) ∈ joint a n ↔ u ∈ a m := by simp [joint,h]

theorem joint_size {a : ℕ → Addresses} {n k : ℕ}
    (h : ∀ i ≤ n, (a i).card ≤ k) : (joint a n).card ≤ (n+1)*k := by
  apply card_biUnion_le.trans
  simpa using sum_le_sum (s:=range (n+1)) (fun i hi =>
    (card_image_le (f:=Prod.mk i) (s:=a i)).trans (h i (Nat.le_of_lt_succ (mem_range.mp hi))))

variable {word : X → Word} {a : ℕ → Addresses} {ask : Processor} {post : Output}
    {n : ℕ} {count : ℕ → ℕ}

theorem local_reply (small : ∀ x, (word x).length ≤ n) :
    consistent (circuit w word ask post count) (joint a n) (chunk w word a ask) := by
  intro h x y same
  have eq (m) (le : m ≤ w) : suffix a ask h (word x) m = suffix a ask h (word y) m := by
    induction m with
    | zero => rfl
    | succ m ih =>
      let i : Fin w := ⟨m,le⟩
      let v := suffix a ask h (word x) m
      have val : before (i,readBits w v) = v := before_word i v (length_transcript ..)
      have both := same (i,readBits w v)
      simp only [circuit,val,joint_mem a (small _)] at both
      have step (z : Word) : suffix a ask h z (m+1) =
          suffix a ask h z m ++ [lookup (a z.length) (ask z (h ++ suffix a ask h z m))] := by
        unfold suffix transcript
        rw [Function.iterate_succ_apply']
        rfl
      rw [step,step,← ih (by omega)]
      exact congrArg (fun b => v ++ [b]) (decide_eq_decide.mpr both)
  exact congrArg (readBits w) (eq w le_rfl)


theorem block (a : ℕ → Addresses) (ask : Processor) (x h : Word) (w : ℕ) :
    h ++ suffix a ask h x w = (replyStep (Probes.lookup (a x.length)) ask x)^[w] h := by
  induction w with
  | zero => exact List.append_nil _
  | succ n ih =>
    have step : suffix a ask h x (n+1) =
        suffix a ask h x n ++ [Probes.lookup (a x.length) (ask x (h ++ suffix a ask h x n))] := by
      unfold suffix transcript
      rw [Function.iterate_succ_apply']
      rfl
    rw [step,← List.append_assoc,ih,Function.iterate_succ_apply']
    rfl

theorem reach (word : X → Word) (w d : ℕ) (x : X) (h : Word) :
    run (circuit w word ask post count) (chunk w word a ask) d h x =
      post (word x) (firstBits (count (word x).length)
        ((replyStep (Probes.lookup (a (word x).length)) ask (word x))^[d*w] h)) := by
  induction d generalizing h with
  | zero => simp [run,circuit]
  | succ d ih =>
    rw [run,ih,Nat.succ_mul,Function.iterate_add_apply]
    have next : (circuit w word ask post count).advance h (chunk w word a ask h x) =
        (replyStep (Probes.lookup (a (word x).length)) ask (word x))^[w] h := by
      change h ++ firstBits w (suffix a ask h (word x) w) = _
      rw [bits_of_length (show (suffix a ask h (word x) w).length = w from length_transcript ..)]
      exact block a ask _ _ _
    rw [next]

theorem execute {D : Word → Bool} (answers : ∀ x : Word, D x =
    post x (transcript (Probes.lookup (a x.length)) ask x (count x.length)))
    (fit : ∀ x, count (word x).length ≤ d*w) (x : X) :
    run (circuit w word ask post count) (chunk w word a ask) d [] x = D (word x) := by
  rw [reach,answers]
  exact congrArg (post (word x)) (trim (fun z =>
    Probes.lookup (a (word x).length) (ask (word x) z)) _ (fit x))

end Knowing.RoundProof
