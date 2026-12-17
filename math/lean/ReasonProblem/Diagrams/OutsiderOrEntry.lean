import ReasonProblem.Diagrams.WhichBatches

/-! Compare an arbitrary internal batch with a particular external writing.
Either the writing is present or every entry has an external spelling. This
step does not decide whether all internal signs have external spellings. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

variable {d e x : Obj U}

def Spelled (K : Carrier U) (d : Obj U) := ∀ x, x ∈ᵛ d → ∃ s, x ≈ᵛ K.literal s

theorem spelledEmpty (K : Carrier U) : Spelled K empty :=
  fun _ h => (nothing h).elim

theorem Spelled.change (h : Spelled K d) (a : d ≈ᵛ e) : Spelled K e :=
  fun x k => h x (k.right a.symm)

theorem Spelled.more (h : Spelled K d) : Spelled K (enlarge K d) := by
  intro t k
  rcases (cutAt.mp k).2 with u|u|⟨x,y,a,b,v⟩
  · exact ⟨tip,u⟩
  · exact h _ u
  obtain ⟨i,f⟩ := h _ a
  obtain ⟨j,g⟩ := h _ b
  exact ⟨fork i j,v.trans (K.bracketEq f g)⟩

theorem Batch.atSign (s : Sign) (h : Batch K d) : K.literal s ∈ᵛ d ∨ Spelled K d := by
  induction s generalizing d with
  | tip =>
    rcases h.view with a|⟨e,_,a⟩
    · exact .inr ((spelledEmpty K).change a.symm)
    exact .inl ((hasBlank K e).right a.symm)
  | fork x y l r =>
    rcases h.view with a|⟨e,b,a⟩
    · exact .inr ((spelledEmpty K).change a.symm)
    rcases l b with k|k
    · rcases r b with v|v
      · exact .inl ((hasBoth b.1 k v).right a.symm)
      exact .inr (v.more.change a.symm)
    exact .inr (k.more.change a.symm)

structure OrdinaryBatch (K : Carrier U) (d : Obj U) : Prop where
  batch : Batch K d
  spelled : Spelled K d

theorem initial (K : Carrier U) : OrdinaryBatch K empty :=
  ⟨first K,spelledEmpty K⟩

theorem OrdinaryBatch.more (h : OrdinaryBatch K d) : OrdinaryBatch K (enlarge K d) :=
  ⟨h.batch.more,h.spelled.more⟩

theorem OrdinaryBatch.extend (s : Sign) (h : OrdinaryBatch K d) :
    ∃ e, OrdinaryBatch K e ∧ d ⊆ᵛ e ∧ K.literal s ∈ᵛ e := by
  induction s generalizing d with
  | tip => exact ⟨_,h.more,fun _ k => retains h.batch.1 k,hasBlank K d⟩
  | fork x y l r =>
    obtain ⟨e,a,u,k⟩ := l h
    obtain ⟨f,b,v,t⟩ := r a
    exact ⟨_,b.more,(u.trans v).trans (fun _ j => retains b.batch.1 j),
      hasBoth b.batch.1 (v _ k) t⟩

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
