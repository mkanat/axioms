import ReasonProblem.Storage.Proof
import ReasonProblem.Classical.Collection
import ReasonProblem.Logic.InputOutput
import ReasonSpace.Consequences.Constructions.Creation

/-! Supply the premises about participants. The computation is on the
final three references, regardless of the answers on them. Creation
does not supply a drawing or an initial tape. -/
namespace ReasonProblem.Start
open ReasonSpace ReasonSpace.Paper Current Inscription Written Script
variable {I : Type} [Fintype I]

structure Ready (s : Laws I) (a b c : I) : Prop where
  first : a ≠ b
  second : a ≠ c
  third : b ≠ c
  numeral : ∀ n, Legal (useAt a b n)
  faithful : ∀ m n, Regroup (useAt a b m) (useAt a b n) ↔ m = n
  write : ∀ w, Legal (spell a b w)
  read : ∀ w z, Read s a b c (weights (spell a b w)) [] z ↔ z = w
  total : ∀ g u, OnBoth a b g → OnBoth a b u → ∃! v, Reports s a b c g u v
  check : ∀ {t} (p : Claim Closed Empty t),
    (∃ u, OnBoth a b u ∧ Reports s a b c (weights (goal p a b)) u true) ↔
      Nonempty (TheoremOf p)
  classicalCheck : ∀ {t} (p : Claim Closed Empty t),
    (∃ u, OnBoth a b u ∧ SourceReply s p a b c u true) ↔
      Nonempty (ClassicalProof.PA p)

theorem whenever (s : Laws I) {a b c : I} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    Ready s a b c :=
  ⟨ab,ac,bc,Formation.usable ab,Formation.exact ab,Formation.written ab,
    read_iff s ab ac bc,fun _ _ => total s ab ac bc,
    fun p => exact_derivability s p ab ac bc,fun p => source_check s p ab ac bc⟩

/-- The old answers remain fixed after each of the three creations. -/
def Available (s : Laws I) :=
  ∃ (t : Laws (Option I)) (u : Laws (Option (Option I))) (v : Laws (Option (Option (Option I)))),
    Extends s t ∧ Extends t u ∧ Extends u v ∧ Ready v (some (some none)) (some none) none

theorem from_any (s : Laws I) : Available s := by
  obtain ⟨t,h,u,k,v,l,_⟩ := s.continues 3
  exact ⟨t,u,v,h,k,l,whenever v (by simp) (by simp) (by simp)⟩

theorem from_nothing : Available (blank Empty (by simp)) := from_any _

end ReasonProblem.Start
