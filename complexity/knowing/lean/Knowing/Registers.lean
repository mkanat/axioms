import Knowing.ReadBits

/-! # The costs of ordinary arithmetic and addressing -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

variable {I : Type} {e : I → Word} {m n : I → ℕ}
  {u v : I → Word} {b : I → Bool}

theorem E.length (h : E e u) : E e (fun i => (u i).length) := (h.raw.map lengthP).number

theorem E.bit (h : E e u) (k : E e n) : E e (fun i => (u i).getD (n i) false) :=
  (h.raw.binary k.nat computableInPolyTime_list_getD).bit

theorem E.concat (h : E e u) (k : E e v) : E e (fun i => u i ++ v i) :=
  (h.raw.binary k.raw computableInPolyTime_list_append).word

theorem E.add (h : E e m) (k : E e n) : E e (fun i => m i + n i) :=
  (h.nat.binary k.nat computableInPolyTime_add_unary).number

theorem E.succ (h : E e n) : E e (fun i => n i + 1) := h.add (fixed 1)

theorem E.sub (h : E e m) (k : E e n) : E e (fun i => m i - n i) :=
  (h.nat.binary k.nat computableInPolyTime_sub_unary).number

theorem E.mul (h : E e m) (k : E e n) : E e (fun i => m i * n i) :=
  (h.nat.binary k.nat computableInPolyTime_mul_unary).number

theorem E.sq (h : E e m) : E e (fun i => m i ^ 2) :=
  (h.mul h).congr (fun _ => (pow_two _).symm)

theorem E.div (h : E e m) (k : E e n) : E e (fun i => m i / n i) :=
  (h.nat.binary k.nat computableInPolyTime_div_unary).number

theorem E.mod (h : E e m) (k : E e n) : E e (fun i => m i % n i) :=
  (h.nat.binary k.nat computableInPolyTime_mod_unary).number

theorem E.le (h : E e m) (k : E e n) : Test e (fun i => m i ≤ n i) :=
  (h.nat.binary k.nat computableInPolyTime_le_unary).test.iff (fun _ => decide_eq_true_iff)

theorem E.lt (h : E e m) (k : E e n) : Test e (fun i => m i < n i) :=
  (h.nat.binary k.nat computableInPolyTime_lt_unary).test.iff (fun _ => decide_eq_true_iff)

theorem E.neg (h : E e b) : E e (fun i => !(b i)) := by
  obtain ⟨_,f,v⟩ := h.bool
  exact Reg.bit ⟨_,f.not,fun i => by rw [v]⟩

theorem E.val {x : ∀ i, Fin (n i)} (h : E e x) : E e (fun i => (x i).val) := h

theorem E.fin (h : E e m) (lt : ∀ i, m i < n i) :
    E e (fun i => (⟨m i,lt i⟩ : Fin (n i))) := h

theorem sized_input (e : I → Word) : Sized e (fun i => (e i).length) := (input e).length.bound

theorem Sized.le (h : Sized e n) (le : ∀ i, m i ≤ n i) : Sized e m := by
  obtain ⟨p,hp⟩ := h
  exact ⟨p,fun i => (le i).trans (hp i)⟩

theorem Sized.add (h : Sized e m) (g : Sized e n) : Sized e (fun i => m i+n i) := by
  obtain ⟨p,hp⟩ := h
  obtain ⟨q,hq⟩ := g
  exact ⟨p+q,fun i => by rw [Polynomial.eval_add]; exact Nat.add_le_add (hp i) (hq i)⟩

theorem Sized.mul (h : Sized e m) (g : Sized e n) : Sized e (fun i => m i*n i) := by
  obtain ⟨p,hp⟩ := h
  obtain ⟨q,hq⟩ := g
  exact ⟨p*q,fun i => by rw [Polynomial.eval_mul]; exact Nat.mul_le_mul (hp i) (hq i)⟩

theorem Sized.pow (h : Sized e m) (k : ℕ) : Sized e (fun i => m i^k) := by
  obtain ⟨p,hp⟩ := h
  exact ⟨p^k,fun i => by rw [Polynomial.eval_pow]; exact Nat.pow_le_pow_left (hp i) k⟩

theorem Sized.majorant (h : Sized e m) :
    ∃ f : I → ℕ, E e f ∧ ∀ i, m i ≤ f i := by
  obtain ⟨p,hp⟩ := h
  exact ⟨_,Reg.number ⟨_,computableInPolyTime_evalPoly_unary raw p,fun _ => rfl⟩,hp⟩

end Knowing.Fast
