import Knowing.Index

/-!
# Iteration with a bound on the intermediate tapes

It suffices to supply code for one step on the reachable states.
On arbitrary bit strings we guard the state length at every step.
The cap applies to the initial state too.
-/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks

variable {I : Type} {e : I → Word} {n : I → ℕ}

def given (e : I → Word) {A : I → Type} [∀ i, Code (A i)] (a : ∀ i, A i) (i : I) :=
  paired (e i,put (a i))

theorem before (e : I → Word) {A : I → Type} [∀ i, Code (A i)] (a : ∀ i, A i) :
    E (given e a) e := ⟨_,leftP,fun _ => left_spec _ _⟩

theorem state (e : I → Word) {A : I → Type} [∀ i, Code (A i)] (a : ∀ i, A i) :
    E (given e a) a := ⟨_,rightP,fun _ => right_spec _ _⟩

theorem E.more {A B : I → Type} [∀ i, Code (A i)] [∀ i, Code (B i)]
    {a : ∀ i, A i} (h : E e a) (b : ∀ i, B i) : E (given e b) a :=
  h.pull id (before e b)

def cap (m : ℕ) (w : Word) := if w.length ≤ m then w else []

theorem capP {X Γ : Type} [Finite Γ] {s : X → List Γ} {m : X → ℕ} {v : X → Word}
    (hm : ComputableInPolyTime s unaryUnit m) (hv : ComputableInPolyTime s raw v) :
    ComputableInPolyTime s raw (fun x => cap (m x) (v x)) := by
  refine ((((hv.comp lengthP).prodMk hm).comp computableInPolyTime_le_unary).ite
    hv (constP [])).of_eq ?_
  intro x
  simp [cap]

theorem cap_le (m : ℕ) (w : Word) : (cap m w).length ≤ m := by
  unfold cap
  split <;> simp_all

def current (e : I → Word) (n : I → ℕ) (z : I → ℕ → Word) :=
  given (indexed e n) (fun x => z x.1 x.2.val)

theorem loop {z : I → ℕ → Word} (steps : E e n) (init : E e (fun i => z i 0))
    (step : E (current e n z) (fun x => z x.1 (x.2.val+1)))
    (p : Polynomial ℕ) (size : ∀ i j, j ≤ n i → (z i j).length ≤ p.eval (e i).length) :
    E e (fun i => z i (n i)) := by
  obtain ⟨N,hN,xN⟩ := steps.nat
  obtain ⟨f,hf,xf⟩ := init.raw
  obtain ⟨g,hg,xg⟩ := step.raw
  let start := fun w : Word => cap (p.eval w.length) (f w)
  let next := fun y : (Word × ℕ) × Word =>
    cap (p.eval y.1.1.length) (g (paired (paired (y.1.1,unary y.1.2),y.2)))
  have H₀ : ComputableInPolyTime raw raw start := capP (computableInPolyTime_evalPoly_unary raw p) hf
  have H₁ : ComputableInPolyTime (encodeProdList stage raw) raw next :=
    capP ((fstP.comp fstP).comp (computableInPolyTime_evalPoly_unary raw p))
      ((rawPair (fstP.comp stageP) sndP).comp hg)
  have H₂ : ∀ w j, j ≤ N w →
      (iterUnary next start w j).length ≤ p.eval w.length := by
    intro w j _
    cases j <;> exact cap_le _ _
  refine ⟨_,hN.iterate_unary H₀ H₁ p H₂,fun i => ?_⟩
  have works (j : ℕ) (hj : j ≤ n i) : iterUnary next start (e i) j = z i j := by
    induction j with
    | zero =>
      change cap _ (f (e i)) = _
      rw [xf,cap,ite_eq_left (size i 0 hj)]
    | succ j ih =>
      have eq : g (paired (paired (e i,unary j),z i j)) = z i (j+1) :=
        xg ⟨i,⟨j,hj⟩⟩
      rw [iterUnary,ih (by omega)]
      simp only [next,eq,cap,ite_eq_left (size i _ hj)]
  rw [xN]
  exact works _ le_rfl

theorem run {A : I → ℕ → Type} [∀ i j, Code (A i j)] (z : ∀ i j, A i j)
    (steps : E e n) (init : E e (fun i => z i 0))
    (step : E (given (indexed e n) (fun x => z x.1 x.2.val))
      (fun x => z x.1 (x.2.val+1)))
    {b : I → ℕ} (bound : Sized e b)
    (size : ∀ i j, j ≤ n i → (put (z i j)).length ≤ b i) :
    E e (fun i => z i (n i)) := by
  obtain ⟨p,hp⟩ := bound
  exact loop (z:=fun i j => put (z i j)) steps init.write step.write p
    (fun i j hj => (size i j hj).trans (hp i))

end Knowing.Fast
