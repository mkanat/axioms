import ReasonProblem.Foundations.Interpreter
import ReasonProblem.Foundations.Selection

/-! Use a single input convention for total instructions and searches.
The second convention works for a relation with many answers as well.
It selects an answer whenever one exists. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Quantity Script Selection Arity Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def frame (i u : Count) :=
  key (firstPart i) (key (secondPart i) (firstPart u))

def combine (r : Certificate) : Certificate :=
  let i := previous .num .num
  let u := last .num .num
  let f := couple (Build.left i) (couple (Build.right i) (Build.left u))
  ⟨fun i u => prior (r.tryAt (frame i u) (secondPart u)),
    previousNumber (r.program.after (f.withOther (Build.right u)))⟩

def candidates := combine interpreter

def seek (d : Certificate) (x : Count) := key (write d.program.code) x

theorem combine_iff (r : Certificate) (h₁ : r.Single)
    (d : Certificate) (x y : Count)
    (row : ∀ k, r.Reports (key (write d.program.code) (key x k)) (d.tryAt x k)) :
    (combine r).Reports (seek d x) y ↔ d.Reports x y := by
  constructor
  · rintro ⟨u,h⟩
    change prior (r.tryAt (frame (seek d x) u) (secondPart u)) = next y at h
    rw [frame,seek,firstPart_key,secondPart_key] at h
    let j := key (write d.program.code) (key x (firstPart u))
    rcases Arithmetic.split (r.tryAt j (secondPart u)) with a|⟨z,a⟩
    · exact (no_zero y (h.symm.trans ((congrArg prior a).trans prior_zero))).elim
    have b := h₁ j _ z (row (firstPart u)) ⟨_,a⟩
    exact ⟨_,b.trans (((congrArg prior a).trans (prior_next _)).symm.trans h)⟩
  rintro ⟨k,h⟩
  obtain ⟨v,g⟩ := row k
  refine ⟨key k v,?_⟩
  change prior (r.tryAt (frame (seek d x) (key k v)) (secondPart (key k v))) = next y
  rw [frame,seek,firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  exact (congrArg prior g).trans ((prior_next _).trans h)

theorem found_iff (d : Certificate) (x y : Count) :
    candidates.Reports (seek d x) y ↔ d.Reports x y := by
  let p := d.program.code
  have e (k : Count) : Describe.Execution.Appears (write p) (key x k) (d.tryAt x k) := by
    let v := Data.both (Data.num x) (Data.num k)
    obtain ⟨z,r,h⟩ := execution p v (x,k) ⟨_,_,⟨rfl⟩,⟨rfl⟩,⟨rfl⟩⟩
    have a : z = .num (d.tryAt x k) :=
      Eq.trans h.down (congrArg Data.num (d.program.ok (x,k)))
    exact Describe.Execution.complete (a ▸ r : Run p v (.num (d.tryAt x k)))
  apply combine_iff interpreter deterministic
  intro k
  apply (report_iff _ _).mpr
  rw [firstPart_key,secondPart_key]
  exact e k

def joined (r q : Certificate) : Certificate :=
  let i := previous .num .num
  let k := last .num .num
  let z := (Build.tail i).withOther k
  ⟨fun i k => if head i then r.tryAt (rest i) k else q.tryAt (rest i) k,
    conditional (firstAnswer.after i) (r.program.after z) (q.program.after z)⟩

def choices := joined candidates interpreter
def dispatcher := choices.earliestOnly
def task {s t : Kind} (p : Code s t) (x : Data s) := front false (source p x)
def searchFor (d : Certificate) (x : Count) := front true (seek d x)

theorem joined_iff (r q : Certificate) (b : Bool) (i y : Count) :
    (joined r q).Reports (front b i) y ↔ (if b then r else q).Reports i y := by
  apply exists_congr
  intro k
  change (if head (front b i) then r.tryAt (rest (front b i)) k
    else q.tryAt (rest (front b i)) k) = next y ↔ (if b then r else q).tryAt i k = next y
  rw [head_front,rest_front]
  cases b <;> rfl

theorem left_case (i y : Count) :
    choices.Reports (front false i) y ↔ interpreter.Reports i y :=
  joined_iff candidates interpreter false i y

theorem right_case (d : Certificate) (x y : Count) :
    choices.Reports (searchFor d x) y ↔ d.Reports x y :=
  (joined_iff candidates interpreter true (seek d x) y).trans (found_iff d x y)

theorem direct (i y : Count) :
    dispatcher.Reports (front false i) y ↔ interpreter.Reports i y :=
  (Certificate.same_when fun j k a b => deterministic i j k ((left_case i j).mp a)
    ((left_case i k).mp b)).trans (left_case i y)

theorem computed {s t : Kind} (p : Code s t) (x : Data s) (z : Count) :
    dispatcher.Reports (task p x) z ↔ z = data (run p x).1 :=
  (direct _ _).trans (all_kinds p x z)

theorem specified (d : Certificate) (x y : Count) (h : d.Single) :
    dispatcher.Reports (searchFor d x) y ↔ d.Reports x y :=
  (Certificate.same_when fun j k a b => h x j k ((right_case d x j).mp a)
    ((right_case d x k).mp b)).trans (right_case d x y)

theorem sound {d : Certificate} {x y : Count} (h : dispatcher.Reports (searchFor d x) y) :
    d.Reports x y := (right_case _ _ _).mp (Certificate.subset h)

theorem succeeds (d : Certificate) (x : Count) :
    (∃ y, dispatcher.Reports (searchFor d x) y) ↔ ∃ y, d.Reports x y :=
  ⟨fun ⟨_,h⟩ => ⟨_,sound h⟩,fun ⟨_,h⟩ => Certificate.domain ((right_case _ _ _).mpr h)⟩

end ReasonProblem.Simulate
