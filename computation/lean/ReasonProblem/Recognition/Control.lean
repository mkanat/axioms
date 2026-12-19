import ReasonProblem.Recognition.Play
import ReasonProblem.Recognition.Recover

/-! Compute the next instruction, including all three continuations,
by ordinary numerical calculation. Its code contains no answer table. -/
namespace ReasonProblem.Recognition.Control
open ReasonSpace.Paper Completions Possibility FiniteRecord Description
noncomputable section
open Classical
variable {J X : Type} [Fintype J] [Primcodable X] {n : ℕ}

abbrev Addresses := ℕ × ℕ × ℕ
abbrev Instruction (n : ℕ) := Bool × Bool × Triple n × Addresses

def branch (u : Addresses) (b : Prop × Prop) :=
  if b.1 then (if b.2 then u.2.2 else u.1) else u.2.1

def numbers (r : Rule J X) (x : X) : Addresses :=
  (Encodable.encode (follow r True False x),Encodable.encode (follow r False True x),
    Encodable.encode (follow r True True x))

def plan (r : Rule J X) (w : X → Triple n) (x : X) : Instruction n :=
  (decide (r x = .inl true ∨ r x = .inl false),decide (r x = .inl true),w x,numbers r x)

variable (e : J ≃ Fin n) (a : J) (r : Rule J X)

def Correct (x : X) (z : Instruction n) :=
  match r x with
  | .inl b => z.1 = true ∧ z.2.1 = b
  | .inr (q,k) => z.1 = false ∧ describes e a z.2.2.1 q ∧
      ∀ s : Laws J, branch z.2.2.2 (answer s q) = Encodable.encode (k (answer s q))

theorem makes (p : Program r) (q : Question J) :
    ∃ f : X → Instruction n, Computable f ∧ ∀ x, Correct e a r x (f x) := by
  obtain ⟨w,h,g⟩ := (Description.questions e a).mp (question_ok p q)
  have b : Computable (numbers r) := (Computable.encode.comp p.left).pair
    ((Computable.encode.comp p.right).pair (Computable.encode.comp p.tie))
  have t := p.stops true
  have k := either t (p.stops false)
  refine ⟨plan r w,k.decide.pair (t.decide.pair (h.pair b)),fun x => ?_⟩
  unfold Correct
  cases z : r x with
  | inl j => cases j <;> simp [plan,z]
  | inr d =>
    obtain ⟨u,l⟩ := d
    refine ⟨by simp [plan,z],by simpa [plan,question,z] using g x,fun s => ?_⟩
    rcases s.total u.ok with d|d
    · by_cases m : s.r u.p u.y u.x <;> simp [plan,numbers,branch,follow,z,answer,d,m]
    by_cases m : s.r u.p u.x u.y <;> simp [plan,numbers,branch,follow,z,answer,d,m]

theorem unique {w : Triple n} {u v : Question J}
    (h : describes e a w u) (k : describes e a w v) : u = v := by
  cases u
  cases v
  obtain ⟨rfl,rfl,rfl⟩ := h
  obtain ⟨rfl,rfl,rfl⟩ := k
  rfl

end
end ReasonProblem.Recognition.Control
