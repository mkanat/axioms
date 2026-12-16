import ReasonProblem.Requirements
import Mathlib.Algebra.GCDMonoid.FinsetLemmas
import Mathlib.NumberTheory.Divisors

namespace ReasonProblem.GCD

abbrev Positive := {x : ℕ // x ≠ 0}
abbrev Menu := Finset Positive

def period (s : Menu) : ℕ := s.lcm Subtype.val

theorem nonzero (s : Menu) : period s ≠ 0 :=
  Finset.lcm_ne_zero_iff.mpr fun q _ => q.property

def queries (s : Menu) (x : Positive) (q : s) := Nat.gcd x.val q.val.val
def summary (s : Menu) (x : Positive) := Nat.gcd x.val (period s)

theorem recover {s : Menu} (x : Positive) (q : s) :
    Nat.gcd (summary s x) q.val.val = queries s x q := by
  have h : q.val.val ∣ period s := Finset.dvd_lcm q.property
  rw [summary,Nat.gcd_assoc,Nat.gcd_eq_right h]
  rfl

theorem same {s : Menu} {x y : Positive} :
    queries s x = queries s y ↔ summary s x = summary s y := by
  constructor
  · intro h
    by_cases ne : s.Nonempty
    · apply Nat.eq_of_factorization_eq
        (Nat.gcd_pos_of_pos_left _ (Nat.pos_of_ne_zero x.property)).ne'
        (Nat.gcd_pos_of_pos_left _ (Nat.pos_of_ne_zero y.property)).ne'
      intro p
      obtain ⟨q,hq,eq⟩ := s.exists_mem_eq_sup ne (fun q => q.val.factorization p)
      have e := congrArg (fun z : ℕ => z.factorization p) (congrFun h ⟨q,hq⟩)
      have m : (period s).factorization p = q.val.factorization p :=
        (Finset.factorization_lcm (s := s) (f := Subtype.val) (fun q _ => q.property) p).trans eq
      simp only [queries,Nat.factorization_gcd x.property q.property,
        Nat.factorization_gcd y.property q.property,Finsupp.inf_apply] at e
      simpa only [summary,Nat.factorization_gcd x.property (nonzero s),
        Nat.factorization_gcd y.property (nonzero s),Finsupp.inf_apply,m] using e
    · simp [summary,period,Finset.not_nonempty_iff_eq_empty.mp ne]
  · intro eq
    funext q
    rw [← recover,← recover,eq]

theorem criterion {M : Type} (s : Menu) (keep : Positive → M) :
    Enough (exactGoal (queries s)) keep ↔
      ∀ x y, keep x = keep y → summary s x = summary s y := by
  simp only [row,same]

/-- This comparison includes retained data of any type, including
infinite types. There is no restriction on how the data were produced. -/
theorem easier (s t : Menu) :
    (∀ (M : Type) (keep : Positive → M),
      Enough (exactGoal (queries t)) keep → Enough (exactGoal (queries s)) keep) ↔
    period s ∣ period t := by
  constructor
  · intro h
    have ok := (criterion s _).mp (h ℕ (summary t) ((criterion t _).mpr (fun _ _ e => e)))
    let x : Positive := ⟨period t,nonzero t⟩
    let y : Positive := ⟨period t * period s,mul_ne_zero (nonzero t) (nonzero s)⟩
    have eq := ok x y (by simp [summary,x,y,Nat.gcd_eq_right (dvd_mul_right (period t) (period s))])
    have d := Nat.gcd_dvd_left (period t) (period s)
    change Nat.gcd (period t) (period s) = Nat.gcd (period t * period s) (period s) at eq
    rwa [eq,Nat.gcd_eq_right (dvd_mul_left (period s) (period t))] at d
  · intro dvd M keep h
    apply (criterion s keep).mpr
    intro x y eq
    have g := congrArg (fun z => Nat.gcd z (period s)) ((criterion t keep).mp h x y eq)
    simpa only [summary,Nat.gcd_assoc,Nat.gcd_eq_right dvd] using g

theorem count (s : Menu) (k : ℕ) :
    Fits (exactGoal (queries s)) k ↔ (period s).divisors.card ≤ k := by
  let D := (period s).divisors
  let rep (d : D) : Positive := ⟨d.val,ne_zero_of_dvd_ne_zero
    (nonzero s) (Nat.mem_divisors.mp d.property).1⟩
  have right (d : D) : summary s (rep d) = d.val :=
    Nat.gcd_eq_left (Nat.mem_divisors.mp d.property).1
  constructor
  · rintro ⟨keep,ok⟩
    have inj : Function.Injective (keep ∘ rep) := by
      intro a b eq
      apply Subtype.ext
      rw [← right,← right]
      exact (criterion s keep).mp ok _ _ eq
    simpa [D] using Fintype.card_le_of_injective _ inj
  · intro le
    have h : Fintype.card D ≤ k := by simpa [D] using le
    let keep (x : Positive) : Fin k := Fin.castLE h (Fintype.equivFin D
      ⟨summary s x,Nat.mem_divisors.mpr ⟨Nat.gcd_dvd_right _ _,nonzero s⟩⟩)
    refine ⟨keep,(criterion s _).mpr ?_⟩
    intro x y eq
    let d (x : Positive) : D := ⟨summary s x,Nat.mem_divisors.mpr ⟨Nat.gcd_dvd_right _ _,nonzero s⟩⟩
    have key : d x = d y := (Fintype.equivFin D).injective
      (Fin.ext (congrArg (fun z : Fin k => z.val) eq))
    exact congrArg Subtype.val key

def sixTen : Menu := {⟨6,by decide⟩,⟨10,by decide⟩}
theorem example_menu (k : ℕ) :
    Fits (exactGoal (queries sixTen)) k ↔ 8 ≤ k := by
  rw [count,show (period sixTen).divisors.card = 8 by decide]

theorem required {s : Menu} {M : Type} [Fintype M] {reach : Positive → M → Prop}
    {finish : M → s → ℕ → Prop} (ok : Solves (exactGoal (queries s)) reach finish) :
    (period s).divisors.card ≤ Fintype.card M :=
  (count ..).mp ok.finite

end ReasonProblem.GCD
