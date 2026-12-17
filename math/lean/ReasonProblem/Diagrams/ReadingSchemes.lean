import ReasonProblem.Diagrams.EveryDeduction

/-! A scheme starts from a matrix and then binds the remaining parameters. The
reader accepts any finite number of binders. Each step increases the context
for reading the matrix. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof.SetLanguage

abbrev Scheme := {V : Type} → Formula V → Prop
abbrev InstanceReader := (V : Type) → Block V → Sign → Option (Formula V)

def Exact (read : InstanceReader) (S : Scheme) :=
  ∀ {V} (s : Block V) (p : Formula V), (∃ u, read V s u = some p) ↔ S p

def close (read : InstanceReader) : InstanceReader
  | V,s,fork tip t => read V s t
  | _,s,fork (fork tip tip) t => (close read _ (.more s) t).map Formula.all
  | _,_,_ => none

def sep : InstanceReader := fun _ s u => (parse (.more s) u).map FiniteProof.SetLanguage.separation
def rep : InstanceReader := fun _ s u => (parse (.more (.more s)) u).map FiniteProof.SetLanguage.replacement

def Middle {V : Type} (p : Formula V) := ∃ q, p = .or q (deny q)
def casesReader : InstanceReader := fun _ s u => (parse s u).map (fun q => .or q (deny q))

theorem mapped {A B : Type 1} {v : Option A} {f : A → B} {y : B} (k : v.map f = some y) :
    ∃ x, v = some x ∧ y = f x := by
  cases v with
  | none => exact (Bool.false_ne_true (congrArg Option.isSome k)).elim
  | some x => exact ⟨x,rfl,(Option.some.inj (show some (f x) = some y from k)).symm⟩

theorem sepExact : Exact sep (@Sep) := by
  intro V s p
  refine ⟨fun ⟨u,h⟩ => ?_,?_⟩
  · obtain ⟨q,_,e⟩ := mapped h
    exact ⟨q,e⟩
  rintro ⟨q,rfl⟩
  exact ⟨_,congrArg (Option.map FiniteProof.SetLanguage.separation) (parsed (.more s) q)⟩

theorem repExact : Exact rep (@Rep) := by
  intro V s p
  refine ⟨fun ⟨u,h⟩ => ?_,?_⟩
  · obtain ⟨q,_,e⟩ := mapped h
    exact ⟨q,e⟩
  rintro ⟨q,rfl⟩
  exact ⟨_,congrArg (Option.map FiniteProof.SetLanguage.replacement) (parsed (.more (.more s)) q)⟩

theorem middleExact : Exact casesReader (@Middle) := by
  intro V s p
  refine ⟨fun ⟨u,h⟩ => ?_,?_⟩
  · obtain ⟨q,_,e⟩ := mapped h
    exact ⟨q,e⟩
  rintro ⟨q,rfl⟩
  exact ⟨_,congrArg (Option.map (fun v => Formula.or v (deny v))) (parsed s q)⟩

variable {r : InstanceReader} {S : Scheme} {V : Type}

theorem noValue {A : Type 1} {p : A} (e : none = some p) : False :=
  Bool.false_ne_true (congrArg Option.isSome e)

theorem recognized (h : Exact r (@S)) {s : Block V} {p : Formula V} {t : Sign}
    (k : close r _ s t = some p) : Closure (@S) p := by
  induction t generalizing V with
  | tip => exact (noValue k).elim
  | fork a t _ l =>
    cases a with
    | tip => exact .start ((h s p).mp ⟨t,k⟩)
    | fork u v =>
      cases u with
      | fork => exact (noValue k).elim
      | tip =>
        cases v with
        | fork => exact (noValue k).elim
        | tip =>
          obtain ⟨q,e,rfl⟩ := mapped
            (show (close r _ (.more s) t).map Formula.all = some p from k)
          exact .bind (l e)

theorem allInstances (h : Exact r (@S)) : Exact (close r) (@Closure (@S)) := by
  intro V s p
  refine ⟨fun ⟨_,e⟩ => recognized h e,?_⟩
  intro k
  induction k with
  | start g =>
    obtain ⟨i,e⟩ := (h s _).mpr g
    exact ⟨fork tip i,e⟩
  | bind _ l =>
    obtain ⟨i,e⟩ := l (.more s)
    exact ⟨fork (fork tip tip) i,congrArg (Option.map Formula.all) e⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
