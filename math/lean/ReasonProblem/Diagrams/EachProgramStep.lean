import ReasonProblem.Diagrams.TakingEitherPart

/-! Express a conditional without evaluating an infinite
sequence in the model. An induction on program text handles every step,
including optional questions to a pattern supplied by a formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

variable {f : Sign → Bool} {p q u : Sign → Sign}

theorem Available.after (g : Available K f) (a : Expressible K p) :
    Available K (fun i => f (p i)) := by
  obtain ⟨r,h,t⟩ := a
  obtain ⟨k,w,v⟩ := g
  refine ⟨fun x => ∃ y, r x y ∧ k y,?_,?_⟩
  · intro C x i
    apply Says.existsOne
    exact (h i.old (.here _)).and (w (.here _))
  intro i
  refine ⟨?_,fun e => ⟨_,(t i _).mpr (.refl _),(v _).mpr e⟩⟩
  rintro ⟨y,l,m⟩
  exact (v _).mp (((Property.form w).respects ((t _ _).mp l)).mp m)

theorem Available.branch (g : Available K f) (a : Expressible K p) (b : Expressible K q) :
    Expressible K (fun i => if f i then p i else q i) := by
  obtain ⟨r,h,t⟩ := a
  obtain ⟨s,u,v⟩ := b
  obtain ⟨k,w,z⟩ := g
  refine ⟨fun x y => (k x ∧ r x y) ∨ (¬k x ∧ s x y),
    fun i j => ((w i).and (h i j)).or ((w i).not.and (u i j)),?_⟩
  intro i y
  change _ ↔ y ≈ᵛ K.literal (if f i then p i else q i)
  cases e : f i with
  | false =>
    have n := fun d => Bool.false_ne_true (e.symm.trans ((z i).mp d))
    exact ⟨fun d => (v i _).mp (d.resolve_left (fun l => n l.1)).2,
      fun l => .inr ⟨n,(v i _).mpr l⟩⟩
  | true =>
    have d := (z i).mpr e
    exact ⟨fun l => (t i _).mp (l.resolve_right (fun n => n.1 d)).2,
      fun l => .inl ⟨d,(t i _).mpr l⟩⟩

theorem availableTest (g : Available K f) (t : Test) : Available K (t.read f) := by
  cases t
  · exact checkParts _
  exact g

theorem oneStep (g : Available K f) (a : Text) :
    Expressible K (fun s => a.eval f s) := by
  induction a with
  | current => exact unchanged _
  | constant x => exact constant _ _
  | build _ _ l r => exact l.build r
  | take b _ h => exact h.thenDo (readPart _ b)
  | branch t _ _ _ k l r => exact ((availableTest g t).after k).branch l r

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
