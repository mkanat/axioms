import Knowing.Pointwise

/-!
# A polynomial number of decisions or transitions

A computation may finish early. The tape then contains the final bit
throughout the remaining loop iterations. The predicate attached to a
state is a specification and need not itself be computable.
-/

noncomputable section
namespace Knowing.Fast
open Blocks
open scoped Classical

inductive Stage (A : Type)
  | done (answer : Bool)
  | next (state : A)

namespace Stage
variable {A B : Type}

def data [Code A] : Stage A → Bool × Word
  | done b => (false,put b)
  | next a => (true,put a)

instance [Code A] : Code (Stage A) where
  put c := put c.data
  inj := by
    intro a b eq
    have h : a.data = b.data := Code.inj eq
    cases a <;> cases b <;> simp [data,Code.inj.eq_iff] at * <;> exact h

instance : Nonempty (Stage A) := ⟨done false⟩

def holds (p : A → Prop) : Stage A → Prop
  | done b => b = true
  | next a => p a

def bind (u : Stage A) (f : A → Stage B) : Stage B :=
  match u with
  | done b => done b
  | next a => f a

theorem bind_ok {p : A → Prop} {q : B → Prop} {f : A → Stage B}
    (u : Stage A) (ok : ∀ a, (f a).holds q ↔ p a) :
    (u.bind f).holds q ↔ u.holds p := by
  cases u with
  | done b => rfl
  | next a => exact ok _

theorem size [Code A] (u : Stage A) {n : ℕ} (h : ∀ a : A, (put a).length ≤ n) :
    (put u).length ≤ duo 1 (n+1) := by
  change (put u.data).length ≤ _
  rw [pair_length]
  have eq (b : Bool) : (put b).length = 1 := rfl
  rw [eq]
  unfold duo
  change 6*1+3*u.data.2.length+1 ≤ _
  cases u with
  | done b => simp only [data,eq]; omega
  | next a => simp only [data]; have := h a; omega

end Stage

variable {I : Type} {e : I → Word} {A B : I → Type} [∀ i, Code (A i)] [∀ i, Code (B i)]
  {c : ∀ i, Stage (A i)} {b : I → Bool}

theorem E.next {x : ∀ i, A i} (h : E e x) : E e (fun i => Stage.next (x i)) :=
  (fixed true).pair h.write

theorem E.done (h : E e b) (A : I → Type) [∀ i, Code (A i)] :
    E e (fun i => Stage.done (A:=A i) (b i)) := (fixed false).pair h.write

theorem E.bind {g : ∀ i, A i → Stage (B i)} (h : E e c) (f : Point e g) :
    E e (fun i => (c i).bind (g i)) := by
  have tape : E e (fun i => (c i).data) := h
  let run := fun i => (c i).data.1 = true
  apply tape.fst.test.cases
  · have existsArg (i : Subtype run) : ∃ a, c i.val = Stage.next a := by
      have m := i.property
      unfold run at m
      cases q : c i.val with
      | done _ => simp [q,Stage.data] at m
      | next a => exact ⟨a,rfl⟩
    choose arg eq using existsArg
    have value : E (Fast.on e run) arg := by
      apply (tape.snd.on run).transport
      intro i
      rw [eq]
      rfl
    exact ((f.on run).eval value).congr fun i => by rw [eq]; rfl
  apply (h.on (fun i => ¬run i)).transport
  intro i
  have m := i.property
  unfold run at m
  cases q : c i.val with
  | done _ => rfl
  | next a => simp [q,Stage.data] at m

theorem E.holds {p : ∀ i, A i → Prop} (h : E e c)
    (f : Test (extra e A) (fun x => p x.1 x.2)) :
    Test e (fun i => (c i).holds (p i)) := by
  let g := fun i (a : A i) => Stage.done (A:=Bool) (decide (p i a))
  have z := h.bind (g:=g) (f.decide.done (fun _ => Bool))
  have bit : E e (fun i => decide ((c i).holds (p i))) := by
    have u : E e (fun i => ((c i).bind (g i)).data) := z
    apply u.snd.transport
    intro i
    cases c i with
    | done b =>
      change put b = put (decide (Stage.holds (p i) (Stage.done b)))
      apply congrArg (put : Bool → Word)
      apply Bool.eq_iff_iff.mpr
      rw [decide_eq_true_eq]
      rfl
    | next _ => rfl
  exact bit.test.iff (fun _ => by simp)


/-- One uniform machine transforms every state to the next. Its semantic
invariant and the bound on its tape are checked independently. -/
theorem decide_loop {T : I → ℕ → Type} [∀ i j, Code (T i j)] [∀ i j, Nonempty (T i j)]
    {n b : I → ℕ} (steps : E e n) {init : ∀ i, T i 0} (start : E e init)
    (goal : ∀ i j, T i j → Prop)
    (transition : ∃ f : ∀ x : Σ i, Fin (n i), T x.1 x.2.val → T x.1 (x.2.val+1),
      Point (indexed e n) f ∧ ∀ x u, goal x.1 (x.2.val+1) (f x u) ↔ goal x.1 x.2.val u)
    (last : Test (extra e (fun i => T i (n i))) (fun x => goal x.1 (n x.1) x.2))
    (size : Sized e b) (le : ∀ i j, j ≤ n i → ∀ a : T i j, (put a).length ≤ b i) :
    Test e (fun i => goal i 0 (init i)) := by
  obtain ⟨f,fast,ok⟩ := transition
  let z := fun i => Nat.rec (motive:=T i) (init i)
    (fun j u => if h : j < n i then f ⟨i,⟨j,h⟩⟩ u else Classical.arbitrary _)
  let v := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have eq (i : I) (j : ℕ) (lt : j < n i) :
      z i (j+1) = f ⟨i,⟨j,lt⟩⟩ (z i j) := by
    unfold z
    dsimp
    rw [dite_eq_left lt]
  have step : E (given (indexed e n) v) (fun x => z x.1 (x.2.val+1)) := by
    exact ((fast.more v).eval (state _ v)).congr fun x => (eq _ _ x.2.isLt).symm
  have endState := run z steps start step size (fun i j h => le i j h _)
  have check := last.pull (fun i => ⟨i,z i (n i)⟩) ((input e).pair endState).write
  apply check.iff
  intro i
  have preserve (j : ℕ) (hj : j ≤ n i) : goal i j (z i j) ↔ goal i 0 (init i) := by
    induction j with
    | zero => rfl
    | succ j ih =>
      rw [eq _ _ hj]
      exact (ok ⟨i,⟨j,hj⟩⟩ _).trans (ih (by omega))
  exact preserve _ le_rfl


theorem Test.branch {p : I → Prop} [DecidablePred p] (h : Test e p)
    {yes : ∀ i, p i → A i} {no : ∀ i, ¬p i → A i}
    (a : E (Fast.on e p) (fun x => yes x.val x.property))
    (b : E (Fast.on e (fun i => ¬p i)) (fun x => no x.val x.property)) :
    E e (fun i => if h : p i then yes i h else no i h) :=
  h.cases (a.congr fun x => (dite_eq_left x.property).symm)
    (b.congr fun x => (dite_eq_right x.property).symm)

end Knowing.Fast
