import ReasonProblem.Continuum.Request
import ReasonProblem.Approximation.Write

/-! For fixed inverse slope and intercept, compile (q-b) times the
inverse slope into an address. Inputs and constants are numerals. -/
namespace ReasonProblem.Continuum.Request
open Current CollectionOrderSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def diff (q b : Request) : Request :=
  ⟨side q b,side b q,Ratio.productTail q.tail b.tail⟩

def product (q r : Request) : Request :=
  ⟨q.credit *ₙ r.credit +ₙ q.debit *ₙ r.debit,
    q.credit *ₙ r.debit +ₙ q.debit *ₙ r.credit,Ratio.productTail q.tail r.tail⟩

def transform (r b q : Request) := product (diff q b) r

abbrev Three := Kind.both .num Measure.Two

def input (x : Value Three) : Request := ⟨x.1,x.2.1,x.2.2⟩

structure Written (q : Value Three → Request) where
  credit : Makes Three (fun x => (q x).credit)
  debit : Makes Three (fun x => (q x).debit)
  tail : Makes Three (fun x => (q x).tail)

def readInput : Written input :=
  ⟨previous _ _,(previous _ _).after (last _ _),(last _ _).after (last _ _)⟩

def written (r : Request) : Written (fun _ => r) :=
  ⟨value _ _,value _ _,value _ _⟩

variable {q r : Value Three → Request}

def subtract (p : Written q) (s : Written r) : Written (fun x => diff (q x) (r x)) :=
  ⟨add (multiply p.credit (more s.tail)) (multiply s.debit (more p.tail)),
    add (multiply s.credit (more p.tail)) (multiply p.debit (more s.tail)),
    Measure.scale s.tail p.tail⟩

def mult (p : Written q) (s : Written r) : Written (fun x => product (q x) (r x)) :=
  ⟨add (multiply p.credit s.credit) (multiply p.debit s.debit),
    add (multiply p.credit s.debit) (multiply p.debit s.credit),
    Measure.scale s.tail p.tail⟩

def compile (r b : Request) :
    Makes Three (fun x => (transform r b (input x)).address) :=
  let w := mult (subtract readInput (written b)) (written r)
  issue w.credit w.debit w.tail

end ReasonProblem.Continuum.Request
