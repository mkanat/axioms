import ReasonProblem.Translation.Single
import ReasonProblem.Foundations.Open
import ReasonProblem.Formation.Start
import ReasonProblem.Reading.Extract

/-! From accepted proof marks and an opaque numeral to the legal
answer read off the final stack. Parsing and extraction are the finite
syntactic transformations verified in Reading and Classical. -/
namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Script Written Reading Inscription

variable {I : Type} [Fintype I] {s : Laws I} {a b c : I} {m : Device}
  {k : Kind} {p : Binary k} {u : W I}

def Solves (m : Device) (s : Laws I) (a b c : I) (p : Binary k) (f : Code .num .num) :=
  ∀ x, OpenNumber s a b c (weights (useAt a b x)) (some x) ∧
    (∃ d, m.Stops s a b c (Simulate.task f (.num x)) d) ∧
    (∀ d, m.Stops s a b c (Simulate.task f (.num x)) d →
      ∃ y, Legal (useAt a b y) ∧ Claim.trueAt noRoles (bind (bind absent x) y) p ∧
        ∀ n, Stack.Reads s a b c (d .third) n ↔ n = y)

theorem delivers (h : m.Accurate) (r : Start.Ready s a b c) {f : Code .num .num}
    (good : ∀ x, Claim.trueAt noRoles (bind (bind absent x) (InputOutput.calculate f x)) p) :
    Solves m s a b c p f := by
  intro x
  obtain ⟨domain,final⟩ := h s a b c r.first r.second r.third (Simulate.task f (.num x))
  have e (y : Count) : Simulate.dispatcher.Reports (Simulate.task f (.num x)) y ↔
      y = eval f x := (Simulate.direct _ _).trans (Simulate.numerical f x y)
  refine ⟨(opened s r.first r.second r.third (between a b x) _).mpr rfl,
    domain.mpr ⟨_,(e _).mpr rfl⟩,fun d t => ?_⟩
  obtain ⟨y,g,u⟩ := final d t
  have b := ((e y).mp g).trans (InputOutput.computes f x).symm
  exact ⟨_,r.numeral _,good x,fun n => (u n).trans
    ⟨fun j => j.trans b,fun j => j.trans b.symm⟩⟩

def Delivers (m : Device) (s : Laws I) (a b c : I) (p : Binary k)
    (decode : List Bool → Option (Code .num .num)) (u : W I) :=
  ∃ w, Read s a b c u [] w ∧ ∃ f, decode w = some f ∧ Solves m s a b c p f

theorem from_direct (h : m.Accurate) (r : Start.Ready s a b c) (g : OnBoth a b u)
    (p : Binary k) :
    Reports s a b c (weights (goal (.all (.witness p)) a b)) u true ↔
      Delivers m s a b c p (Reading.extract p) u := by
  obtain ⟨w,rfl⟩ := (precisely r.first).mp g
  rw [examines s _ r.first r.second r.third,← accepts_exactly]
  constructor
  · intro a
    obtain ⟨f,e⟩ := Option.isSome_iff_exists.mp a
    exact ⟨w,(r.read w w).mpr rfl,f,e,
      delivers h r (fun x => Reading.works e x (run f (.num x)).2)⟩
  rintro ⟨v,t,f,e,_⟩
  cases (r.read _ _).mp t
  exact Option.isSome_iff_exists.mpr ⟨f,e⟩

open ClassicalProof

theorem from_classical (h : m.Accurate) (r : Start.Ready s a b c)
    (q : Positive p) :
    SourceReply s (.all (.witness p)) a b c u true ↔
      Delivers m s a b c p (Parse.compile q) u := by
  constructor
  · rintro ⟨w,t,k⟩
    obtain ⟨f,e⟩ := Option.isSome_iff_exists.mp ((Parse.exactly q w).trans k)
    exact ⟨w,t,f,e,delivers h r (fun x => Parse.works q e x (run f (.num x)).2)⟩
  rintro ⟨w,t,f,e,_⟩
  exact ⟨_,t,(Parse.exactly q w).symm.trans (Option.isSome_iff_exists.mpr ⟨f,e⟩)⟩

end ReasonProblem.Implementation

namespace ReasonProblem.Implementation
open ReasonSpace Paper Current Script Written Reading Inscription ClassicalProof

variable {I : Type} [Fintype I]

def half : Binary (.choice .unit .unit) := Examples.half
def halfDecision : Positive half := .simple (.either (.eq _ _) (.eq _ _))

def halving (m : Device) (s : Laws I) (a b c : I) :=
  (∃ t : Term I, Legal t ∧ OnBoth a b (weights t) ∧
    Delivers m s a b c half (Reading.extract half) (weights t)) ∧
  (∃ t : Term I, Legal t ∧ OnBoth a b (weights t) ∧
    Delivers m s a b c half (Parse.compile halfDecision) (weights t))

theorem both (m : Device) (h : m.Accurate) {I : Type} [Fintype I] {s : Laws I}
    {a b c : I} (r : Start.Ready s a b c) : halving m s a b c := by
  have b₁ := Examples.halfProof
  have b₂ := PA.ofBook b₁
  let w := pack (record closed b₁.discharge)
  let z := pack (Parse.book closed b₂)
  have hw : OnBoth a b (weights (spell a b w)) := (precisely r.first).mpr ⟨_,rfl⟩
  have hz : OnBoth a b (weights (spell a b z)) := (precisely r.first).mpr ⟨_,rfl⟩
  refine ⟨⟨_,r.write w,hw,(from_direct h r hw half).mp
    (present_proof s _ r.first r.second r.third b₁).2.2⟩,
    ⟨_,r.write z,hz,(from_classical h r halfDecision).mp ?_⟩⟩
  refine ⟨_,(r.read z z).mpr rfl,Option.isSome_iff_exists.mpr ⟨b₂,?_⟩⟩
  exact Parse.restored b₂

theorem from_any_universe : ∃ m : Device, m.Accurate ∧ ∀ {I : Type} [Fintype I] (s : Laws I),
    ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
    Extends s t ∧ Extends t u ∧ Extends u v ∧ Start.Ready v (some (some none)) (some none) none ∧
      halving m v (some (some none)) (some none) none := by
  obtain ⟨m,h⟩ := single
  refine ⟨m,h,?_⟩
  intro I inst s
  obtain ⟨t,u,v,x,y,z,r⟩ := Start.from_any s
  exact ⟨t,u,v,x,y,z,r,both m h r⟩

end ReasonProblem.Implementation
