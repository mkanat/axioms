import ReasonProblem.Diagrams.NumbersAndTablesInTheModel

/-! Starting from a term, apply an expressible relation once for each tick. The
definition uses only induction and predicates in the model. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
def Closed (r : Word → Word → Prop) (a : Word) (i : Sign) :=
  Entry i blank a ∧ ∀ x v w, Entry i x v → r v w → Entry i (tick x) w

def Run (r : Word → Word → Prop) (a x v : Word) :=
  ∀ i, Closed r a i → Entry i x v

variable {C : Scope} {r : Word → Word → Prop} {i : Sign} {a x v w : Word}

theorem entryName {b : C.X → Sign} {p q : C.X → Word}
    (l : Letter C b) (t : Named C p) (k : Named C q) :
    Definable C (fun u => Entry (b u) (p u) (q u)) := l.read (t.pair k)

theorem closedName {b : C.X → Sign} {p : C.X → Word} (g : Link r)
    (t : Named C p) (k : Letter C b) : Definable C (fun u => Closed r (p u) (b u)) := by
  unfold Closed
  apply (entryName k (.given _) t).and
  apply Definable.allN
  apply Definable.allN
  apply Definable.allN
  have f := k.moreN.moreN.moreN
  have x := (Named.latest C).moreN.moreN
  have v := (Named.latest C.moreN).moreN
  have w := Named.latest C.moreN.moreN
  exact (entryName f x v).imp ((g v w).imp (entryName f (tickName x) w))

theorem runName (g : Link r) : Triple (Run r) := by
  intro C a x z f l t
  unfold Run
  apply Definable.allP
  exact (closedName g f.moreP (.latest _)).imp (entryName (.latest _) l.moreP t.moreP)

theorem linkRun (g : Link r) (a : Word) : Link (Run r a) :=
  fun x y => runName g (.given a) x y

theorem Run.here (r : Word → Word → Prop) (a : Word) : Run r a blank a :=
  fun _ k => k.1

theorem Run.more (k : Run r a x v) (h : r v w) : Run r a (tick x) w :=
  fun i t => t.2 _ _ _ (k i t) h
end

/-! Every entry of the least table is either the start or the result of one further
application to an earlier entry. This includes any terms beyond the ordinary
numerals. -/
section
variable [Cases] {r : Word → Word → Prop} {a x y v w : Word}

theorem Run.rule {p : Word → Word → Prop} (h : Run r a x y)
    (f : Link p) (l : p blank a) (k : ∀ i u t, p i u → r u t → p (tick i) t) : p x y := by
  obtain ⟨j,z⟩ := f.table
  exact (z _ _).mp (h j ⟨(z _ _).mpr l,fun i u t m n =>
    (z _ _).mpr (k i u t ((z _ _).mp m) n)⟩)

def Last (r : Word → Word → Prop) (a x y : Word) :=
  (Eqv x blank ∧ Eqv y a) ∨ ∃ i u, Eqv x (tick i) ∧ Run r a i u ∧ r u y

theorem lastName (g : Link r) (a : Word) : Link (Last r a) := by
  intro C x y l t
  unfold Last
  apply Definable.or Cases.em ((l.eq (.given _)).and (t.eq (.given _)))
  apply Definable.someN Cases.em
  apply Definable.someN Cases.em
  have i := (Named.latest C).moreN
  have u := Named.latest C.moreN
  exact (l.moreN.moreN.eq (tickName i)).and
    ((linkRun g a i u).and (g u t.moreN.moreN))

theorem Last.sufficient (g : Link r) (h : Last r a x y) : Run r a x y := by
  rcases h with ⟨l,t⟩|⟨i,u,e,k,v⟩
  · exact (Link.shift (linkRun g a) l t).mpr (.here _ _)
  exact (Link.shift (linkRun g a) e (.self _)).mpr (k.more v)

theorem Run.last (h : Run r a x y) (g : Link r) : Last r a x y :=
  h.rule (lastName g a) (.inl ⟨.self _,.self _⟩)
    fun i u _ k t => .inr ⟨i,u,.self _,k.sufficient g,t⟩

theorem Run.base (h : Run r a blank v) (g : Link r) : Eqv v a := by
  rcases h.last g with ⟨_,k⟩|⟨_,_,e,_⟩
  · exact k
  exact (Eqv.separate _ _ e.symm).elim

theorem Run.prev (h : Run r a (tick x) v) (g : Link r) : ∃ u, Run r a x u ∧ r u v := by
  rcases h.last g with ⟨e,_⟩|⟨_,u,e,l,t⟩
  · exact (Eqv.separate _ _ e).elim
  exact ⟨u,(Link.shift (linkRun g a) e.parts.2 (.self u)).mpr l,t⟩
end

/-! Iteration preserves totality and uniqueness on the internal numbers. The
induction formula quantifies over outputs and uses the same table throughout. -/
section
variable {r : Word → Word → Prop} {a x y : Word}

def Unique (r : Word → Prop) :=
  ∃ v, Number v ∧ r v ∧ ∀ u, r u → Eqv v u

def FunctionOn (r : Word → Word → Prop) :=
  ∀ x, Number x → Unique (r x)

theorem uniqueName [Cases] {C : Scope} {f : C.X → Word} (g : Link r) (m : Named C f) :
    Definable C (fun u => Unique (r (f u))) := by
  unfold Unique
  apply Definable.someN Cases.em
  have n := Named.latest C
  apply (numberName n).and
  apply (g m.moreN n).and
  apply Definable.allN
  exact (g m.moreN.moreN (.latest _)).imp (n.moreN.eq (.latest _))

theorem iteration [Cases] (g : Link r) (k : FunctionOn r) (h : Number a) : FunctionOn (Run r a) := by
  apply everyNumber (P := fun x => Unique (Run r a x))
  · exact uniqueName (linkRun g a) (.latest _)
  · exact ⟨a,h,.here _ _,fun _ l => (l.base g).symm⟩
  rintro i _ ⟨u,b,l,t⟩
  obtain ⟨v,c,p,q⟩ := k u b
  refine ⟨v,c,l.more p,fun w e => ?_⟩
  obtain ⟨j,m,n⟩ := e.prev g
  exact q w ((g.shift (t _ m) (.self _)).mpr n)

def step (x y : Word) := Eqv (tick x) y
def Add (a b : Word) := Run step a b
def Multiply (a b : Word) := Run (Add a) blank b

theorem stepName : Link step := fun n m => (tickName n).eq m
theorem addName : Triple Add := runName stepName
theorem addLink (a : Word) : Link (Add a) := linkRun stepName a

theorem sum [Cases] (t : Number a) : FunctionOn (Add a) :=
  iteration stepName (fun x h => ⟨tick x,h.step,.self _,fun _ u => u⟩) t

theorem product [Cases] (t : Number a) : FunctionOn (Multiply a) :=
  iteration (addLink a) (sum t) start
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
