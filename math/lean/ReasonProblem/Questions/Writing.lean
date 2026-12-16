import ReasonProblem.Proofs.Negative
import ReasonProblem.Reading.Layout

/-! Predicate variables range over actual finite writings of one-place
questions. Having such a writing entails no operation for deciding it. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def marks (q : Reading.Formula (Option Empty)) :=
  Reading.pack (Reading.write Reading.closed.more q.2)

abbrev Writing := {w : List Bool // ∃ q, w = marks q}

def write (q : Reading.Formula (Option Empty)) : Writing := ⟨marks q,q,rfl⟩

def read (w : Writing) : Reading.Formula (Option Empty) :=
  ((Reading.unpack w.val).bind (Reading.read Reading.closed.more)).getD ⟨_,.empty⟩

theorem read_write (q : Reading.Formula (Option Empty)) : read (write q) = q := by
  change ((Reading.unpack (Reading.pack _)).bind _).getD _ = q
  rw [Reading.unpack_pack]
  change (Reading.read _ (Reading.write _ _)).getD _ = q
  rw [Reading.read_ok]
  rfl

theorem write_read (w : Writing) : write (read w) = w := by
  obtain ⟨q,h⟩ := w.property
  have e : w = write q := Subtype.ext h
  rw [e,read_write]

inductive Mode where
  | direct
  | translated

namespace Mode
variable {A B C : Prop}

def wrap : Mode → Prop → Prop
  | .direct,p => p
  | .translated,p => ¬¬p

def interprets (m : Mode) {V : Type} {t : Kind}
    (q : Claim Closed V t) (r : V → Count) : Prop :=
  match m with
  | .direct => Claim.trueAt noRoles r q
  | .translated => Numbering.Truth.Negative q r

def asks (m : Mode) (w : Writing) (i : Count) :=
  m.interprets (read w).2 (bind absent i)

variable (m : Mode)
theorem asks_write (q : Reading.Formula (Option Empty)) (i : Count) :
    m.asks (write q) i ↔ m.interprets q.2 (bind absent i) := by
  unfold asks
  rw [read_write]

theorem includeProof (a : A) : m.wrap A := by
  cases m
  · exact a
  exact fun k => k a

theorem reduce (x : m.wrap A) (f : A → m.wrap B) : m.wrap B := by
  cases m
  · exact f x
  exact fun k => x (fun h => f h k)

theorem map (f : A → B) (x : m.wrap A) : m.wrap B :=
  m.reduce x fun a => m.includeProof (f a)

theorem congr (h : A ↔ B) : m.wrap A ↔ m.wrap B := ⟨m.map h.mp,m.map h.mpr⟩

theorem refuted : ¬m.wrap False := by
  cases m
  · exact id
  exact fun h => h id

theorem distribute : m.wrap (A ∧ B) ↔ m.wrap A ∧ m.wrap B :=
  ⟨fun h => ⟨m.map And.left h,m.map And.right h⟩,
    fun h => m.reduce h.1 fun a => m.map (And.intro a) h.2⟩

theorem double : m.wrap (m.wrap A) ↔ m.wrap A :=
  ⟨fun h => m.reduce h id,m.includeProof⟩

theorem expression {V U : Type} {s : Kind} (q : Claim Closed V s)
    {r : V → Count} {d : U → Count} {f : V → Expr U}
    (eq : ∀ i, Expr.read d (f i) = r i) :
    m.interprets (q.sub f) d ↔ m.interprets q r := by
  cases m
  · exact Claim.truth_sub noRoles q eq
  change Numbering.Truth.Negative _ _ ↔ _
  unfold Numbering.Truth.Negative
  have e := ClassicalProof.sub_change f .empty q
  rw [Claim.sub] at e
  rw [← e]
  exact Claim.truth_sub noRoles _ eq

end Mode

end ReasonProblem.Questions
