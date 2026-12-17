import ReasonProblem.Higher.Approximate

/-! Lower bound for arbitrary deterministic strategies returning a
rational request. The finite trace forces the very same rational. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Possibility Evidence Continuum Continuum.Order
noncomputable section

abbrev Reporting (S : Type) := S → Request ⊕ (Question I × (Prop × Prop → S))

inductive Returns {S : Type} (f : Reporting S) (s : World) : S → Request → Prop where
  | done {a q} : f a = .inl q → Returns f s a q
  | query {a p k q} : f a = .inr (p,k) → Returns f s (k (answer s p)) q → Returns f s a q

variable {S Q W : Type} (c : Catalogue Q) (read : W → Q → Prop × Prop)

theorem replay {f : Reporting S} {s : World} {a : S} {q : Request}
    (h : Returns f s a q) : Local answer (fun t => Returns f t a q) s := by
  induction h with
  | done e => exact ⟨[],fun _ _ => .done e⟩
  | @query a p k q e _ ih =>
    obtain ⟨l,t⟩ := ih
    refine ⟨p::l,fun v m => .query e ?_⟩
    rw [← m p (List.mem_cons_self ..)]
    exact t _ (fun _ h => m _ (List.mem_cons_of_mem p h))

theorem unavoidable {f : W → Number} (t : Replies) (r : Reporting S) (z : Count → S)
    (total : ∀ x n, ∃ q, Returns r (stored c read t x) (z n) q)
    (valid : ∀ x n q, Returns r (stored c read t x) (z n) q → near (f x) n q) :
    Responds read f := by
  refine from_outputs read f (fun x n => Returns r (stored c read t x) (z n)) total valid ?_
  intro n q x h
  obtain ⟨qs,k⟩ := replay h
  obtain ⟨m,u⟩ := finite_bundle qs
  obtain ⟨l,g⟩ := forward c read m
  exact ⟨l,fun y e => k _ (u _ _ _ _ (fun _ _ => rfl) (g x y e))⟩

theorem determined {f g : W → Number} {t : Replies}
    (a : answersNear c read f t) (b : answersNear c read g t) : f = g := by
  funext x
  by_contra dif
  obtain ⟨n,w⟩ := small (half_pos (abs_pos.mpr (sub_ne_zero.mpr dif)))
  obtain ⟨q,h⟩ := (a x n).1
  have e := (a x n).2 _ h
  have k := (b x n).2 _ h
  unfold near at e k
  rw [abs_sub_comm] at e
  linarith [abs_sub_le (f x) (val q) (g x)]

end
end ReasonProblem.Higher
