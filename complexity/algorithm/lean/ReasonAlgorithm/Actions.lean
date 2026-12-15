/-! Counting direct actions requires no geometry. -/
namespace ReasonAlgorithm

inductive Action where
  | read | impose | create
  deriving DecidableEq

inductive Run where
  | done
  | act (a : Action)
  | seq (p q : Run)
  | par (p q : Run)

namespace Run

def cost (price : Action → Nat) : Run → Nat
  | done => 0
  | act a => price a
  | seq p q | par p q => cost price p + cost price q

def count (a : Action) := cost (fun b => if a = b then 1 else 0)
def work := cost (fun _ => 1)

def depth : Run → Nat
  | done => 0
  | act _ => 1
  | seq p q => depth p + depth q
  | par p q => max (depth p) (depth q)

def peak (n : Nat) (p : Run) := n + count .create p

theorem depth_le (p : Run) : depth p ≤ work p := by
  induction p <;> simp_all only [work,depth,cost] <;> omega

/-- Pricing a run is a separate step after counting its three actions. -/
theorem weighted (p : Run) (price : Action → Nat) :
    cost price p = price .read * count .read p + price .impose * count .impose p +
      price .create * count .create p := by
  induction p with
  | done => simp [cost,count]
  | act a => cases a <;> simp [cost,count]
  | seq _ _ ih jh | par _ _ ih jh =>
    simp only [cost,count,Nat.mul_add] at *
    omega

theorem total (p : Run) : work p =
    count .read p + count .impose p + count .create p := by
  induction p with
  | done => rfl
  | act a => cases a <;> rfl
  | seq _ _ ih jh | par _ _ ih jh =>
    simp only [work,count,cost] at *
    omega

/-- One instance per member of the given group. The list is an
enumeration in the proof, with no priority among members. -/
def one (b : Bool) := seq (act .read) (if b then act .create else done)
def family : List Bool → Run
  | [] => done
  | b :: bs => par (one b) (family bs)

theorem family_cost (bs : List Bool) (price : Action → Nat) :
    cost price (family bs) = bs.length * price .read + bs.count true * price .create := by
  induction bs with
  | nil => simp [family,cost]
  | cons b bs ih =>
    cases b <;> simp [family,one,cost,ih,Nat.add_mul] <;> omega

theorem family_depth (bs : List Bool) : depth (family bs) =
    if true ∈ bs then 2 else if bs = [] then 0 else 1 := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    cases b <;> by_cases h : true ∈ bs <;> by_cases g : bs = [] <;> simp [family,depth,one,ih,h,g]

theorem family_peak (bs : List Bool) :
    peak (bs.length+2) (family bs) = bs.length+2+bs.count true := by
  simp [peak,count,family_cost]

/-- The short-circuiting test on a triangle. -/
def triangle (a b c : Bool) :=
  seq (act .read) (if a then done else
    seq (act .read) (if b then done else one (!c)))

theorem triangle_cost (a b c : Bool) :
    count .read (triangle a b c) = 1 + (if a then 0 else 1) + (if a || b then 0 else 1) ∧
    count .create (triangle a b c) = (if a || b || c then 0 else 1) := by
  cases a <;> cases b <;> cases c <;> decide

end Run
end ReasonAlgorithm
