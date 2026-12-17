import ReasonProblem.Diagrams.FormulaNumbers

/-! A derivation under an assumption at every assignment of its free slots. We
can extend an assumption or discharge a temporary one without ever requiring an
arbitrary raw derivation to admit weakening. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Raw FiniteProof
def neg (p : Line) : Line := .imp p .absurd

def Consequence (c p : Line) := ∀ n v, Given (c.write n v) (p.write n v)
def Possible (c : Line) := ¬Consequence c .absurd
def Theorem (p : Line) := ∀ n v, ProofOf (p.write n v)

variable {c p q d : Line}
namespace Consequence

theorem self (p : Line) : Consequence p p := fun _ _ => Given.self _
theorem ofTheorem (h : Theorem p) : Consequence c p := fun n v => Given.known (h n v)

theorem pass (h : Consequence c p) (k : Consequence p q) : Consequence c q :=
  fun n v => (h n v).pass (k n v)
theorem mp (h : Consequence c (.imp p q)) (k : Consequence c p) : Consequence c q :=
  fun n v => (h n v).mp (k n v)
theorem pair (h : Consequence c p) (k : Consequence c q) : Consequence c (.and p q) :=
  fun n v => (h n v).pair (k n v)
theorem left (h : Consequence c (.and p q)) : Consequence c p := fun n v => (h n v).left
theorem right (h : Consequence c (.and p q)) : Consequence c q := fun n v => (h n v).right
theorem extra (h : Consequence c p) (q : Line) : Consequence (.and c q) p :=
  fun n v => (h n v).add _
theorem discharge (h : Consequence (.and c p) q) : Consequence c (.imp p q) :=
  fun n v => Given.discharge (h n v)
theorem dn (h : Consequence c (neg (neg p))) : Consequence c p :=
  fun n v => (h n v).dne
theorem contra (h : Consequence c p) (k : Consequence c (neg p)) :
    Consequence c .absurd := k.mp h
theorem deny (h : Consequence (.and c p) .absurd) : Consequence c (neg p) :=
  h.discharge
theorem both (p q : Line) : Consequence (.and p q) p := (self _).left

end Consequence

theorem Possible.keep (h : Possible c) (k : Consequence c p) : Possible (.and c p) :=
  fun f => h (k.contra f.deny)

theorem Possible.rejection (h : Possible c) (k : ¬Possible (.and c p)) :
    Possible (.and c (neg p)) :=
  fun d => k (h.keep d.deny.dn)

/-- Put the free sign letter at the diagonal input, and deny its answer. -/
def instanceOf (p : Unary) (x : Sign) : Line :=
  subF (place Empty.elim (.var x)) Empty.elim p

theorem instanceCode (p : Unary) (x : Sign) (n v : Sign → Sign) :
    (instanceOf p x).write n v = p.write (place Empty.elim (n x)) Empty.elim := by
  let f := place (Empty.elim : Empty → Sign) x
  have e (i) : (place Empty.elim (.var x : Word)) i = FiniteProof.atom (f i) := by
    rcases i with _|i
    · exact rfl
    exact i.elim
  unfold instanceOf
  rw [subF_eq e (fun _ => rfl)]
  exact writeRename (fun i => by cases i with
    | none => exact rfl
    | some i => exact i.elim) (fun i => i.elim) p

theorem instanceTop (p : Unary) : (instanceOf p tip).write id id = text p := by
  rw [instanceCode]
  apply onFormula (a := Ink.push Empty.elim) (v := Empty.elim)
  · rintro (_|i) _
    · exact rfl
    exact i.elim
  exact fun i => i.elim

theorem cannotDeny {p : Line} (h : ¬ProofOf (p.write id id)) : Possible (neg p) :=
  fun k => h (ProofOf.mp (ProofOf.dne (p.write id id)) (k id id))

def claimAt : Line :=
  .imp (.eq (.var tip) (.lit diagonalInput)) (instanceOf (question calculus) tip)

def initial := neg claimAt

theorem possibleStart : Possible initial := by
  apply Henkin.cannotDeny
  intro g
  change ProofOf (assertion diagonalInput ((instanceOf (question calculus) tip).write id id)) at g
  rw [instanceTop] at g
  exact unavailable g

end Henkin

end ReasonProblem.Diagrams.Reflection
