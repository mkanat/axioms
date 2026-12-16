import Knowing.Tape

/-!
# Polynomial time for a varying family of finite data

For each input i we know the tape e i. The indices need not have
decidable equality. A read of a dependent datum always uses a single
total machine on bit strings. Correctness is required on the indicated
tapes, and the clock applies even to malformed tapes.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

class Code (A : Type) where
  put : A → Word
  inj : Function.Injective put

export Code (put)

instance : Code Word := ⟨id,Function.injective_id⟩
instance : Code Bool := ⟨encodeBool,by intro x y h; simpa [encodeBool] using h⟩

def unary (n : ℕ) := List.replicate n false

@[simp] theorem length_unary (n : ℕ) : (unary n).length = n := by simp [unary]

instance : Code ℕ := ⟨unary,fun _ _ h => by simpa using congrArg List.length h⟩
instance {n : ℕ} : Code (Fin n) :=
  ⟨fun i => unary i.val,fun _ _ h => Fin.ext (Code.inj (A:=ℕ) h)⟩

instance {A B : Type} [Code A] [Code B] : Code (A × B) where
  put a := paired (put a.1,put a.2)
  inj := by
    intro x y eq
    have l := congrArg left eq
    have r := congrArg right eq
    rw [left_spec,left_spec] at l
    rw [right_spec,right_spec] at r
    exact Prod.ext (Code.inj l) (Code.inj r)

variable {I J : Type}

def Reads (e f : I → Word) : Prop :=
  ∃ g, ComputableInPolyTime raw raw g ∧ ∀ x, g (e x) = f x

def E (e : I → Word) {A : I → Type} [∀ i, Code (A i)] (a : ∀ i, A i) :=
  Reads e (fun i => put (a i))

def Sized (e : I → Word) (f : I → ℕ) : Prop :=
  ∃ p : Polynomial ℕ, ∀ x, f x ≤ p.eval (e x).length

variable {e : I → Word} {d : J → Word} {A : I → Type} [∀ i, Code (A i)]
  {a : ∀ i, A i}

theorem input (e : I → Word) : E e e := ⟨id,computableInPolyTime_id raw,fun _ => rfl⟩

theorem fixed {T : Type} [Code T] (t : T) : E e (fun _ => t) :=
  ⟨_,constP (put t),fun _ => rfl⟩

theorem E.write (h : E e a) : E e (fun i => put (a i)) := h

theorem E.machine (h : E e a) :
    ComputableInPolyTime e raw (fun x => put (a x)) := by
  obtain ⟨_,g,hg⟩ := h
  exact g.reencode fun x => (hg x).symm

theorem E.length_bound (h : E e a) : Sized e (fun i => (put (a i)).length) :=
  h.machine.exists_output_length_poly

theorem E.bound {n : I → ℕ} (h : E e n) : Sized e n := by
  simpa only [show (put : ℕ → Word) = unary from rfl,length_unary] using h.length_bound

theorem E.pull (h : E e a) (f : J → I) (u : E d (fun x => e (f x))) :
    E d (fun x => a (f x)) := by
  obtain ⟨g,hg,eg⟩ := h
  obtain ⟨v,hv,ev⟩ := u
  refine ⟨_,hv.comp hg,fun x => ?_⟩
  change g (v (d x)) = _
  rw [ev]
  exact eg _

theorem E.congr (h : E e a) {b : ∀ i, A i} (same : ∀ i, a i = b i) : E e b := by
  rwa [← funext same]

theorem E.transport (h : E e a) {B : I → Type} [∀ i, Code (B i)]
    {b : ∀ i, B i} (same : ∀ i, put (a i) = put (b i)) : E e b := by
  unfold E
  rw [← funext same]
  exact h

theorem E.pair {B : I → Type} [∀ i, Code (B i)] {b : ∀ i, B i}
    (h : E e a) (k : E e b) : E e (fun i => (a i,b i)) := by
  obtain ⟨f,hf,ef⟩ := h
  obtain ⟨g,hg,eg⟩ := k
  have H : ComputableInPolyTime raw raw (fun w => paired (f w,g w)) := by
    obtain ⟨M⟩ := (hf.prodMk hg).comp to_paired
    exact ⟨{ M with outputsFun := fun i => M.outputsFun i }⟩
  exact ⟨_,H,fun i => by rw [ef,eg]; rfl⟩

theorem leftP : ComputableInPolyTime raw raw left :=
  splitP.build_bool_list (getP fstP (addP (mulP (constP 6) sndP) (constP 3)))

theorem rightP : ComputableInPolyTime raw raw right :=
  (divP (subP lengthP (addP (mulP (constP 6) splitP) (constP 1))) (constP 3)).build_bool_list
    (getP fstP (addP (addP (mulP (constP 6) (fstP.comp splitP)) (constP 2))
      (mulP (constP 3) sndP)))

variable {B : I → Type} [∀ i, Code (B i)] {p : ∀ i, A i × B i}

theorem E.fst (h : E e p) : E e (fun i => (p i).1) := by
  obtain ⟨f,hf,ef⟩ := h
  exact ⟨_,hf.comp leftP,fun i => by rw [Function.comp_apply,ef]; exact left_spec _ _⟩

theorem E.snd (h : E e p) : E e (fun i => (p i).2) := by
  obtain ⟨f,hf,ef⟩ := h
  exact ⟨_,hf.comp rightP,fun i => by rw [Function.comp_apply,ef]; exact right_spec _ _⟩

end Knowing.Fast
