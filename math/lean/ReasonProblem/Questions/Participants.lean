import ReasonProblem.Questions.Arguments
import ReasonProblem.Questions.Tests
import ReasonProblem.Questions.Independent
import ReasonProblem.Formation.Start

/-! Raw writings as lawful current participants. Read both inputs by
Similarity. The finite syntactic decision on the resulting marks is Ink.test.
This step uses the earlier space interpretation of lawful comparisons. -/
namespace ReasonProblem.Inscription.Second
open ReasonSpace Paper Current Questions Questions.Ink

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {g u : W I}
  {m : Mode} {p : Form Empty Empty}

def Reply (m : Mode) (s : Laws I) (a b c : I) (g u : W I) (v : Bool) :=
  ∃ x y, Read s a b c g [] x ∧ Read s a b c u [] y ∧ Ink.test m x y = v

def Given (m : Mode) (s : Laws I) (a b c : I) (p : Form Empty Empty) :=
  ∃ u, OnBoth a b u ∧ Reply m s a b c (weights (spell a b (statement p))) u true

variable (r : Start.Ready s a b c)

include r in
theorem total (m : Mode) (hg : OnBoth a b g) (hu : OnBoth a b u) :
    ∃! v, Reply m s a b c g u v := by
  obtain ⟨x,f,h⟩ := read_every s r.first r.second r.third hg
  obtain ⟨y,t,k⟩ := read_every s r.first r.second r.third hu
  refine ⟨_,⟨x,y,f,t,rfl⟩,?_⟩
  rintro _ ⟨z,w,p,q,rfl⟩
  rw [h z p,k w q]

include r in
theorem reads (m : Mode) (x y : List Bool) (answer : Bool) :
    Reply m s a b c (weights (spell a b x)) (weights (spell a b y)) answer ↔
      Ink.test m x y = answer := by
  constructor
  · rintro ⟨z,w,g,h,rfl⟩
    rw [(r.read x z).mp g,(r.read y w).mp h]
  exact fun h => ⟨_,_,(r.read x x).mpr rfl,(r.read y y).mpr rfl,h⟩

include r in
theorem present (d : Proof m .yes p) :
    Legal (spell a b (statement p)) ∧ Legal (spell a b (certificate d)) ∧
      Reply m s a b c (weights (spell a b (statement p)))
        (weights (spell a b (certificate d))) true :=
  ⟨r.write _,r.write _,(reads r m _ _ _).mpr (accepts d)⟩

include r in
theorem exactly (m : Mode) (p : Form Empty Empty) :
    Given m s a b c p ↔ Nonempty (Proof m .yes p) := by
  constructor
  · rintro ⟨u,h,e⟩
    obtain ⟨w,rfl⟩ := (precisely r.first).mp h
    exact (Ink.exact_range m p).mp ⟨_,(reads r m _ w _).mp e⟩
  rintro ⟨d⟩
  exact ⟨_,(precisely r.first).mpr ⟨_,rfl⟩,(present r d).2.2⟩

open Questions.Satisfaction

include r in
theorem separate (m : Mode) :
    ¬Given m s a b c conditional ∧ ¬Given m s a b c conditional.deny :=
  ⟨mt (exactly r _ _).mp (independent_conditional m).1,
   mt (exactly r _ _).mp (independent_conditional m).2⟩

def Answer (s : Laws I) (a b c : I) (u : W I) (v : Option Writing) :=
  ∃ x, Read s a b c u [] x ∧ Layout.assemble x = v

include r in
theorem decide (h : OnBoth a b u) :
    ∃! v, Answer s a b c u v := by
  obtain ⟨x,t,k⟩ := read_every s r.first r.second r.third h
  refine ⟨_,⟨x,t,rfl⟩,?_⟩
  rintro _ ⟨w,g,rfl⟩
  rw [k w g]

include r in
theorem outputs (h : OnBoth a b u) (w : Writing) :
    Answer s a b c u (some w) ↔
      ∃ p : Layout.Request, weights (spell a b p.marks) = u ∧ p.body.numerical ∧ p.result = w := by
  constructor
  · rintro ⟨x,e,f⟩
    obtain ⟨p,rfl,g,t⟩ := (Layout.exactly _ _).mp f
    obtain ⟨y,rfl⟩ := (precisely r.first).mp h
    exact ⟨p,congrArg (fun z => weights (spell a b z)) ((r.read _ _).mp e),g,t⟩
  rintro ⟨p,rfl,h,rfl⟩
  exact ⟨_,(r.read _ _).mpr rfl,Layout.receives p h⟩

def Made (s : Laws I) (a b c : I) (p : Layout.Request) :=
  Legal (spell a b p.marks) ∧
    ∃ w, Answer s a b c (weights (spell a b p.marks)) (some w) ∧
      Legal (spell a b w.val) ∧ (∀ z, Read s a b c (weights (spell a b w.val)) [] z ↔ z = w.val) ∧
      ∀ mode : Mode, mode.represents p.r.atRole p.d.atRole p.body w

include r in
theorem produced (p : Layout.Request) (h : p.body.numerical) : Made s a b c p :=
  ⟨r.write _,p.result,⟨_,(r.read _ _).mpr rfl,Layout.receives p h⟩,
    r.write _,r.read _,p.works h⟩

def Prepared (s : Laws I) (a b c : I) :=
  Start.Ready s a b c ∧
    (∀ u, OnBoth a b u → ∃! v, Answer s a b c u v) ∧
    (∀ p : Layout.Request, p.body.numerical → Made s a b c p) ∧
    (∀ m g u, OnBoth a b g → OnBoth a b u → ∃! v, Reply m s a b c g u v) ∧
    (∀ m p, Given m s a b c p ↔ Nonempty (Proof m .yes p)) ∧
    (∀ m, Given m s a b c (.every (.all shift.comprehension))) ∧
    (∀ m, ¬Given m s a b c conditional ∧ ¬Given m s a b c conditional.deny)

theorem ready (h : Start.Ready s a b c) : Prepared s a b c :=
  ⟨h,fun _ => decide h,produced h,fun m _ _ => total h m,exactly h,
    fun m => (exactly h _ _).mpr ⟨(shiftProof m).proof⟩,separate h⟩

theorem from_any (s : Laws I) :
    ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
      Extends s t ∧ Extends t u ∧ Extends u v ∧ Prepared v (some (some none)) (some none) none := by
  obtain ⟨t,u,v,x,y,z,h⟩ := Start.from_any s
  exact ⟨t,u,v,x,y,z,ready h⟩

end ReasonProblem.Inscription.Second
