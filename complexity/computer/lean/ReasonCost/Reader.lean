import ReasonComputation.Universal
import ReasonCost.Stack

/-! Sequential program reader. Each column has its own stream.
None delimits a field. The right field is stored backwards. -/
namespace ReasonCost
open ReasonComputation

abbrev Stream := List (Option Letter)
abbrev Columns := Slot → Stream

def field (w : Word) : Stream := w.map some ++ [none]

def streams : Book → Columns
  | [] => fun _ => []
  | p :: b => fun k => field (p.1 k) ++ field (p.2 k).reverse ++ streams b k

/-- Cross off a source letter for each test, retaining a failure. -/
def test : Stream → Word → Bool → Bool × Word × Stream
  | [], w, _ => (false,w,[])
  | none :: s, w, ok => (ok,w,s)
  | some _ :: s, [], _ => test s [] false
  | some a :: s, b :: w, ok => test s w (ok && decide (a = b))

def write : Stream → Word → Word × Stream
  | [], w => (w,[])
  | none :: s, w => (w,s)
  | some a :: s, w => write s (a :: w)

def column (s : Stream) (w : Word) : Bool × Word × Stream :=
  let (ok,r,s') := test s w true
  (ok,write s' r)

/-- One tally mark per page. Each recursive call consumes one mark.
A failed page discards the draft and restores the original row. -/
def scan : List Bool → Columns → Row → Option Row
  | [], _, _ => none
  | _ :: more, s, w =>
    let trial := fun k => column (s k) (w k)
    if ∀ k, (trial k).1 = true then some (fun k => (trial k).2.1)
    else scan more (fun k => (trial k).2.2) w

theorem test_field (a w : Word) (s : Stream) (ok : Bool) :
    test (field a ++ s) w ok = (ok && decide (a <+: w),rest a w,s) := by
  induction a generalizing w ok with
  | nil => simp [rest,field,test]
  | cons i a ih =>
    rw [show field (i :: a) ++ s = some i :: (field a ++ s) by simp [field]]
    cases w with
    | nil => simp [rest,test,ih]
    | cons j w => simp [rest,test,ih,List.cons_prefix_cons,Bool.and_assoc]

theorem write_field (a w : Word) (s : Stream) :
    write (field a ++ s) w = (a.reverse ++ w,s) := by
  induction a generalizing w with
  | nil => simp [field,write]
  | cons i a ih =>
    rw [show field (i :: a) ++ s = some i :: (field a ++ s) by simp [field]]
    simp [write,ih]

theorem step_column (p : Page) (b : Book) (w : Row) (k : Slot) :
    column (streams (p::b) k) (w k) =
      (decide (p.1 k <+: w k), copy p w k, streams b k) := by
  simp [streams,column,List.append_assoc,test_field,write_field,copy]

def tally (b : Book) := b.map fun _ => false

theorem scan_eq (b : Book) (w : Row) :
    scan (tally b) (streams b) w = next b w := by
  induction b with
  | nil => rfl
  | cons p b ih =>
    rw [show tally (p::b) = false :: tally b from rfl,scan,next]
    simp only [step_column,decide_eq_true_eq,ih,Fits]

def Finishes (b : Book) (x y : Row) :=
  Relation.ReflTransGen (fun u v => scan (tally b) (streams b) u = some v) x y ∧
    scan (tally b) (streams b) y = none

theorem reader_universal :
    ∃ c : Program, ∀ f : ℕ →. ℕ, Partrec f → ∃ p : ℕ, ∀ n : ℕ, ∀ w : Row,
      Finishes (compile c) (input c p n) w ↔ ∃ m ∈ f n, output c m = w := by
  simpa only [Finishes,scan_eq,Result] using ReasonComputation.universal

end ReasonCost
