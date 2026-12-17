import ReasonProblem.Diagrams.ProcessingAList

/-! A state is a finite list of pending signs and a single formula. Each state
reached after finitely many batches can be extended under relative double
negation. No sequence of chosen states is used. -/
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

abbrev State := Sign × Line

def firstState (T : Task) : State := (fork tip tip,begins T.target)
def Next (T : Task) (a b : State) := b.1 = Batch.grow a.1 ∧ T.Scan a.1 a.2 b.2
def At (T : Task) (b : State) := Reach T.Next T.firstState b

variable {T : Task} {a b d : State} {x : Sign}

theorem Next.unique (h : T.Next a b) (k : T.Next a d) : b = d ∨ T.result :=
  (h.2.unique k.2).imp_left (fun t => Prod.ext (h.1.trans k.1.symm) t)

theorem Next.safe (h : T.Next a b) (s : Basis T.premises) (k : T.Safe a.2) : T.Safe b.2 :=
  h.2.safe s k

theorem carry (h : Reach T.Next a b) (s : Basis T.premises) (k : T.Safe a.2) : T.Safe b.2 := by
  induction h with
  | here => exact k
  | thenGo u _ l => exact l (u.safe s k)

theorem At.safe (h : T.At b) (s : T.Ready) : T.Safe b.2 := carry h s.1 (T.first s)

theorem carryEntry (h : Reach T.Next a b) (k : Listed a.1 x) : Listed b.1 x := by
  induction h with
  | here => exact k
  | thenGo u _ l => exact l (u.1.symm ▸ Batch.keeps k)

theorem carryProof (h : Reach T.Next a b) : Nonempty (Deduction b.2 a.2) := by
  induction h with
  | here => exact ⟨.given⟩
  | thenGo u _ l => exact sendBoth l Deduction.pass u.2.keeps

theorem At.together (h : T.At a) (k : T.At b) :
    (∃ d, T.At d ∧ Reach T.Next a d ∧ Reach T.Next b d) ∨ T.result := by
  rcases Reach.compare (r := T.Next) (R := T.result) (fun w y => w.unique y) h k with l|l|r
  · exact .inl ⟨b,k,l,.here⟩
  · exact .inl ⟨a,h,.here,l⟩
  exact .inr r

theorem At.more (h : T.At a) : Cover T.result (∃ b, T.At b ∧ T.Next a b) :=
  (T.scan a.1 a.2).map fun ⟨c,t⟩ =>
    let g : T.Next a (Batch.grow a.1,c) := ⟨rfl,t⟩
    ⟨_,Reach.compose h (.thenGo g .here),g⟩

theorem pending (T : Task) (s : Sign) : Cover T.result (∃ a, T.At a ∧ Listed a.1 s) := by
  induction s with
  | tip => exact .give ⟨_,.here,.here _ _⟩
  | fork i j l r =>
    apply (l.pair r).bind
    rintro ⟨⟨a,u,h⟩,b,v,k⟩
    rcases u.together v with ⟨d,w,m,n⟩|t
    · apply w.more.map
      rintro ⟨e,p,g⟩
      exact ⟨e,p,g.1.symm ▸ Batch.bracket (carryEntry m h) (carryEntry n k)⟩
    exact .done t

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
