import ReasonProblem.Logic.Structural

/-! A result for every finished instruction sequence, defined as a consequence
of two local equations. This theorem does not require an iterator. -/
namespace ReasonProof.Check
open ReasonProblem.Structural
universe u v w
variable {I : Type u} {X : Type v} {Y : Type w}
variable (stop : X) (push : I → X → X)

def form (S : X → Prop) (x : X) :=
  x = stop ∨ ∃ i p, x = push i p ∧ S p

theorem pos : Positive (form stop push) :=
  fun {_ _} sub _ h => h.elim Or.inl (fun ⟨i, p, e, a⟩ => .inr ⟨i, p, e, sub _ a⟩)

abbrev Written := Forced (form stop push)

theorem empty : Written stop push stop := closed (pos stop push) _ (.inl rfl)
theorem more (i : I) {p : X} (h : Written stop push p) : Written stop push (push i p) :=
  closed (pos stop push) _ (.inr ⟨i, p, rfl, h⟩)

variable (z : Y) (f : I → Y → Y)

def instruction (A : X × Y → Prop) (t : X × Y) :=
  (t.1 = stop ∧ t.2 = z) ∨ ∃ i p b, t.1 = push i p ∧ t.2 = f i b ∧ A (p, b)

theorem positive : Positive (instruction stop push z f) :=
  fun {_ _} sub _ h => h.elim Or.inl
    (fun ⟨i, p, b, u, v, k⟩ => .inr ⟨i, p, b, u, v, sub _ k⟩)

def Result (x : X) (y : Y) := Forced (instruction stop push z f) (x, y)

theorem done : Result stop push z f stop z :=
  closed (positive stop push z f) _ (.inl ⟨rfl, rfl⟩)

theorem use (i : I) {x : X} {y : Y} (p : Result stop push z f x y) :
    Result stop push z f (push i x) (f i y) :=
  closed (positive stop push z f) _ (.inr ⟨i, x, y, rfl, rfl, p⟩)

theorem total : ∀ x, Written stop push x → ∃ y, Result stop push z f x y := by
  refine invariant (pos stop push) (P := fun x => ∃ y, Result stop push z f x y) ?_
  rintro x (rfl|⟨i, p, rfl, b, h⟩)
  · exact ⟨z, done _ push z f⟩
  exact ⟨_, use stop push z f i h⟩

theorem verify (P : X → Y → Prop) (base : P stop z)
    (step : ∀ i x y, P x y → P (push i x) (f i y)) :
    ∀ x y, Result stop push z f x y → P x y := by
  have v : Below (Forced (instruction stop push z f)) (fun t => P t.1 t.2) := by
    refine invariant (positive stop push z f) ?_
    rintro ⟨_, _⟩ h
    change _ ∨ _ at h
    rcases h with ⟨a, b⟩|⟨i, x, y, a, b, c⟩
    · exact a.symm ▸ b.symm ▸ base
    exact a.symm ▸ b.symm ▸ step i x y c
  exact fun x y => v (x, y)

theorem no_unwritten (x : X) (y : Y) :
    Result stop push z f x y → Written stop push x :=
  verify stop push z f (fun a _ => Written stop push a)
    (empty _ _) (fun i _ _ => more _ _ i) x y

theorem agrees (g : X → Y) (hz : g stop = z)
    (hs : ∀ i x, g (push i x) = f i (g x)) :
    ∀ x y, Result stop push z f x y → g x = y :=
  verify stop push z f (fun x y => g x = y) hz
    (fun i x _ e => (hs i x).trans (congrArg (f i) e))

theorem unique (apart : ∀ i x, stop ≠ push i x)
    (split : ∀ i x j y, push i x = push j y → i = j ∧ x = y) :
    ∀ x y, Result stop push z f x y → ∀ b, Result stop push z f x b → b = y := by
  refine verify stop push z f (fun x y => ∀ b, Result stop push z f x b → b = y) ?_ ?_
  · intro b h
    exact ((forced_fits (positive stop push z f) _).mp h).elim And.right
      (fun ⟨i, p, _, e, _⟩ => (apart i p e).elim)
  intro i p y ih b h
  rcases (forced_fits (positive stop push z f) _).mp h with ⟨e, _⟩|⟨j, q, r, e, d, g⟩
  · exact (apart i p e.symm).elim
  obtain ⟨rfl, rfl⟩ := split i p j q e
  exact d.trans (congrArg (f i) (ih r g))

theorem result_iff (apart : ∀ i x, stop ≠ push i x)
    (split : ∀ i x j y, push i x = push j y → i = j ∧ x = y) (x : X) :
    Written stop push x ↔
      ∃ y, Result stop push z f x y ∧ ∀ b, Result stop push z f x b → b = y :=
  ⟨fun h =>
    let ⟨y, g⟩ := total stop push z f x h
    ⟨y, g, unique stop push z f apart split x y g⟩,
    fun ⟨y, g, _⟩ => no_unwritten stop push z f x y g⟩

end ReasonProof.Check
