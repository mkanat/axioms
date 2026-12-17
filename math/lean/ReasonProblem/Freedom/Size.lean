import ReasonProblem.Freedom.Patterns

/-! A complete system on a finite stock is specified by at most
one binary sequence of replies. When two choices remain, the
number of possible completions is exactly the continuum. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Completions Possibility Classical
noncomputable section
variable {J : Type} [Fintype J] {C : Laws J → Prop}

def bitAt (s : Laws J) (z : Question J × Bool) :=
  if z.2 then (answer s z.1).1 else (answer s z.1).2

theorem coded (J : Type) [Fintype J] : ∃ f : Laws J → Replies, Function.Injective f := by
  obtain ⟨index,inj⟩ := Countable.exists_injective_nat (Question J × Bool)
  let f : Laws J → Replies :=
    fun s n => decide (∃ z, index z = n ∧ bitAt s z)
  have k (s : Laws J) (v) : f s (index v) = true ↔ bitAt s v := by
    simp only [f,decide_eq_true_eq,inj.eq_iff,exists_eq_left]
  refine ⟨f,fun s t e => separate fun q => ?_⟩
  have b (z) : bitAt s z = bitAt t z := by
    apply propext
    rw [← k,← k,e]
  exact Prod.ext (b (q,true)) (b (q,false))

theorem sequence_size (h : Prescribed C) (a : Multiple C) :
    Nonempty ({s // C s} ≃ Replies) := by
  obtain ⟨f,g⟩ := coded J
  obtain ⟨_,_,_,b⟩ := flexible h a
  choose u k e using b
  refine Function.Embedding.antisymm ⟨fun t => f t.val,fun _ _ y => Subtype.ext (g y)⟩
    ⟨fun z => ⟨u z,k z⟩,fun x y z => ?_⟩
  have m : u x = u y := congrArg Subtype.val z
  rw [← e x,m,e]

theorem size (h : Prescribed C) (a : Multiple C) :
    Cardinal.mk {s // C s} = Cardinal.continuum := by
  obtain ⟨f⟩ := sequence_size h a
  rw [Cardinal.mk_congr f]
  simp [Replies,Cardinal.two_power_aleph0]

end
end ReasonProblem.Freedom
