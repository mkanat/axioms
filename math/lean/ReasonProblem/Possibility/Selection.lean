import ReasonProblem.Possibility.Separation
import ReasonProblem.Completions

/-! Choice of a table of answers for an arbitrary finitely satisfiable
family of requirements. This is a proof over all completions. Even the
first branch can involve an infinite question. -/
namespace ReasonProblem.Possibility.Selection
open ReasonSpace.Paper Filter Completions
noncomputable section
open Classical

variable {J T : Type} [Fintype J] {D : T → Laws J → Prop}

def Fits (D : T → Laws J → Prop) (C : Laws J → Prop) :=
  ∀ ds : List T, ∃ t, C t ∧ ∀ d ∈ ds, D d t

abbrev Part (D : T → Laws J → Prop) := {C // Fits D C}

/-- At least one answer preserves the ability to meet any finite list
of demands. Otherwise joining two finite obstructions refutes the premise. -/
theorem split (c : Part D) (P : Laws J → Prop) :
    Fits D (fun t => c.val t ∧ P t) ∨ Fits D (fun t => c.val t ∧ ¬P t) := by
  by_cases h : Fits D (fun t => c.val t ∧ P t)
  · exact .inl h
  unfold Fits at h
  obtain ⟨ds,bad⟩ := not_forall.mp h
  right
  intro es
  obtain ⟨t,e,g⟩ := c.property (ds ++ es)
  refine ⟨t,⟨e,fun a => bad ⟨t,⟨e,a⟩,?_⟩⟩,?_⟩
  · exact fun _ m => g _ (List.mem_append_left _ m)
  exact fun _ m => g _ (List.mem_append_right _ m)

def refineBy (c : Part D) (P : Laws J → Prop) : Part D :=
  if h : Fits D (fun t => c.val t ∧ P t) then ⟨_,h⟩
  else ⟨_,(split c P).resolve_left h⟩

theorem keeps (c : Part D) (P : Laws J → Prop) (t : Laws J)
    (h : (refineBy c P).val t) : c.val t := by
  unfold refineBy at h
  split at h <;> exact h.1

theorem fixed (c : Part D) (P : Laws J → Prop) {t u : Laws J}
    (h : (refineBy c P).val t) (k : (refineBy c P).val u) : P t ↔ P u := by
  unfold refineBy at h k
  by_cases yes : Fits D (fun t => c.val t ∧ P t)
  · rw [dite_eq_left yes] at h k
    exact iff_of_true h.2 k.2
  rw [dite_eq_right yes] at h k
  exact iff_of_false h.2 k.2

variable (c : Part D) (f : ℕ → Option (Question J))

def test (q : Option (Question J)) (t : Laws J) :=
  q.elim True fun k => t.r k.p k.x k.y

def stage : ℕ → Part D
  | 0 => c
  | n+1 => refineBy (stage n) (test (f n))

theorem old {m n : ℕ} (le : m ≤ n) {t : Laws J} (k : (stage c f n).val t) :
    (stage c f m).val t := by
  induction n, le using Nat.le_induction with
  | base => exact k
  | succ _ _ ih => exact ih (keeps _ _ t k)

def candidate (n : ℕ) : Laws J := ((stage c f n).property []).choose

theorem chosen (n : ℕ) : (stage c f n).val (candidate c f n) :=
  ((stage c f n).property []).choose_spec.1

def table : Weak J := fun a x y => ∀ᶠ n in atTop, (candidate c f n).r a x y

variable (onto : Function.Surjective f)
include onto

theorem decided (a x y : W J) :
    ∀ᶠ n in atTop, ∀ t, (stage c f n).val t → (t.r a x y ↔ table c f a x y) := by
  by_cases ok : Ask a x y
  · obtain ⟨i,e⟩ := onto (some ⟨a,x,y,ok⟩)
    filter_upwards [eventually_ge_atTop (i+1)] with n hn t ht
    have E (m : ℕ) (hm : i+1 ≤ m) : t.r a x y ↔ (candidate c f m).r a x y := by
      have v := fixed (stage c f i) (test (f i)) (old c f hn ht) (old c f hm (chosen c f m))
      rw [e] at v
      exact v
    constructor
    · exact fun v => (eventually_ge_atTop (i+1)).mono fun m le => (E m le).mp v
    intro v
    obtain ⟨m,g,le⟩ := (v.and (eventually_ge_atTop (i+1))).exists
    exact (E m le).mpr g
  filter_upwards with _ t _
  apply iff_of_false (fun g => ok (t.domain g))
  intro g
  obtain ⟨n,h⟩ := g.exists
  exact ok ((candidate c f n).domain h)

theorem settles : Settles (candidate c f) (table c f) :=
  fun a x y => (decided c f onto a x y).mono fun n h => h _ (chosen c f n)

abbrev Triple (J : Type) := W J × W J × W J
def atTriple (r : Weak J) (q : Triple J) := r q.1 q.2.1 q.2.2

def Approximates (D : T → Laws J → Prop) (r : Weak J) :=
  ∀ (ds : List T) (qs : List (Triple J)), ∃ t : Laws J, (∀ d ∈ ds, D d t) ∧
    ∀ q ∈ qs, atTriple r q ↔ atTriple t.r q

theorem approximate : Approximates D (table c f) := by
  intro ds qs
  have h : ∀ᶠ n in atTop, ∀ q ∈ qs, ∀ t : Laws J, (stage c f n).val t →
      (atTriple t.r q ↔ atTriple (table c f) q) := by
    induction qs with
    | nil => simp
    | cons q qs ih =>
      filter_upwards [decided c f onto q.1 q.2.1 q.2.2,ih] with n new keep q' mem
      rcases List.mem_cons.mp mem with rfl | k
      · exact new
      exact keep _ k
  obtain ⟨n,k⟩ := h.exists
  obtain ⟨t,m,v⟩ := (stage c f n).property ds
  exact ⟨t,v,fun _ e => (k _ e t m).symm⟩

omit onto in
theorem select (h : Fits D (fun _ => True)) :
    ∃ (s : ℕ → Laws J) (r : Weak J), Settles s r ∧ Approximates D r := by
  obtain ⟨g,k⟩ := exists_surjective_nat (Option (Question J))
  let b : Part D := ⟨_,h⟩
  exact ⟨_,_,settles b g k,approximate b g k⟩

end
end ReasonProblem.Possibility.Selection
