import ReasonProblem.Derivation.Clauses

/-! Apply every clause to a scheduled row. After any given length,
one further suitable length is obtained by a single pairing. -/
namespace ReasonProblem.Derivation.Rules
open Current Quantity Selection Script Instructions Arity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {Row : Type} {read : Count → Row} (r : Rules read)

def table := Attach.recOn zero (fun n d => r.add (read (firstPart n)) d d)

theorem start : r.table zero = zero := rfl
theorem step (n : Count) :
    r.table (next n) = r.add (read (firstPart n)) (r.table n) (r.table n) :=
  Attach.continue_at (P := fun _ => Count) _ _ _

def build : Makes .num r.table :=
  repeatFor (s := .num) (t := .num)
    (step := fun _ n d => r.add (read (firstPart n)) d d)
    (use .num) (value .num zero)
    (compute (firstProgram.after (index _ _)) (result _ _) r (result _ _))

def check : CheckedAt .num (fun x n => member x (r.table n)) :=
  inspect (previous _ _) (r.build.after (last _ _))

def Derived (x : Count) := ∃ n, member x (r.table n) = true

theorem stays {x i j : Count} (h : i ≤ₙ j) (e : member x (r.table i) = true) :
    member x (r.table j) = true := by
  obtain ⟨a,t⟩ := h
  rw [← t,Arithmetic.commute]
  apply Attach.every (fun a => member x (r.table (plus a i)) = true) e _ a
  intro a ih
  rw [Arithmetic.step_plus,r.step]
  exact keep _ _ _ _ ih

theorem least {p : Count → Prop} (h : ∀ u, r.closed u p) :
    ∀ x, r.Derived x → p x := by
  have t := Attach.every (fun n => Included (r.table n) p)
    (fun x e => (Bool.false_ne_true ((empty x).symm.trans e)).elim)
    (fun n k => by rw [r.step]; exact adds _ _ _ k (h _) k)
  exact fun x ⟨n,e⟩ => t n x e

def Room (u : Row) (s : Rules read) :=
  ∀ n, ∃ m z, n ≤ₙ m ∧ Included (s.add u (r.table m) z) r.Derived

theorem again {u : Row} (a : ∃ i, read i = u) : r.Room u r := by
  obtain ⟨i,rfl⟩ := a
  intro n
  refine ⟨key i n,r.table (key i n),(key_right _ _).le,fun x e => ⟨next (key i n),?_⟩⟩
  rwa [r.step,firstPart_key]

theorem enough {u : Row} {s : Rules read} (a : r.Room u s) :
    s.closed u r.Derived := by
  induction s with
  | record x =>
    obtain ⟨_,_,_,e⟩ := a zero
    exact e _ ((inserted _ _ _).mpr (.inl rfl))
  | require x s ih =>
    rintro ⟨i,e⟩
    apply ih
    intro n
    obtain ⟨m,z,h,t⟩ := a (plus i n)
    rw [add,ite_eq_left (r.stays ((le_sum _ _).chain h) e)] at t
    exact ⟨m,z,(le_sum_right _ _).chain h,t⟩
  | both s t ih ik =>
    constructor
    · apply ih
      intro n
      obtain ⟨m,z,h,e⟩ := a n
      exact ⟨m,z,h,fun _ g => e _ (keep _ _ t _ g)⟩
    apply ik
    intro n
    obtain ⟨m,z,h,e⟩ := a n
    exact ⟨m,s.add u (r.table m) z,h,e⟩

theorem closure (a : ∀ u, ∃ i, read i = u) (u : Row) : r.closed u r.Derived :=
  r.enough (r.again (a _))

theorem exact {x : Count} (a : ∀ u, ∃ i, read i = u) :
    r.Derived x ↔ ∀ p : Count → Prop, (∀ u, r.closed u p) → p x :=
  ⟨fun e _ h => r.least h x e,fun h => h r.Derived (r.closure a)⟩

end ReasonProblem.Derivation.Rules
