import Knowing.CertifiedSearch

/-! # The two clocks and the two class equalities -/

noncomputable section
open Computability ComplexityTheory PaperLib.Computability.Complexity
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {cert : Bool}

theorem Reg.unsat {F : I → ThreeSATInstance} (h : Reg e encodeThreeSAT F)
    (comp : CertifiedLists cert) : Prove cert e (fun i => ¬(F i).IsSatisfiable) := by
  let n := fun i => (F i).numVars
  let U := fun i => Bits (n i)
  have count : E e n := (h.map computableInPolyTime_numVars_threeSAT).number
  have w := (count.up U).assignment (inner e U)
  have formula : Reg (extra e U) encodeThreeSAT (fun x => F x.1) := by
    obtain ⟨g,hg,eq⟩ := h
    exact ⟨_,leftP.comp hg,fun x => by
      change g (left (paired (e x.1,put x.2))) = _
      rw [left_spec,eq]⟩
  have check : Point e (fun i (x : U i) => Extension.accepts (F i) (assignment x)) :=
    (formula.binary w.raw Extension.acceptsP).bit
  exact (check.proveEmpty comp count).iff fun _ => not_congr (assignment_iff _)

theorem Prove.and {p q : I → Prop} (h : Prove cert e p) (t : Test e q) :
    Prove cert e (fun i => p i ∧ q i) := by
  obtain ⟨f,ok,b,time,v,size,sound,good⟩ := h
  refine ⟨f,fun i w => decide (ok i w = true ∧ q i),b,time,
    ((E.test v).and (t.up _)).decide,size,?_,?_⟩
  · intro i w yes
    obtain ⟨pass,right⟩ := of_decide_eq_true yes
    exact ⟨sound i w pass,right⟩
  rintro i ⟨left,right⟩
  obtain ⟨w,cost,pass⟩ := good i left
  exact ⟨w,cost,decide_eq_true ⟨pass,right⟩⟩

def Target (cert : Bool) : Prop := if cert then NP = coNP else P = NP

theorem Prove.target (h : Prove cert raw (fun s => Book.necessary s = true)) :
    Target cert := by
  cases cert with
  | false =>
    obtain ⟨f,time,eq⟩ := Can.decides h (fun _ _ a => a)
    exact Book.forced_iff_p.mpr ((p_iff _).mpr ⟨f,fun s => (eq s).symm,time⟩)
  | true =>
    obtain ⟨L,ok,eq⟩ := Can.proves h (fun _ _ a => a)
    have same : L = language Book.necessary := Set.ext eq
    exact Book.short_iff.mpr ((np_iff _).mpr (same ▸ ok))

end Knowing.Fast

namespace Knowing
open Blocks Fast

theorem CertifiedLists.target {cert : Bool} (h : CertifiedLists cert) : Target cert := by
  have unsat := ((input raw).raw.map Book.codec.readP).unsat h
  have valid := ((input raw).raw.map Book.codec.validP).test
  refine Prove.target ((unsat.and valid).iff fun i => ?_)
  simp [Book.necessary,Codec.necessary]

end Knowing
