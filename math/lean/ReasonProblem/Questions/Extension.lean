import ReasonProblem.Questions.Ink
import ReasonProblem.Questions.Boundary

/-! A second range of finite writings. Permit one already
described question to be used as a predicate letter. All number
quantification in the new descriptions is still explicit. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Extension
open Reading

structure Letter where
  meaning : Mode → Count → Prop
  stable : ∀ m i, m.wrap (meaning m i) → meaning m i

inductive Slot (z : Letter) where
  | fixed

instance slotView (m : Mode) (z : Letter) : Mode.View m (Slot z) :=
  ⟨fun _ => z.meaning m,fun _ => z.stable m⟩

def setting (z : Letter) : Option Empty → Slot z := fun _ => .fixed

/-- The same two marks serve for every choice of the letter. -/
structure Page (z : Letter) where
  ink : List Bool

abbrev Body := Form (Option Empty) (Option Empty)
def readPage (w : List Bool) : Body :=
  ((unpack w).bind (Ink.take closed.more closed.more)).getD .empty

def page (a : Body) := pack (Ink.put closed.more closed.more a)

theorem roundtrip (a : Body) : readPage (page a) = a := by
  rw [readPage,page,unpack_pack]
  change (Ink.take _ _ (Ink.put _ _ _)).getD _ = _
  rw [Ink.restored]
  rfl

/-- A malformed input or a binder over predicates gives the same
question as the explicit false formula. -/
def checked (a : Body) := if Ink.onlyNumbers a then a else .empty
theorem allowed (a : Body) : (checked a).numerical := by
  unfold checked
  split
  · exact (Ink.exact _).mp ‹_›
  exact trivial

variable {z : Letter} {V W : Type}

def body (w : Page z) := checked (readPage w.ink)

theorem written {a : Body} (h : a.numerical) : body (z := z) ⟨page a⟩ = a := by
  unfold body
  rw [roundtrip,checked,ite_eq_left ((Ink.exact _).mpr h)]

instance pageView (m : Mode) (z : Letter) : Mode.View m (Page z) :=
  ⟨fun w i => m.holds (body w) (bind absent i) (setting z),
    fun _ _ => m.stable _ _ _⟩

theorem denotes {a : Body} (h : a.numerical) (m : Mode) (i : Count) :
    m.atWord (⟨page a⟩ : Page z) i ↔ m.holds a (bind absent i) (setting z) := by
  change m.holds (body _) _ _ ↔ _
  rw [written h]

def insert : {V W : Type} → Form V W → (W → Page z) → Form V (Option Empty)
  | _,_,.empty,_ => .empty
  | _,_,.eq x y,_ => .eq x y
  | _,_,.test j x,d => (body (d j)).sub (fun _ => x) id
  | _,_,.both a b,d => .both (insert a d) (insert b d)
  | _,_,.either a b,d => .either (insert a d) (insert b d)
  | _,_,.give a b,d => .give (insert a d) (insert b d)
  | _,_,.all a,d => .all (insert a d)
  | _,_,.witness a,d => .witness (insert a d)
  | _,_,.every _,_ => .empty
  | _,_,.someQ _,_ => .empty

theorem simple (a : Form V W) (d : W → Page z) : (insert a d).numerical := by
  induction a with
  | empty | eq | every | someQ => exact trivial
  | test => exact Form.numerical_sub _ _ _ (allowed _)
  | both _ _ u v | either _ _ u v | give _ _ u v => exact ⟨u _,v _⟩
  | all _ u | witness _ u => exact u _

theorem applied (m : Mode) (a : Form V W) (r : V → Count) (d : W → Page z)
    (h : a.numerical) :
    m.holds (insert a d) r (setting z) ↔ m.holds a r d := by
  induction a with
  | empty | eq => exact Iff.rfl
  | test j x =>
    refine m.substitute (body (d j)) (σ := fun _ => x) (τ := id)
      (r := bind absent (x.read r)) (d := setting z) ?_ (fun _ => m.self _)
    intro i
    cases i with
    | none => rfl
    | some i => exact Empty.elim i
  | both _ _ u v => exact m.congr (and_congr (u r d h.1) (v r d h.2))
  | either _ _ u v => exact m.congr (or_congr (u r d h.1) (v r d h.2))
  | give _ _ u v => exact imp_congr (u r d h.1) (v r d h.2)
  | all _ u => exact forall_congr' fun _ => u _ d h
  | witness _ u => exact m.congr (exists_congr fun _ => u _ d h)
  | every | someQ => exact False.elim h

def form (a : Form (Option V) W) (r : V → Count) (d : W → Page z) :=
  (insert a d).sub (Form.parameters r) id

def compose (a : Form (Option V) W) (r : V → Count) (d : W → Page z) : Page z :=
  ⟨page (form a r d)⟩

theorem describes (m : Mode) (a : Form (Option V) W) (h : a.numerical)
    (r : V → Count) (d : W → Page z) : m.represents r d a (compose a r d) := by
  intro i
  apply (denotes (z := z) (a := form a r d)
    (Form.numerical_sub _ _ _ (simple a d)) m i).trans
  exact (m.substitute (insert a d) (τ := id) (Form.parameters_ok r i)
    (fun _ => m.self _)).trans (applied _ _ _ d h)

theorem adequate (m : Mode) (z : Letter) : m.Adequate (Page z) :=
  fun r d a h => ⟨_,describes m a h r d⟩

def literal (z : Letter) : Page z := ⟨page (.test none (.var none))⟩

theorem names (z : Letter) (m : Mode) (i : Count) :
    m.atWord (literal z) i ↔ z.meaning m i :=
  denotes (z := z) (a := .test none (.var none)) trivial m i

end Extension
end ReasonProblem.Questions
