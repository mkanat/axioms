import RelationalSpace.Constructible.Catalog
import RelationalSpace.Finite.RulerGrid

namespace RelationalSpace.Catalog

variable {M A V : Type*}
variable (value : A → V) (same : A → A → Bool)
  (test : ∀ p q, same p q = true ↔ value p = value q)

include test

theorem insert_spec (s : Catalog M A) (r : A) (valid : Function.Injective (value ∘ s.address)) :
    let out := s.insert same r
    Function.Injective (value ∘ out.stage.address) ∧
      (∀ p, value (out.stage.address (out.old p)) = value (s.address p)) ∧
      value (out.stage.address out.point) = value r := by
  dsimp only [insert]
  split
  next p found => exact ⟨valid, fun _ => rfl, (test _ _).mp (Ruler.find_some _ _ _ found)⟩
  next missing =>
    refine ⟨?_, fun _ => rfl, rfl⟩
    have fresh (p : s.Point) : value (s.address p) ≠ value r := by
      intro eq
      have yes := (test _ _).mpr eq
      rw [Ruler.find_none _ _ missing p] at yes
      contradiction
    intro a b eq
    cases a <;> cases b
    · rfl
    · exact (fresh _ eq.symm).elim
    · exact (fresh _ eq).elim
    · exact congrArg some (valid eq)

theorem insertAll_spec (s : Catalog M A) (rs : List A) (valid : Function.Injective (value ∘ s.address)) :
    let out := s.insertAll same rs
    Function.Injective (value ∘ out.stage.address) ∧
      (∀ p, value (out.stage.address (out.old p)) = value (s.address p)) ∧
      out.points.map (value ∘ out.stage.address) = rs.map value := by
  induction rs generalizing s with
  | nil => exact ⟨valid, fun _ => rfl, rfl⟩
  | cons r rs ih =>
    let first := s.insert same r
    obtain ⟨v, old, new⟩ := insert_spec value same test s r valid
    obtain ⟨v', old', rest⟩ := ih first.stage v
    refine ⟨v', fun p => (old' (first.old p)).trans (old p), ?_⟩
    exact congrArg₂ List.cons ((old' first.point).trans new) rest

omit test in
theorem insert_cases (s : Catalog M A) (r : A) (p : (s.insert same r).stage.Point) :
    (∃ q, (s.insert same r).old q = p) ∨ (s.insert same r).point = p := by
  unfold insert at p ⊢
  split at p
  next => exact Or.inl ⟨p, rfl⟩
  next => cases p with
          | none => exact Or.inr rfl
          | some q => exact Or.inl ⟨q, rfl⟩

omit test in
theorem insertAll_cases (s : Catalog M A) (rs : List A) (p : (s.insertAll same rs).stage.Point) :
    (∃ q, (s.insertAll same rs).old q = p) ∨ p ∈ (s.insertAll same rs).points := by
  induction rs generalizing s with
  | nil => exact Or.inl ⟨p, rfl⟩
  | cons r rest ih =>
    let first := s.insert same r
    let more := first.stage.insertAll same rest
    rcases ih first.stage p with ⟨q, rfl⟩ | later
    · rcases insert_cases same s r q with ⟨q, rfl⟩ | rfl
      · exact Or.inl ⟨q, rfl⟩
      · exact Or.inr List.mem_cons_self
    · exact Or.inr (List.mem_cons_of_mem _ later)

end RelationalSpace.Catalog
