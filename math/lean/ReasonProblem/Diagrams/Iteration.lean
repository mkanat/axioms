import ReasonProblem.Diagrams.Layers

/-! Express iteration by finite graphs of ordered pairs inside the
interpretation. Each link must have a justification at zero and at any
predecessor. The graphs need not be selected together. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {g i j u v a b x y : Value} {n : Count}

theorem no_cycle (x : Value) : ∀ y, Inside y x → ¬Inside x y :=
  induction (fun a => ∀ b, Inside b a → ¬Inside a b)
    (fun a ih _ p q => ih _ p a q p) x

theorem Success.here (p : Success i j) : Inside i j := (p i).mpr (.inr (.refl _))

theorem Success.before (p : Success i j) (q : Success u j) : Eqv i u := by
  rcases (q _).mp p.here with k|k
  · rcases (p _).mp q.here with h|h
    · exact (no_cycle _ _ k h).elim
    exact h.symm
  exact k

theorem Success.to (h : Success i j) (e : Eqv j u) : Success i u :=
  fun z => (inside_congr (.refl z) e.symm).trans (h z)

def Record (g i y : Value) :=
  (Eqv i (old empty) → PowerSet (old omega) y) ∧
  ∀ j, Success j i → ∃ x, Link g j x ∧ PowerSet x y

def Path (g : Value) := ∀ i y, Link g i y → Record g i y
def Iterate (i y : Value) := ∃ g, Path g ∧ Link g i y

theorem Record.change (p : Record g i y) (h : Eqv i j) (e : Eqv y v) :
    Record g j v := by
  refine ⟨fun t => (p.1 (h.trans t)).change (.refl _) e,?_⟩
  intro k s
  obtain ⟨x,m,q⟩ := p.2 k (s.to h.symm)
  exact ⟨x,m,q.change (.refl _) e⟩

theorem extend_path (path : Path g) (r : Record g i y) : Iterate i y := by
  obtain ⟨z,t⟩ := make_ordered i y
  obtain ⟨b,h,_⟩ := once z
  refine ⟨combine b g,?_,z,combine_iff.mpr (.inl ((h z).mpr (.refl _))),t⟩
  intro u v link
  have d : Record g u v := by
    rcases link_combine.mp link with k|k
    · obtain ⟨e,f⟩ := (at_one h t).mp k
      exact r.change e.symm f.symm
    exact path _ _ k
  refine ⟨d.1,fun j p => ?_⟩
  obtain ⟨x,m,k⟩ := d.2 _ p
  exact ⟨_,link_combine.mpr (.inr m),k⟩

theorem at_zero (p : PowerSet (old omega) y) : Iterate (old (ordinal zero)) y := by
  have start : Path (old empty) := fun _ _ ⟨_,h,_⟩ => (no_empty _ h).elim
  apply extend_path start
  exact ⟨fun _ => p,fun _ s => (no_empty _ ((eqv_old.mpr ordinal_zero).1.push s.here)).elim⟩

theorem at_next (p : Iterate i x) (step : Success i j) (h : PowerSet x y) :
    Iterate j y := by
  obtain ⟨g,t,m⟩ := p
  apply extend_path t
  refine ⟨fun e => (no_empty _ (e.1.push step.here)).elim,?_⟩
  exact fun _ q => ⟨x,m.change (step.before q) (.refl _),h⟩

theorem iterate_ordinal : ∀ n y, Iterate (old (ordinal n)) y ↔ Layer n y := by
  apply Attach.every (fun n => ∀ y, Iterate (old (ordinal n)) y ↔ Layer n y)
  · exact fun _ => ⟨fun ⟨_,t,m⟩ => (t _ _ m).1 (eqv_old.mpr ordinal_zero),at_zero⟩
  intro k ih y
  constructor
  · rintro ⟨g,t,m⟩
    obtain ⟨x,l,p⟩ := (t _ _ m).2 _ (old_success (ordinal_next k))
    exact ⟨x,(ih _).mp ⟨_,t,l⟩,p⟩
  rintro ⟨x,p,h⟩
  exact at_next ((ih _).mpr p) (old_success (ordinal_next k)) h

theorem num {i : Value} (h : Inside i (old omega)) : ∃ n, Eqv i (old (ordinal n)) := by
  obtain ⟨p,q⟩ := in_old.mp h
  obtain ⟨n,t⟩ := (in_omega _).mp q
  exact ⟨n,(from_body p).trans (eqv_old.mpr t)⟩

theorem Iterate.change (p : Iterate i x) (e : Eqv i j) (h : Eqv x y) : Iterate j y := by
  obtain ⟨g,t,m⟩ := p
  exact ⟨g,t,m.change e h⟩

theorem iterate_function (em : Cases) : FunctionalOn (old omega) Iterate := by
  constructor
  · intro i h
    obtain ⟨n,t⟩ := num h
    obtain ⟨y,p⟩ := layer_exists em n
    exact ⟨y,((iterate_ordinal _ _).mpr p).change t.symm (.refl _)⟩
  intro i h y z p q
  obtain ⟨n,t⟩ := num h
  exact layer_unique em ((iterate_ordinal n y).mp (p.change t (.refl _)))
    ((iterate_ordinal n z).mp (q.change t (.refl _)))

def ContainsOutputs (a : Value) (R : Rel) (b : Value) :=
  ∀ i, Inside i a → ∃ y, R i y ∧ Inside y b

theorem no_bound_on_iterates : ¬∃ b, ContainsOutputs (old omega) Iterate b := by
  rintro ⟨b,h⟩
  apply no_layers b
  intro n
  obtain ⟨y,t,m⟩ := h _ (old_inside.mpr (ordinal_mem n))
  exact ⟨y,(iterate_ordinal n y).mp t,m⟩

end ReasonProblem.Diagrams.Extended
