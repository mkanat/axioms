import ReasonProblem.Freedom.Lower

/-! Count the finite reader in exactly the same comparison strategy
semantics used to state the unrestricted lower bound. Its invariant
in the proof supplies the Participation checks. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Classical Possibility Reader Completions Decision
noncomputable section
variable {J : Type} [Fintype J] {d : Triple J} {w : PairOf J} {u : Span}

abbrev Node (d : Triple J) := {w : PairOf J // ∃ u, Represents d w u}
abbrev State (d : Triple J) := Bool ⊕ ℕ × Node d

def more (a : Node d) (b : Bool) : Node d :=
  ⟨Read.keep a.1 b,by obtain ⟨u,h⟩ := a.property; exact ⟨_,h.keep _⟩⟩

def query (a : Node d) : Question J :=
  ⟨atom d.a,atom d.x,ReasonSpace.weights (middle a.val),by
    obtain ⟨_,h⟩ := a.property
    exact h.legal.2.2⟩

def go (n : ℕ) (a : Node d) (z : Prop × Prop) : State d :=
  let b := if z.1 then false else true
  match n with
  | 0 => .inl b
  | k+1 => .inr (k,more a b)

def reader (d : Triple J) : Rule J (State d)
  | .inl b => .inl b
  | .inr (n,a) => .inr (query a,go n a)

theorem counts_exactly (s : Laws J) (n : ℕ) (w : Node d) :
    Returns answer (reader d) s (.inr (n,w)) (digits d w.val s n) ∧
    Ends (reader d) s (.inr (n,w)) (n+1) := by
  induction n generalizing w with
  | zero => exact ⟨.query rfl (.done rfl),.ask rfl (.out rfl)⟩
  | succ n ih =>
    obtain ⟨a,b⟩ := ih (more w (ask d s (middle w.val)))
    exact ⟨.query rfl a,.ask rfl b⟩

def Upper (d : Triple J) (w : PairOf J) :=
  ∃ (S : Type) (rule : Rule J S) (start : ℕ → S), ∀ s n,
    Returns answer rule s (start n) (digits d w s n) ∧ Ends rule s (start n) (n+1)

theorem upper (g : Represents d w u) : Upper d w :=
  ⟨State d,reader d,fun n => .inr (n,⟨w,u,g⟩),fun s n => counts_exactly s n _⟩

end
end ReasonProblem.Freedom
