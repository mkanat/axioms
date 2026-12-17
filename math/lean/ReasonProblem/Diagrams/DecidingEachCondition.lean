import ReasonProblem.Diagrams.RecognizeOpenFormulas

/-! Under case analysis only on the existence of a checked certificate, each
request actually gets a decision. The finite-state model already defined
remains unchanged. -/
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
namespace Specific

abbrev ask (p : Statement) := test p False

variable {t : Statement} (g : ProofCases)
include g

theorem process (t : Statement) (s : Sign) (c : Line) :
    ∃ d, (ask t).Process s c d := by
  rcases formulaCases s with ⟨p,k⟩|f
  · rcases refutationCases g (.and c p) with h|h
    · exact ⟨_,.inr ⟨p,k,.inr ⟨h,rfl⟩⟩⟩
    exact ⟨_,.inr ⟨p,k,.inl ⟨h,rfl⟩⟩⟩
  exact ⟨c,.inl ⟨f,rfl⟩⟩

theorem scan (t : Statement) (s : Sign) (c : Line) : ∃ d, (ask t).Scan s c d := by
  induction s generalizing c with
  | tip => exact ⟨c,rfl⟩
  | fork i _ _ k =>
    obtain ⟨v,h⟩ := process g t i c
    obtain ⟨d,m⟩ := k v
    exact ⟨d,v,h,m⟩

theorem more {a : Task.State} (h : (ask t).At a) :
    ∃ b, (ask t).At b ∧ (ask t).Next a b := by
  obtain ⟨c,m⟩ := scan g t a.1 a.2
  have k : (ask t).Next a (Batch.grow a.1,c) := ⟨rfl,m⟩
  exact ⟨_,Reach.compose h (.thenGo k .here),k⟩

theorem pending (t : Statement) (s : Sign) : ∃ a, (ask t).At a ∧ Listed a.1 s := by
  induction s with
  | tip => exact ⟨_,.here,.here _ _⟩
  | fork i j l r =>
    obtain ⟨a,u,h⟩ := l
    obtain ⟨b,v,k⟩ := r
    obtain ⟨d,w,m,n⟩ := (u.together v).resolve_right id
    obtain ⟨e,p,f⟩ := more g w
    exact ⟨e,p,f.1.symm ▸ Batch.bracket (Task.carryEntry m h) (Task.carryEntry n k)⟩

theorem point (t : Statement) (p : Line) :
    ∃ c, (ask t).Accept (yes c p) ∨ (ask t).Accept (denied c p) := by
  obtain ⟨a,u,h⟩ := pending g t (code p id)
  obtain ⟨b,k,v⟩ := more g u
  obtain ⟨c,m|n⟩ := (v.2.decides h).resolve_right id
  · obtain ⟨d⟩ := m
    exact ⟨c,.inl (k.accepts d)⟩
  obtain ⟨d⟩ := n
  exact ⟨c,.inr (k.accepts d)⟩

theorem decision (t : Statement) (p : Line) : (ask t).Accept p ∨ (ask t).Accept (no p) :=
  let ⟨_,k⟩ := point g t p
  k.imp Task.Accept.forPositive Task.Accept.forNegative

end Specific

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
