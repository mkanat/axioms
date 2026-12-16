import Knowing.WrongReply

/-!
# Polynomial-time computation of labels

Tables of all masks are only constructed under a bound on their number.
A parity question by itself does not require enumerating the labels.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Batch
open scoped Classical

theorem parity_odd {A : Type} (s : Finset A) (f : A → Bool) :
    parity s f = true ↔ (s.filter (fun a => f a = true)).card % 2 = 1 := by
  unfold parity
  induction s using Finset.induction_on with
  | empty => simp [Bool.zero_eq_false]
  | @insert a s ha ih =>
    rw [sum_insert ha,filter_insert]
    cases h : f a with
    | false => simpa [Bool.add_eq_xor]
    | true =>
      have ne : a ∉ s.filter (fun a => f a = true) := by simp [ha]
      rw [ite_eq_left rfl,card_insert_of_notMem ne,Bool.add_eq_xor]
      cases hs : ∑ x ∈ s, f x <;> simp [hs] at ih ⊢ <;> omega

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s : ∀ i, Finset (T i)} {r : I → ℕ}

theorem E.parity (h : E e s) {f : ∀ i, T i → Bool}
    (k : E (inside e s) (fun x => f x.1 x.2.val)) :
    E e (fun i => Batch.parity (s i) (f i)) := by
  have cnt := (h.filter (p:=fun i a => f i a = true) k.test).card
  exact (((cnt.mod (fixed 2)).eq (fixed 1)).iff
    (fun _ => (parity_odd _ _).symm)).decide.congr (by simp)

theorem Small.boolTable [∀ i, Fintype (T i)] [∀ i, DecidableEq (T i)] (h : Small e T)
    (size : Sized e (fun i => 2 ^ Fintype.card (T i))) :
    Small e (fun i => T i → Bool) := by
  let sub := fun i => (univ : Finset (T i)).powerset
  let fn := fun i (s : Finset (T i)) (a : T i) => decide (a ∈ s)
  have p := h.sets.powerset (by simpa)
  have dom : Small (inside e sub) (fun x => T x.1) := h.sets.over _
  have b := p.image (f:=fn) (dom.tabulate (f:=fun x : Σ i, ↥(sub i) => fn x.1 x.2.val)
    (((item e sub).up _).mem (inner _ _)).decide)
  apply b.congr
  intro i
  exact eq_univ_of_forall (fun g => mem_image.mpr
    ⟨univ.filter (fun a => g a = true),by simp,by funext; simp [fn]⟩)

theorem E.masks (h : E e r) (size : Sized e (fun i => 2^r i)) :
    Small e (fun i => Masks (r i)) := by
  have d : Small e (fun i => Fin (r i)) := h.finset
  have sz : Sized e (fun i => 2 ^ Fintype.card (Fin (r i))) := by simpa only [Fintype.card_fin]
  exact d.boolTable sz

theorem E.xor {b c : I → Bool} (h : E e b) (k : E e c) :
    E e (fun i => b i ^^ c i) :=
  (h.eq k).not.decide.congr fun i => by cases b i <;> cases c i <;> decide

theorem E.zeroMask (h : E e r) : E e (fun i => (0 : Masks (r i))) :=
  functions h (fixed false)

theorem E.maskSub (h : E e r) {a b : ∀ i, Masks (r i)} (u : E e a) (v : E e b) :
    E e (fun i => a i - b i) :=
  functions h (((u.ix r).apply (atIndex _ _)).xor ((v.ix r).apply (atIndex _ _)))

variable [∀ i, Fintype (T i)] {c : ∀ i, T i → Masks (r i)}

theorem E.label (h : E e r) (hc : E e c) (hs : E e s) :
    E e (fun i => Hash.value (c i) (s i)) := by
  apply functions h
  let u := fun x : Σ i, Fin (r i) => s x.1
  have p := (hs.ix r).parity (f:=fun x a => c x.1 a x.2)
    ((((hc.ix r).over u).apply (item _ _)).apply ((atIndex _ _).over _))
  exact p.congr (fun x => (Hash.queries _ _ _).symm)

theorem Small.limit [∀ i, DecidableEq (T i)] (d : Small e T) (h : E e r)
    (hs : E e s) (hc : E e c) : E e (fun i => Hash.limit (s i) (c i)) :=
  d.tabulate (((hs.up _).mem (inner _ _)).choose
    ((hc.up _).apply (inner _ _)) (h.zeroMask.up _))

end Knowing.Fast
