import ReasonProblem.FiniteRecord.Preserve
import ReasonProblem.Possibility.Strategies

/-! An effective presentation of the existing adaptive strategies.
No bound on a run or on the size of the state is imposed. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical Completions Possibility Decision
noncomputable section
variable {J S : Type} [Fintype J] [Primcodable S]
    (r : Rule J S)

/-- Zeros merely fill unused fields of a halt instruction. -/
def fieldOf (v : Question J → W J) (x : S) : W J :=
  match r x with
  | .inl _ => 0
  | .inr (q,_) => v q

def follow (a b : Prop) (x : S) :=
  match r x with
  | .inl _ => x
  | .inr (_,k) => k (a,b)

structure Program (r : Rule J S) : Prop where
  stops : ∀ b, ComputablePred fun x => r x = .inl b
  subject : Computed (fieldOf r Question.p)
  first : Computed (fieldOf r Question.x)
  second : Computed (fieldOf r Question.y)
  left : Computable (follow r True False)
  right : Computable (follow r False True)
  tie : Computable (follow r True True)

def move (s : Laws J) (x : S) :=
  match r x with
  | .inl _ => x
  | .inr (q,k) => k (answer s q)

variable {r} {s : Laws J} {x : S} {b : Bool}

theorem Program.step (p : Program r) (h : Answerable s) : Computable (move r s) := by
  obtain ⟨G,c,e⟩ := h
  have l := (c _ (computed_difference p.subject p.first p.second)).not
  have k := (c _ (computed_difference p.subject p.second p.first)).not
  apply (choose l (choose k p.tie p.left) p.right).of_eq
  intro y
  cases a : r y with
  | inl b => simp [follow,move,a]
  | inr z =>
    obtain ⟨q,o⟩ := z
    have ok := q.ok
    have u : (¬ 0 < (difference q.p q.x q.y).val G) ↔ s.r q.p q.x q.y := by
      rw [e]
      simp [bits,ok,difference_val G ok.subject ok.first ok.second]
    have v : (¬ 0 < (difference q.p q.y q.x).val G) ↔ s.r q.p q.y q.x := by
      rw [e]
      simp [bits,ok.rev,difference_val G ok.subject ok.second ok.first]
    simp only [fieldOf,follow,move,a,u,v,answer]
    rcases s.total ok with j|j
    · by_cases m : s.r q.p q.y q.x <;> simp [j,m]
    by_cases m : s.r q.p q.x q.y <;> simp [j,m]

theorem repeated {X : Type} [Primcodable X] {f : S → S} {g : X → S} {n : X → ℕ}
    (cf : Computable f) (cg : Computable g) (cn : Computable n) :
    Computable fun x => f^[n x] (g x) := by
  have c : Computable₂ (fun _ : X => fun z : ℕ × S => f z.2) :=
    Computable₂.mk (cf.comp (Computable.snd.comp Computable.snd))
  apply (Computable.nat_rec cn cg c).of_eq
  intro x
  generalize n x = k
  induction k with
  | zero => rfl
  | succ k ih => rw [Function.iterate_succ_apply']; exact congrArg f ih

omit [Primcodable S] in
theorem execution : Returns answer r s x b ↔ ∃ n : ℕ, r ((move r s)^[n] x) = .inl b := by
  constructor
  · intro h
    induction h with
    | done e => exact ⟨0,e⟩
    | query e _ ih =>
      obtain ⟨n,z⟩ := ih
      refine ⟨n+1,?_⟩
      rw [Function.iterate_succ_apply]
      simpa only [move,e] using z
  rintro ⟨n,e⟩
  induction n generalizing x with
  | zero => exact .done e
  | succ n ih =>
    rw [Function.iterate_succ_apply] at e
    have k := ih e
    cases a : r x with
    | inl b => simpa only [move,a] using k
    | inr z =>
      obtain ⟨q,o⟩ := z
      exact .query a (by simpa only [move,a] using k)

theorem occurs {X : Type} [Primcodable X] {P : X → ℕ → Prop}
    (h : ComputablePred fun z : X × ℕ => P z.1 z.2) :
    REPred fun x => ∃ n, P x n := by
  let get (x : X) (n : ℕ) : Option Bool := if P x n then some true else none
  have m : Computable₂ get :=
    Computable₂.mk (choose h (Computable.const _) (Computable.const _))
  apply (Partrec.rfindOpt m).dom_re.of_eq
  intro x
  simp [Nat.rfindOpt_dom,get]

theorem Program.enumerable (p : Program r) (h : Answerable s)
    {X : Type} [Primcodable X] {start : X → S} (a : Computable start) (b : Bool) :
    REPred fun i => Returns answer r s (start i) b := by
  simp only [execution]
  exact occurs (pull (p.stops b) (repeated (p.step h) (a.comp Computable.fst) Computable.snd))

end
end ReasonProblem.FiniteRecord
