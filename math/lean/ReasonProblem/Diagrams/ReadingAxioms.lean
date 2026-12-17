import ReasonProblem.Diagrams.ReadingSchemes

/-! The fixed set axioms have eight labels. Two further instructions read
matrices of Separation and Replacement. An independent tag admits closed
instances of excluded middle in the classical format. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof

abbrev Statement := Formula Empty
abbrev Source := Sign → Option Statement

def fixed : Sign → Option {p : Statement // ZFC p}
  | Ink.name => some ⟨SetLanguage.extensionality,.tested .ext⟩
  | Ink.literal => some ⟨SetLanguage.emptySet,.tested .empty⟩
  | Ink.pair => some ⟨SetLanguage.pairing,.tested .pair⟩
  | Ink.same => some ⟨SetLanguage.union,.tested .union⟩
  | Ink.asks => some ⟨SetLanguage.powerSet,.tested .power⟩
  | Ink.both => some ⟨SetLanguage.infinity,.tested .infinity⟩
  | Ink.arrow => some ⟨SetLanguage.foundation,.foundation⟩
  | Ink.each => some ⟨SetLanguage.choice,.choice⟩
  | _ => none

def base (i : Sign) := (fixed i).map Subtype.val

theorem basic {i : Sign} {p : Statement} (k : base i = some p) : ZFC p := by
  obtain ⟨x,_,rfl⟩ := mapped k
  exact x.property

def axioms : Source
  | fork Ink.name i => base i
  | fork Ink.literal i => close sep _ .nil i
  | fork Ink.pair i => close rep _ .nil i
  | _ => none

def Supplies (r : Source) (F : Statement → Prop) :=
  ∀ p, (∃ i, r i = some p) ↔ F p

theorem allZFC : Supplies axioms ZFC := by
  intro p
  constructor
  · rintro ⟨i,h⟩
    cases i with
    | tip => exact (noValue h).elim
    | fork a i =>
      cases a with
      | tip => exact basic (i := i) h
      | fork x y =>
        cases x with
        | fork => exact (noValue h).elim
        | tip =>
          cases y with
          | tip => exact .tested (.separate (recognized sepExact
              (show close sep _ .nil i = some p from h)))
          | fork l m =>
            cases l with
            | fork => exact (noValue h).elim
            | tip =>
              cases m with
              | tip => exact .replace (recognized repExact
                  (show close rep _ .nil i = some p from h))
              | fork => exact (noValue h).elim
  intro h
  cases h with
  | tested k =>
    cases k with
    | ext => exact ⟨fork tip Ink.name,rfl⟩
    | empty => exact ⟨fork tip Ink.literal,rfl⟩
    | pair => exact ⟨fork tip Ink.pair,rfl⟩
    | union => exact ⟨fork tip Ink.same,rfl⟩
    | power => exact ⟨fork tip Ink.asks,rfl⟩
    | infinity => exact ⟨fork tip Ink.both,rfl⟩
    | separate t =>
      obtain ⟨i,e⟩ := (allInstances sepExact .nil _).mpr t
      exact ⟨fork Ink.literal i,e⟩
  | foundation => exact ⟨fork tip Ink.arrow,rfl⟩
  | choice => exact ⟨fork tip Ink.each,rfl⟩
  | replace t =>
    obtain ⟨i,e⟩ := (allInstances repExact .nil _).mpr t
    exact ⟨fork Ink.pair i,e⟩

def assumptions (p : Statement) := ZFC p ∨ Closure (@Middle) p

def classical : Source
  | fork Ink.name i => axioms i
  | fork Ink.literal i => close casesReader _ .nil i
  | _ => none

theorem allClassical : Supplies classical assumptions := by
  intro p
  constructor
  · rintro ⟨i,h⟩
    cases i with
    | tip => exact (noValue h).elim
    | fork a i =>
      cases a with
      | tip => exact .inl ((allZFC _).mp ⟨i,h⟩)
      | fork x y =>
        cases x with
        | fork => exact (noValue h).elim
        | tip =>
          cases y with
          | tip => exact .inr (recognized middleExact
              (show close casesReader _ .nil i = some p from h))
          | fork => exact (noValue h).elim
  rintro (h|h)
  · obtain ⟨i,e⟩ := (allZFC _).mpr h
    exact ⟨fork tip i,e⟩
  obtain ⟨i,e⟩ := (allInstances middleExact .nil _).mpr h
  exact ⟨fork Ink.literal i,e⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
