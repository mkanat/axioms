import ReasonProblem.Questions.Ink

/-! The parameters for comprehension are two finite lists of writings.
Read the roles and their values together. There is no operation that
asks an arbitrary function which information to insert. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Layout
open Reading ReasonSpace Term

inductive Entries (A : Type) : Type → Type 1 where
  | nil : Entries A Empty
  | add (value : A) (rest : Entries A V) : Entries A (Option V)

variable {A V W : Type}

def Entries.atRole : {V : Type} → Entries A V → V → A
  | _,.nil => Empty.elim
  | _,.add v w => bind w.atRole v

def Entries.scope : {V : Type} → Entries A V → Scope V
  | _,.nil => closed
  | _,.add _ w => w.scope.more

structure Print (A : Type) where
  put : A → Tree
  take : Tree → Option A
  roundtrip : ∀ a, take (put a) = some a

namespace Print

def row (p : Print A) : {V : Type} → Entries A V → Tree
  | _,.nil => point false
  | _,.add x w => joint (p.put x) (p.row w)

def readRow (p : Print A) : Tree → Option ((V : Type) × Entries A V)
  | .point false => some ⟨_,.nil⟩
  | .point true => none
  | .joint t u =>
      match p.take t,p.readRow u with
      | some x,some ⟨_,w⟩ => some ⟨_,.add x w⟩
      | _,_ => none

theorem readRow_ok (p : Print A) (xs : Entries A V) :
    p.readRow (p.row xs) = some ⟨V,xs⟩ := by
  induction xs with
  | nil => rfl
  | add x w ih => rw [row,readRow,p.roundtrip,ih]

end Print

def numbers : Print Count :=
  ⟨fun x => writeExpr closed (Describe.numeral x),
    fun t => (readExpr closed t).map (fun e => e.read absent),by
      intro x
      rw [expr_ok]
      exact congrArg some (Describe.numeral_at x)⟩

def questions : Print Writing :=
  ⟨fun w => Reading.write closed.more (Questions.read w).2,
    fun t => (Reading.read closed.more t).map Questions.write,by
      intro w
      rw [read_ok]
      exact congrArg some (write_read w)⟩

structure Request where
  V : Type
  W : Type
  r : Entries Count V
  d : Entries Writing W
  body : Form (Option V) W

def Request.inscribe (p : Request) : Tree :=
  joint (numbers.row p.r) (joint (questions.row p.d)
    (Ink.put p.r.scope.more p.d.scope p.body))

def parse : Tree → Option Request
  | .joint t (.joint u v) => do
      let ⟨_,r⟩ ← numbers.readRow t
      let ⟨_,d⟩ ← questions.readRow u
      return ⟨_,_,r,d,← Ink.take r.scope.more d.scope v⟩
  | .point _ | .joint _ (.point _) => none

theorem restored (p : Request) : parse p.inscribe = some p := by
  rw [Request.inscribe,parse,Print.readRow_ok,Print.readRow_ok]
  change (do return Request.mk _ _ p.r p.d (← Ink.take p.r.scope.more p.d.scope (Ink.put p.r.scope.more p.d.scope p.body))) = _
  rw [Ink.restored]
  rfl

def Request.result (p : Request) : Writing := p.body.compile p.r.atRole p.d.atRole

theorem Request.works (p : Request) (h : p.body.numerical) (m : Mode) :
    m.represents p.r.atRole p.d.atRole p.body p.result :=
  m.compiled _ _ _ h

def Request.marks (p : Request) := pack p.inscribe

/-- Accept the prescribed layout only. In particular a general arithmetic
expression denoting a parameter must first be written as a numeral. -/
def same : List Bool → List Bool → Bool
  | [],[] => true
  | true::w,true::u | false::w,false::u => same w u
  | [],_::_ | _::_,[] | true::_,false::_ | false::_,true::_ => false

theorem identical (x : List Bool) : same x x = true := by
  induction x with
  | nil => rfl
  | cons i w h => cases i <;> exact h

theorem agrees {x y : List Bool} (h : same x y = true) : x = y := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => rfl
    | cons => exact (Bool.false_ne_true h).elim
  | cons i w ih =>
    cases y with
    | nil => cases i <;> exact (Bool.false_ne_true h).elim
    | cons j u =>
      cases i <;> cases j <;>
        first | exact congrArg (List.cons _) (ih (y := u) h) | exact (Bool.false_ne_true h).elim

def assemble (x : List Bool) : Option Writing :=
  match (unpack x).bind parse with
  | none => none
  | some p => if same x p.marks && Ink.onlyNumbers p.body then some p.result else none

theorem receives (p : Request) (h : p.body.numerical) : assemble p.marks = some p.result := by
  have e : (unpack p.marks).bind parse = some p := by
    rw [Request.marks,unpack_pack]
    exact restored p
  unfold assemble
  rw [e]
  change (if same p.marks p.marks && Ink.onlyNumbers p.body then _ else _) = _
  rw [identical,(Ink.exact _).mpr h]
  rfl

theorem exactly (x : List Bool) (w : Writing) :
    assemble x = some w ↔ ∃ p, x = Request.marks p ∧ p.body.numerical ∧ p.result = w := by
  constructor
  · intro h
    unfold assemble at h
    cases e : (unpack x).bind parse with
    | none =>
      rw [e] at h
      exact (Bool.false_ne_true (congrArg Option.isSome h)).elim
    | some p =>
      rw [e] at h
      change (if same x p.marks && Ink.onlyNumbers p.body then _ else _) = _ at h
      split at h
      · have a := (Quantity.both_iff _ _).mp ‹_›
        exact ⟨p,agrees a.1,(Ink.exact _).mp a.2,Option.some.inj h⟩
      exact (Bool.false_ne_true (congrArg Option.isSome h)).elim
  rintro ⟨p,rfl,h,rfl⟩
  exact receives p h

theorem completed (p : Request) (h : p.body.numerical) :
    ∃ w, assemble p.marks = some w ∧ ∀ m : Mode, m.represents p.r.atRole p.d.atRole p.body w :=
  ⟨_,receives p h,p.works h⟩

theorem rejects (p : Request) (h : ¬p.body.numerical) : assemble p.marks = none := by
  have e : (unpack p.marks).bind parse = some p := by
    rw [Request.marks,unpack_pack]
    exact restored p
  unfold assemble
  rw [e]
  change (if same p.marks p.marks && Ink.onlyNumbers p.body then _ else _) = _
  exact ite_eq_right (fun g => h ((Ink.exact _).mp ((Quantity.both_iff _ _).mp g).2))

end Layout
end ReasonProblem.Questions
