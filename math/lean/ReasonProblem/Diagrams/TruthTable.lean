import ReasonProblem.Diagrams.TermOutputs

/-! One table for all formula codes and all pairs of assignments. The equality
and predicate clauses consult the already constructed term table. The other
clauses read truth only at children or grandchildren. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def Truth (K : Carrier U) (s g ρ δ : Obj U) :=
  K.Two s Ink.same (fun a b => K.val ρ a ≈ᵛ K.val ρ b) ∨
  K.Two s Ink.asks (fun i a => K.val ρ a ∈ᵛ pull δ i) ∨
  K.Two s Ink.both (fun a b => Test g a ρ δ ∧ Test g b ρ δ) ∨
  K.Two s Ink.arrow (fun a b => Test g a ρ δ → Test g b ρ δ) ∨
  K.One s Ink.each (fun p => ∀ x, x ∈ᵛ K.signs → Test g p (K.addN ρ x) δ) ∨
  K.One s Ink.every (fun p => ∀ u, u ∈ᵛ power K.signs → Test g p ρ (K.addP δ u))

def decideTruth (K : Carrier U) : K.Step K.names K.rows where
  read := K.Truth
  formula := by
    intro C s g ρ δ k d h t
    unfold Truth
    have a := (Term.here C).old
    have b := Term.here C.more
    have v := K.valTerm h.old.old a
    have w := K.valTerm h.old.old b
    have u := testFormula d.old.old a h.old.old t.old.old
    have z := testFormula d.old.old b h.old.old t.old.old
    apply Says.or
    · apply K.twoFormula Ink.same k
      exact v.eq w
    apply Says.or
    · apply K.twoFormula Ink.asks k
      exact w.mem (t.old.old.pull a)
    apply Says.or
    · apply K.twoFormula Ink.both k
      exact u.and z
    apply Says.or
    · apply K.twoFormula Ink.arrow k
      exact u.imp z
    apply Says.or
    · apply K.oneFormula Ink.each k
      apply Says.forallAll
      exact (b.mem (.param _)).imp (testFormula d.old.old a
        (K.bindTerm K.signs h.old.old b) t.old.old)
    apply K.oneFormula Ink.every k
    apply Says.forallAll
    exact (b.mem (.param _)).imp (testFormula d.old.old a h.old.old
      (K.bindTerm (power K.signs) t.old.old b))
  uses := by
    intro s g h ρ δ _ i j k
    refine or_congr Iff.rfl (or_congr Iff.rfl (or_congr (twoChange ?_)
      (or_congr (twoChange ?_) (or_congr (oneChange ?_) (oneChange ?_)))))
    · intro a b l r e
      obtain ⟨u,v⟩ := k.grand l r e
      exact and_congr (u.test i j) (v.test i j)
    · intro a b l r e
      obtain ⟨u,v⟩ := k.grand l r e
      exact imp_congr (u.test i j) (v.test i j)
    · intro a l e
      have m := k.child l e
      exact ⟨fun f x t => (m.test (bindIn i t) j).mp (f x t),
        fun f x t => (m.test (bindIn i t) j).mpr (f x t)⟩
    intro a l e
    have m := k.child l e
    exact ⟨fun f x t => (m.test i (bindIn j t)).mp (f x t),
      fun f x t => (m.test i (bindIn j t)).mpr (f x t)⟩

def holds (K : Carrier U) (s ρ δ : Obj U) := Test K.decideTruth.table s ρ δ

variable {s ρ δ t σ ε : Obj U}

theorem trueAt (j : s ∈ᵛ K.signs) (i : ρ ∈ᵛ K.names) (l : δ ∈ᵛ K.rows) :
    K.holds s ρ δ ↔ K.Truth s K.decideTruth.table ρ δ :=
  K.decideTruth.atPair j i l

theorem holdsEq (K : Carrier U) (u : s ≈ᵛ t) (v : ρ ≈ᵛ σ) (w : δ ≈ᵛ ε) :
    K.holds s ρ δ ↔ K.holds t σ ε :=
  testEq (.refl _) u v w

theorem holdsFormula (K : Carrier U) {C : Context U} {a b c : C.X → Obj U}
    (u : Term C a) (v : Term C b) (w : Term C c) :
    Says C (fun z => K.holds (a z) (b z) (c z)) := testFormula (.param _) u v w

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
