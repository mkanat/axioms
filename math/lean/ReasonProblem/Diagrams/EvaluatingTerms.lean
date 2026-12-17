import ReasonProblem.Diagrams.CodeBranches

/-! A term value is a subset of the label set. Its row records, for each sign
assignment and each label, whether the value contains the label. Unrecognized
terms have no positive entries. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def readValue (K : Carrier U) (g s ρ : Obj U) :=
  cut K.labels (Test g s ρ) (testFormula (.param _) (.param _) (.param _) (.here _))

variable {s g h ρ t x y : Obj U} {C : Context U} {a b c : C.X → Obj U}

theorem readTerm (K : Carrier U) (l : Term C a) (r : Term C b) (j : Term C c) :
    Term C (fun w => K.readValue (a w) (b w) (c w)) :=
  Term.cut (p := fun w => Test (a w) (b w) (c w)) (.param _)
    (testFormula l.old r.old j.old (.here _))

theorem readAt : t ∈ᵛ K.readValue g s ρ ↔ t ∈ᵛ K.labels ∧ Test g s ρ t := cutAt

theorem readSame (i : ρ ∈ᵛ K.names) (k : Agree (product K.names K.labels) g h s) :
    K.readValue g s ρ ≈ᵛ K.readValue h s ρ := by
  apply ext
  intro t
  apply readAt.trans
  apply Iff.trans _ readAt.symm
  exact ⟨fun ⟨j,m⟩ => ⟨j,(k.test i j).mp m⟩,fun ⟨j,m⟩ => ⟨j,(k.test i j).mpr m⟩⟩

def Valuation (K : Carrier U) (s g ρ t : Obj U) :=
  K.One s Ink.name (fun i => t ∈ᵛ pull ρ i) ∨
  K.One s Ink.literal (fun v => t ∈ᵛ v) ∨
  K.Two s Ink.pair (fun x y => t ∈ᵛ K.bracket (K.readValue g x ρ) (K.readValue g y ρ))

def evaluate (K : Carrier U) : K.Step K.names K.labels where
  read := K.Valuation
  formula := by
    intro C s g ρ t u d k f
    unfold Valuation
    apply Says.or
    · apply K.oneFormula Ink.name u
      exact f.old.mem (k.old.pull (.here _))
    apply Says.or
    · apply K.oneFormula Ink.literal u
      exact f.old.mem (.here _)
    apply K.twoFormula Ink.pair u
    have a := K.readTerm d.old.old (Term.here C).old k.old.old
    have b := K.readTerm d.old.old (Term.here C.more) k.old.old
    exact f.old.old.mem (K.bracketTerm a b)
  uses := by
    intro s g h ρ t _ i _ k
    refine or_congr Iff.rfl (or_congr Iff.rfl (twoChange ?_))
    intro a b l r e
    obtain ⟨u,v⟩ := k.grand l r e
    exact memEq (.refl _) (K.bracketEq (readSame i u) (readSame i v))

def val (K : Carrier U) (ρ s : Obj U) := K.readValue K.evaluate.table s ρ

theorem valTerm (K : Carrier U) (m : Term C a) (k : Term C b) :
    Term C (fun w => K.val (a w) (b w)) := K.readTerm (.param _) k m

theorem valEq (K : Carrier U) (e : ρ ≈ᵛ x) (f : s ≈ᵛ y) : K.val ρ s ≈ᵛ K.val x y :=
  ext fun _ => readAt.trans
    ((and_congr Iff.rfl (testEq (.refl _) f e (.refl _))).trans readAt.symm)

theorem valAt (i : ρ ∈ᵛ K.names) (j : s ∈ᵛ K.signs) (u : t ∈ᵛ K.labels) :
    t ∈ᵛ K.val ρ s ↔ K.Valuation s K.evaluate.table ρ t :=
  readAt.trans ((Iff.intro And.right (fun h => ⟨u,h⟩)).trans (K.evaluate.atPair j i u))

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
