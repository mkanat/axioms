import ReasonProof.FiniteLeaves

/-!
The effect of a proof can be checked along a prescribed order of questions.
Every assignment along that order ends in a finite conflict. There need not
be a bound valid for every assignment. This is reasoning in the proof only.
-/
namespace ReasonProof.StabilityRule
open ReasonSpace.Paper ReasonProblem ReasonProblem.Structural Completions
variable {J T : Type} [Fintype J] (D : T → Laws J → Prop)

theorem finite_cases (l : Bounds J) (ds : List T) (covers : ∀ d, d ∈ ds) :
    Refuted D l ↔ Conflict D l :=
  ⟨fun h => ⟨ds, fun s b a => sound D l h s b (fun d => a d (covers d))⟩, leaf D⟩

theorem finite_index [Fintype T] (l : Bounds J) : Refuted D l ↔ Conflict D l :=
  finite_cases D l Finset.univ.toList (fun _ => Finset.mem_toList.mpr (Finset.mem_univ _))

variable (f : ℕ → Option (Question J)) (a : ℕ → ℕ)

def branch : ℕ → Bounds J
  | 0 => []
  | n+1 => match f n with
    | none => branch n
    | some q => (q, a n)::branch n

theorem past {i j : ℕ} (le : i ≤ j) :
    branch f a i ⊆ branch f a j := by
  induction j, le using Nat.le_induction with
  | base => exact fun _ h => h
  | succ j _ ih =>
    rw [branch]
    cases f j
    · exact ih
    exact fun _ h => .tail _ (ih h)

def Closes :=
  ∀ ans : ℕ → ℕ, ∃ n, Conflict D (branch f ans n)

/-- Even if the splitting questions in the proof were chosen adaptively,
any enumeration that covers the questions works. -/
theorem closes (onto : Covers f) (h : Refuted D []) : Closes D f := by
  intro ans
  let P := fun l : Bounds J => ∀ i, l ⊆ branch f ans i → ∃ n, Conflict D (branch f ans n)
  have each : ∀ l, Refuted D l → P l := by
    refine invariant (positive D) (P := P) ?_
    intro l proof i ok
    rcases proof with ⟨ds, bad⟩|⟨q, next⟩
    · exact ⟨i, ds, fun s m => bad s (fun _ mem => m _ (ok mem))⟩
    obtain ⟨j, e⟩ := onto q
    apply next (ans j) (max i (j+1))
    intro p mem
    rcases List.mem_cons.mp mem with rfl|k
    · apply past f ans (le_max_right _ _)
      rw [branch, e]
      exact .head _
    exact past f ans (le_max_left _ _) (ok k)
  exact each [] h 0 (fun _ no => (List.not_mem_nil no).elim)

/-- If every branch closes, the initial case has a proof, even if some
questions were never considered. -/
theorem from_branches (h : Closes D f) : Refuted D [] := by
  by_contra openRoot
  let root : OpenCase D := ⟨[], openRoot⟩
  let answers := fun n => (f n).elim 0 (chooseBound D (stage D root f n))
  have eq (n : ℕ) : branch f answers n = (stage D root f n).val := by
    induction n with
    | zero => rfl
    | succ n ih =>
      rw [branch, stage, ih]
      unfold answers
      cases f n <;> rfl
  obtain ⟨n, bad⟩ := h answers
  rw [eq] at bad
  exact (stage D root f n).property (leaf D bad)

theorem branch_iff (onto : Covers f) : Refuted D [] ↔ Closes D f :=
  ⟨closes D f onto, from_branches D f⟩

/-- The end-to-end test. A single fixed order works for every family.
The order and all quantifiers over branches belong to the proof. -/
theorem criterion (onto : Covers f) (r : T → List (Entry J))
    (q : Question J) (a : Reply) :
    forces r q a ↔ (∃ s, completes r s) ∧
      ∀ b : Reply, b ≠ a → ∀ ans : ℕ → ℕ, ∃ n, ∃ ds : List (Option T),
        ∀ u ∈ choices (branch f ans n),
          ¬∃ G, Certifies G (u ++ ds.flatMap (withAnswer r q b)) := by
  refine (forces_iff r q a).trans (and_congr_right fun _ => ?_)
  apply forall_congr'
  intro b
  refine imp_congr_right fun _ => ?_
  exact (branch_iff _ f onto).trans
    (forall_congr' (fun _ => exists_congr (fun _ => leaf_iff _ _)))

end ReasonProof.StabilityRule
