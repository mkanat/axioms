import Knowing.ReadQuestion

/-! # Variable budget and the four types of clauses -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

abbrev Data (d : ℕ) := Fin d × Fin d
abbrev Chain (d : ℕ) := Digit × Fin (d+1)
abbrev Value (n : ℕ) := Fin (n+1) × Bool
abbrev Wire (d n : ℕ) :=
  Data d ⊕ Chain d ⊕ Addr d ⊕ (Addr d × Value n)
abbrev Bits (d : ℕ) := Triple (Data d) → Bool
abbrev Questions (d : ℕ) := Addr d → Word

variable {d n : ℕ}

def budget (d n : ℕ) := d^2 + 6*(d+1) + 6*d + 12*d*(n+1)

theorem count (d n : ℕ) : Fintype.card (Wire d n) = budget d n := by
  simp [Wire,Data,Chain,Digit,Addr,Value,budget]
  ring

def data (n : ℕ) (a : Data d) : Wire d n := .inl a
def step (n : ℕ) (a : Chain d) : Wire d n := .inr (.inl a)
def sel (n : ℕ) (a : Addr d) : Wire d n := .inr (.inr (.inl a))
def atom (a : Addr d) (b : Value n) : Wire d n := .inr (.inr (.inr (a,b)))

/-- A choice is read as three pairs of digits. -/
def address (c : Choice d) (i : Fin 3) : Data d := (c (i,false),c (i,true))

def picks (c : Choice d) := univ.image (address c)

def allowed (x : Bits d) (c : Choice d) :=
  ∀ p, x p = true → p.1 ∈ picks c → p.2.1 ∈ picks c → p.2.2 ∈ picks c → False

def forbid (n : ℕ) (p : Triple (Data d)) : Clause (Wire d n) :=
  ((data n p.1,false),(data n p.2.1,false),(data n p.2.2,false))

def store (n : ℕ) (x : Bits d) : CNF (Wire d n) :=
  (univ.filter (fun p => x p = true)).image (forbid n)

def forcePair (n : ℕ) (p : Fin 3 × Data d) : Clause (Wire d n) :=
  ((sel n ((p.1,false),p.2.1),false),(sel n ((p.1,true),p.2.2),false),
    (data n p.2,true))

def links (d n : ℕ) : CNF (Wire d n) := univ.image (forcePair n)

def transition (n : ℕ) (a : Addr d) : Clause (Wire d n) :=
  ((step n (a.1,a.2.castSucc),false),(step n (a.1,a.2.succ),true),(sel n a,true))

def paths (d n : ℕ) : CNF (Wire d n) :=
  (univ.image (fun g => it (step n (d:=d) (g,0)) true) ∪
    univ.image (fun g => it (step n (g,Fin.last d)) false)) ∪ univ.image (transition n)

/-- Inactive copies can set both polarities to true. When the selector
is true the two polarities must be consistent. -/
def lock (a : Addr d) (i : Fin (n+1)) : Clause (Wire d n) :=
  ((sel n a,false),(atom a (i,false),false),(atom a (i,true),false))

def cap (n : ℕ) (i : ℕ) : Fin (n+1) := ⟨min i n,Nat.lt_succ_of_le (min_le_right ..)⟩

def positive (n : ℕ) (a : Addr d) {k : ℕ} (l : ThreeSATLiteral k) : Lit (Wire d n) :=
  (atom a (cap n l.1.val,l.2),true)

def copy (n : ℕ) (a : Addr d) {k : ℕ} (c : ThreeSATClause k) : Clause (Wire d n) :=
  (positive n a c.1,positive n a c.2.1,positive n a c.2.2)

def guard (n : ℕ) (a : Addr d) (q : Word) : CNF (Wire d n) :=
  if Tape.formula.valid q then ∅ else {it (sel n a) false}

def localRows (n : ℕ) (a : Addr d) (q : Word) : CNF (Wire d n) :=
  (guard n a q ∪ univ.image (lock (n:=n) a)) ∪
    ((read q).clauses.map (copy n a)).toFinset

def board (n : ℕ) (q : Questions d) (x : Bits d) : CNF (Wire d n) :=
  ((paths d n ∪ links d n) ∪ store n x) ∪ univ.biUnion (fun a => localRows n a (q a))

end Knowing.SATBits
