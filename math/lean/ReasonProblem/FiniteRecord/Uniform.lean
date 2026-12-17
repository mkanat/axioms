import ReasonProblem.FiniteRecord.Shares

/-! A single decision procedure on codes, correct on every permitted
request. It need not interpret a triple outside that domain. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace ReasonSpace.Paper Classical
noncomputable section
variable {n : ℕ} {J : Type} [Fintype J] {s : Laws J}

abbrev Request (n : ℕ) := Shares n × Shares n × Shares n

omit [Fintype J] in
theorem Computed.comp {X Y : Type} [Primcodable X] [Primcodable Y]
    {p : X → W J} {g : Y → X} (c : Computed p) (a : Computable g) :
    Computed fun y => p (g y) := fun i => (c i).comp a

theorem Answerable.uniform (h : Answerable s) (e : J → Fin n) :
    ∃ yes : Request n → Bool, Computable yes ∧ ∀ p x y,
      Ask (unpack e p) (unpack e x) (unpack e y) →
      (yes (p,x,y) = true ↔ s.r (unpack e p) (unpack e x) (unpack e y)) := by
  obtain ⟨G,c,k⟩ := h
  have a : Presented (fun q : Request n =>
      difference (unpack e q.1) (unpack e q.2.1) (unpack e q.2.2)) :=
    computed_difference ((computed e).comp Computable.fst)
      ((computed e).comp (Computable.fst.comp Computable.snd))
      ((computed e).comp (Computable.snd.comp Computable.snd))
  refine ⟨_,(c _ a).not.decide,fun p x y ok => ?_⟩
  rw [k]
  simp [bits,ok,difference_val G ok.subject ok.first ok.second]

/-- Every valid participant can be supplied to this one program,
under an arbitrary numbering of the individuals. -/
theorem uniform_completion (l : List (Entry J)) (h : ∃ s : Laws J, Fits s.r l)
    (e : J ≃ Fin n) :
    ∃ s : Laws J, Fits s.r l ∧ (∀ u : W J, Valid u → ∃ v, unpack e v = u) ∧
      ∃ yes : Request n → Bool, Computable yes ∧ ∀ p x y,
        Ask (unpack e p) (unpack e x) (unpack e y) →
        (yes (p,x,y) = true ↔ s.r (unpack e p) (unpack e x) (unpack e y)) := by
  obtain ⟨s,f,b⟩ := completion l h
  exact ⟨s,f,fun _ => finite_shares e,b.uniform e⟩

end
end ReasonProblem.FiniteRecord
