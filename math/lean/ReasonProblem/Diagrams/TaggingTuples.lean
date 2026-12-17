import ReasonProblem.Diagrams.TupleWitnesses

/-! Each component has a distinct tag. One predicate can name a tuple by
putting the graph of a point or the answers of a predicate in its component.
Tagging uses just the blank and bracketing. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Block
variable {I J : Type}

def code : {I : Type} → Block I → I → Sign
  | _,.nil,i => i.elim
  | _,.more _,none => tip
  | _,.more b,some i => fork tip (code b i)

theorem distinguish (b : Block I) : ∀ i j, b.code i = b.code j → i = j := by
  induction b with
  | nil => exact fun i => i.elim
  | more b ih =>
    rintro (_|i) (_|j) h
    · rfl
    · exact (Raw.apart _ _ h).elim
    · exact (Raw.apart _ _ h.symm).elim
    exact congrArg some (ih i j (Raw.parts h).2)

def nTag (s : Block I) (i : I) := fork tip (s.code i)
def pTag (s : Block I) (i : I) := fork (fork tip tip) (s.code i)

theorem nTagInj (s : Block I) {i j : I} (e : s.nTag i = s.nTag j) : i = j :=
  s.distinguish _ _ (Raw.parts e).2

theorem pTagInj (t : Block J) {i j : J} (e : t.pTag i = t.pTag j) : i = j :=
  t.distinguish _ _ (Raw.parts e).2

theorem disjoint (s : Block I) (t : Block J) (i : I) (j : J) : s.nTag i ≠ t.pTag j :=
  fun h => Raw.apart _ _ (Raw.parts h).1

variable {C : Scope}

theorem all (s : Block I) (p : C.X → I → Prop) (k : ∀ i, Definable C (fun u => p u i)) :
    Definable C (fun u => ∀ i, p u i) := by
  induction s with
  | nil =>
    exact ((Definable.bottom C).not).change (fun _ =>
      ⟨fun _ i => i.elim,fun _ => id⟩)
  | more s ih =>
    have a := ih (fun u i => p u (some i)) (fun i => k (some i))
    exact ((k none).and a).change (fun _ =>
      ⟨fun h i => by cases i with
        | none => exact h.1
        | some j => exact h.2 j,
      fun h => ⟨h none,fun i => h (some i)⟩⟩)

theorem someAt (em : Space.ClassicalCases) (s : Block I) (p : C.X → I → Prop)
    (k : ∀ i, Definable C (fun u => p u i)) : Definable C (fun u => ∃ i, p u i) := by
  have g := s.all (fun u i => ¬p u i) (fun i => (k i).not)
  exact g.not.change (fun _ => ⟨fun n => (em _).resolve_right fun h => n fun i v => h ⟨i,v⟩,
    fun ⟨i,t⟩ a => a i t⟩)

end Block

variable {I J : Type}

def Codes (s : Block I) (t : Block J) (r : Sign) (x : Values I J) :=
  (∀ i z, Has r (.pair (.lit (s.nTag i)) z) ↔ Eqv (x.n i) z) ∧
    ∀ j z, Has r (.pair (.lit (t.pTag j)) z) ↔ Has (x.p j) z

def Bits (s : Block I) (t : Block J) (x : Values I J) (w : Word) :=
  (∃ i, Eqv w (.pair (.lit (s.nTag i)) (x.n i))) ∨
    ∃ j z, Eqv w (.pair (.lit (t.pTag j)) z) ∧ Has (x.p j) z

end Henkin

end ReasonProblem.Diagrams.Reflection
