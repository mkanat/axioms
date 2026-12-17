import ReasonProblem.Diagrams.Faithful

/-! A code is a predicate on numeral writings. Incidence and the numeral trace
are two fixed source formulas with given parameters. We translate them into
tests in the pure set language. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D O I V : Type} {E M : D → D → Prop} {F : Frame E M O I}

structure Presentation (F : Frame E M O I) (V : Type) where
  names : Bit → D → Prop
  onto : ∀ y, ∃ s, names s y
  congruent : ∀ s x y, names s x → (∀ z, M z x ↔ M z y) → names s y
  agrees : ∀ s x y, names s x → names s y → ∀ z, M x z ↔ M y z
  params : V → Bit
  slots : V → I
  available : ∀ i, F.reads (params i) (F.env (slots i))
  incidence : Query O Empty (Option (Option V))
  trace : Query O (Option Empty) (Option V)
  incident : ∀ s c y, names c y →
    (Eval F.source incidence Empty.elim (place (place params c) s) ↔ ∃ x, names s x ∧ M x y)
  trace_at : ∀ s x, names s x → M x F.p → ∀ n z, F.num n z →
    (Eval F.source trace (place Empty.elim n) (place params s) ↔ M z x)

namespace Presentation
variable (A : Presentation F V)

def up3 (v : I) : Triple I := some (some (some v))
def first : Triple I := none
def second : Triple I := some none
def third : Triple I := some (some none)

def lookup (t : Triple I) : Formula (Triple I) :=
  translate F.lang A.incidence up3 Empty.elim
    (place (place (fun v => up3 (A.slots v)) t) first)

def digit : Formula (Option (Triple I)) :=
  translate F.lang A.trace (raise up3) (place Empty.elim none)
    (place (fun v => some (up3 (A.slots v))) (some first))

def both_ways {W : Type} (p q : Formula W) := Formula.and (.imp p q) (.imp q p)

def compareDigits : Formula (Triple I) :=
  .all (.imp (.member none (some (up3 F.lang.naturals)))
    (both_ways A.digit (.member none (some second))))

def real : Formula (Triple I) :=
  .and (.member first (up3 F.lang.predicates)) (.and (A.lookup third) A.compareDigits)

def assigns (b s x : D) : Triple I → D := put3 F.env s x b

theorem lookup_iff (b s x : D) (t : Triple I) {u v : Bit}
    (p : F.reads u s) (q : F.reads v (assigns (F := F) b s x t)) {y : D} (r : A.names v y) :
    Holds E M (A.lookup t) (assigns (F := F) b s x) ↔ ∃ a, A.names u a ∧ M a y := by
  refine Iff.trans ?_ (A.incident u v y r)
  apply F.truth
  · exact fun _ => rfl
  · exact fun z => z.elim
  rintro (_|(_|i))
  · exact p
  · exact q
  exact A.available i

theorem digit_iff (b s x : D) {u : Bit} (p : F.reads u s)
    {a : D} (r : A.names u a) (h : M a F.p) {n : Count} {z : D} (g : F.num n z) :
    Holds E M A.digit (place (assigns (F := F) b s x) z) ↔ M z a := by
  refine Iff.trans ?_ (A.trace_at _ _ r h n z g)
  apply F.truth
  · exact fun _ => rfl
  · rintro (_|i)
    · exact g
    exact i.elim
  rintro (_|i)
  · exact p
  exact A.available i

theorem compare_iff (b s x : D) {u : Bit} (p : F.reads u s)
    {a : D} (r : A.names u a) (h : M a F.p) :
    Holds E M A.compareDigits (assigns (F := F) b s x) ↔
    ∀ z, M z F.w → (M z a ↔ M z x) := by
  constructor
  · intro k z m
    obtain ⟨n,g⟩ := (F.standard _).mp m
    have t := k z m
    exact (A.digit_iff b s x p r h g).symm.trans ⟨t.1,t.2⟩
  intro k z m
  have w : M z F.w := m
  obtain ⟨n,g⟩ := (F.standard _).mp w
  have t := (A.digit_iff b s x p r h g).trans (k z w)
  exact ⟨t.mp,t.mpr⟩

end Presentation

end ReasonProblem.Diagrams.Coding
