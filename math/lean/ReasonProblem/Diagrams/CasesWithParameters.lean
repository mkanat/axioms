import ReasonProblem.Diagrams.OpenConsequences

/-! With Empty Set, Pairing, Extensionality and Separation, the two-input
principle gives all closed instances of excluded middle. It is already
equivalent to a decision of equality. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {F : Statement → Prop} {V : Type} {p : Formula V}

structure Background (F : Statement → Prop) : Prop where
  empty : proofFrom F emptySet
  ext : proofFrom F SetLanguage.extensionality
  pair : proofFrom F SetLanguage.pairing
  sep : ∀ a, Closure (@Sep) a → proofFrom F a

theorem basics : Background ZFC :=
  ⟨cited (.tested .empty),cited (.tested .ext),cited (.tested .pair),
    fun _ t => cited (.tested (.separate t))⟩

theorem inSlots (b : Background F) (l : proofFrom F forTwo) (s : Slots V)
    (p : Formula V) : Derives F (splitOn p) := by
  have m : Derives F (demand p) := by
    have g := fromScheme (S := @Sep) s b.sep (instanceAt p) id
    rw [straight _ id (fun _ => rfl)] at g
    exact g
  have z := entails (twoProofs b.empty b.pair) emptyPair
  have h := (Derives.closed (V := V) b.ext).paired
    ((Derives.closed b.pair).paired ((Derives.closed l).paired ((Derives.closed z).paired m)))
  apply h.pass
  apply decideWith _ (.left (.right (.right (.right .given))))
  exact ⟨.left .given,.left (.right .given),.left (.right (.right .given)),
    .right (.right (.right (.right .given)))⟩

theorem bindAll (b : Background F) (l : proofFrom F forTwo) (s : Slots V)
    (t : Closure (@Middle) p) : Derives F p := by
  induction t with
  | start h =>
    obtain ⟨q,rfl⟩ := h
    exact inSlots b l s q
  | bind _ k => exact (k (.add s)).general

def AllCases (F : Statement → Prop) :=
  ∀ a, Closure (@Middle) a → proofFrom F a

theorem casesFromPair (b : Background F) (l : proofFrom F forTwo) : AllCases F :=
  fun _ t => (bindAll b l .none t).finish

theorem justEquality (b : Background F) : proofFrom F forTwo ↔ proofFrom F equalityCases :=
  ⟨fun h => casesFromPair b h _ closedCase,fun h => entails h fromEquality⟩

theorem allCases (b : Background F) : proofFrom F forTwo ↔ AllCases F :=
  ⟨casesFromPair b,fun h => entails (h _ closedCase) fromEquality⟩

theorem fromChoice (b : Background F) (h : proofFrom F SetLanguage.choice) : AllCases F :=
  casesFromPair b (entails (twoProofs b.pair h) smallChoice)

theorem inZFC : AllCases ZFC :=
  fromChoice basics (cited ZFC.choice)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
