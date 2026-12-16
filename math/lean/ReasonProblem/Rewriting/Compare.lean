import ReasonProblem.Rewriting.Fractions

/-! A check on a finite spelling. It suffices to examine every name
that occurs in either of the two terms, even when the vocabulary
itself is not given by a list. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

open Ratio CollectionRatioSyntax

def scan (p : I → Bool) : Term I → Bool
  | .point j => p j
  | .joint x y => scan p x || scan p y

theorem scan_iff (p : I → Bool) (x : Term I) :
    scan p x = true ↔ ∃ i, Occurs i x ∧ p i = true := by
  induction x with
  | point j =>
    refine ⟨fun h => ⟨j,rfl,h⟩,?_⟩
    rintro ⟨i,e,h⟩
    exact (show j = i from e) ▸ h
  | joint l r a b =>
    apply (one_iff _ _).trans
    constructor
    · rintro (h|h)
      · obtain ⟨i,e,k⟩ := a.mp h
        exact ⟨_,.inl e,k⟩
      obtain ⟨i,e,k⟩ := b.mp h
      exact ⟨_,.inr e,k⟩
    rintro ⟨i,(h|h),e⟩
    · exact .inl (a.mpr ⟨i,h,e⟩)
    exact .inr (b.mpr ⟨i,h,e⟩)

variable [DecidableEq I]

def enough (x y : Term I) :=
  !scan (fun i => !Ratio.test (portion i x) (portion i y)) x

theorem occurs_or_not (i : I) (t : Term I) : Occurs i t ∨ ¬Occurs i t := by
  induction t with
  | point j => exact Decidable.em (j = i)
  | joint _ _ a b =>
    rcases a with h|h
    · exact .inl (.inl h)
    rcases b with k|k
    · exact .inl (.inr k)
    exact .inr (fun f => Or.elim f h k)

theorem enough_iff (x y : Term I) :
    enough x y = true ↔ ∀ i, portion i x ≤ᵣ portion i y := by
  apply (negate_iff _).trans
  constructor
  · intro h i
    apply Ratio.Le.of_not_lt
    intro t
    have pos := (bottom _).then_lt t
    apply h
    apply (scan_iff _ _).mpr
    refine ⟨i,?_,(negate_iff _).mpr (fun v => t.not_le ((test_iff _ _).mp v))⟩
    exact (occurs_or_not i x).resolve_right fun k => pos.not_le (absent k).1
  intro h k
  obtain ⟨i,_,f⟩ := (scan_iff _ _).mp k
  exact (negate_iff _).mp f ((test_iff _ _).mpr (h i))

def equivalent (t u : Term I) := enough t u && enough u t

theorem equivalent_iff (t u : Term I) : equivalent t u = true ↔ Regroup t u := by
  apply (both_iff _ _).trans
  apply (and_congr (enough_iff t u) (enough_iff u t)).trans
  exact ⟨fun h => complete (fun i => ⟨h.1 i,h.2 i⟩),
    fun h => ⟨fun i => (invariant h i).1,fun i => (invariant h i).2⟩⟩

def parts : Term I → Prop
  | .point _ => True
  | .joint l r => Legal l ∧ Legal r ∧ ¬Regroup l r

omit [DecidableEq I] in
theorem pieces (h : Legal t) : parts t := by
  cases h with
  | single => exact trivial
  | group a b c => exact ⟨a,b,c⟩

omit [DecidableEq I] in
theorem branch (t u : Term I) : Legal (joint t u) ↔ Legal t ∧ Legal u ∧ ¬Regroup t u :=
  ⟨pieces,fun h => .group h.1 h.2.1 h.2.2⟩

def legal : Term I → Bool
  | .point _ => true
  | .joint l r => legal l && legal r && !equivalent l r

theorem legal_iff (x : Term I) : legal x = true ↔ Legal x := by
  induction x with
  | point i => exact ⟨fun _ => .single i,fun _ => rfl⟩
  | joint x y l r =>
    apply (both_iff _ _).trans
    apply (and_congr ((both_iff _ _).trans (and_congr l r))
      ((negate_iff _).trans (not_congr (equivalent_iff x y)))).trans
    refine ⟨fun ⟨⟨a,b⟩,c⟩ => .group a b c,?_⟩
    intro h
    have f := (branch _ _).mp h
    exact ⟨⟨f.1,f.2.1⟩,f.2.2⟩

def normalize : Term I → Term I
  | .point i => point i
  | .joint l r =>
    let a := normalize l
    let b := normalize r
    if equivalent a b then a else joint a b

theorem normalized (x : Term I) : Regroup x (normalize x) ∧ Legal (normalize x) := by
  induction x with
  | point i => exact ⟨.refl _,.single _⟩
  | joint l r h g =>
    have e := Regroup.inside h.1 g.1
    rw [normalize]
    by_cases f : equivalent (normalize l) (normalize r) = true
    · rw [ite_eq_left f]
      exact ⟨e.trans ((Regroup.inside (.refl _) ((equivalent_iff _ _).mp f).symm).trans
        (.keep _)),h.2⟩
    rw [ite_eq_right f]
    exact ⟨e,.group h.2 g.2 (mt (equivalent_iff _ _).mpr f)⟩

end ReasonProblem.Rewriting
