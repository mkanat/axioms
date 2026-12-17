import ReasonProblem.Diagrams.AllBrackets

/-! Process a finite batch from the first entry to the last. The conclusion
implies every intermediate decision. Two answers to the same request agree
unless the required result already follows. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation Space

namespace Task

def Scan (T : Task) : Sign → Line → Line → Prop
  | tip,c,d => d = c
  | fork s u,c,d => ∃ v, T.Process s c v ∧ T.Scan u v d

variable {T : Task} {s x : Sign} {c d e p : Line}

theorem scan (T : Task) (s : Sign) (c : Line) :
    Cover T.result (∃ d, T.Scan s c d) := by
  induction s generalizing c with
  | tip => exact .give ⟨c,rfl⟩
  | fork i u _ k =>
    apply (process T i c).bind
    rintro ⟨v,g⟩
    exact (k v).map (fun ⟨d,h⟩ => ⟨d,v,g,h⟩)

theorem Scan.unique (a : T.Scan s c d) (b : T.Scan s c e) : d = e ∨ T.result := by
  induction s generalizing c with
  | tip => exact .inl (Eq.trans a (Eq.symm b))
  | fork i u _ k =>
    obtain ⟨v,g,h⟩ := a
    obtain ⟨w,j,m⟩ := b
    rcases g.unique j with rfl|r
    · exact k h m
    exact .inr r

theorem Scan.keeps (a : T.Scan s c d) : Nonempty (Deduction d c) := by
  induction s generalizing c with
  | tip =>
    change d = c at a
    exact ⟨a ▸ .given⟩
  | fork i u _ k =>
    obtain ⟨v,g,h⟩ := a
    exact sendBoth (k h) Deduction.pass g.keeps

theorem Scan.safe (a : T.Scan s c d) (b : Basis T.premises) (h : T.Safe c) : T.Safe d := by
  induction s generalizing c with
  | tip => exact Eq.symm a ▸ h
  | fork i u _ k =>
    obtain ⟨v,g,t⟩ := a
    exact k t (g.safe b h)

theorem Scan.occurrence (a : T.Scan s c d) (k : Listed s x) :
    ∃ u v, T.Process x u v ∧ Nonempty (Deduction d v) := by
  induction k generalizing c with
  | here =>
    obtain ⟨v,g,t⟩ := a
    exact ⟨_,v,g,t.keeps⟩
  | more _ _ ih =>
    obtain ⟨_,_,t⟩ := a
    exact ih t

theorem Scan.decides (a : T.Scan s c d) (k : Listed s (code p id)) :
    (∃ u, Nonempty (Deduction d (yes u p)) ∨ Nonempty (Deduction d (denied u p))) ∨ T.result := by
  obtain ⟨u,v,h,l⟩ := a.occurrence k
  rcases h with ⟨f,_⟩|⟨q,g,r⟩
  · exact .inr (f ⟨p,rfl⟩)
  cases same (p := p) rfl g
  rcases r with ⟨_,rfl⟩|⟨_,rfl⟩
  · exact .inl ⟨_,.inl l⟩
  exact .inl ⟨_,.inr l⟩

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
