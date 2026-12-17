import ReasonProblem.Diagrams.ReadingTheBook

/-! Existence of a reading with a specified bracket graph, closed under a fixed
book but missing a specified mark, is a single formula. Thus a limit cannot
both satisfy the tested fragment and approximate presentations on every
formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

def report (q : Graph) (b : Book) (t : Sign) : Line :=
  .ex (.ex (.ex (.and (wellFormed front q) (evidence front q b t))))

variable {U : Universe} {ρ : Sign → Obj U}

theorem reportAt (q : Graph) (b : Book) (t : Sign) :
    Holds Equal Mem (report q b t) ρ ↔ ∃ K : Reading U, K.graph q ρ ∧ K.omits b t := by
  constructor
  · rintro ⟨F,o,w,h,r⟩
    have k : Brackets q ρ F o :=
      (wellAt q (s := put3 ρ w o F) (L := front) (fun _ => rfl)).mp h
    exact ⟨k.read w,k.graph,(evidenceAt (matched (k.read w) ρ) k.graph b t).mp r⟩
  rintro ⟨K,g,k⟩
  have h := matched K ρ
  exact ⟨K.pool,K.blank,K.marks,(wellAt q h.parameters).mpr (Reading.brackets g),
    (evidenceAt h g b t).mpr k⟩

theorem noLimit (em : Space.ClassicalCases) (s : Often start) : False := by
  obtain ⟨V,f,cover,h,frequent⟩ := compact em s
  have m : Fragment V := fragment h
  obtain ⟨K,W,_,c,d⟩ := internalOmission (U := V) em
  obtain ⟨q,g⟩ := Reading.graphFor K W cover
  let a := atSelf Raw.calculus
  have r := (reportAt q Raw.calculus a (ρ := f)).mpr ⟨_,g,c,d⟩
  obtain ⟨D,P,v,_,e⟩ := frequent _ r _ (.one .empty)
  obtain ⟨L,t,n⟩ := (reportAt q Raw.calculus a (ρ := v)).mp e
  exact Reading.forbidden P t em n

theorem finite (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ ∀ (U : Universe), Presentation U → ¬TrueIn U p := by
  apply (em _).resolve_right
  intro f
  apply noLimit em
  intro p k
  apply (em _).resolve_right
  intro n
  exact f ⟨p,k,fun U P h => n ⟨U,P,(fun _ => P.read tip),h,fun t => t⟩⟩

end Approximation

end ReasonProblem.Diagrams.Reflection
