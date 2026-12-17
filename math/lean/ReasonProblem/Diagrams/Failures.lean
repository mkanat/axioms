import ReasonProblem.Diagrams.ChoiceGraph
import ReasonProblem.Diagrams.Diagonal

/-! Two specific instances in the pure first-order language, with the input a
power set of the old natural numbers. One is bounded Separation. The other
takes the exact image under singleton formation. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {x a b w : Value} {X : Name}

def Keeps (a : Value) (P : Value → Prop) (b : Value) :=
  ∀ x, Inside x b ↔ Inside x a ∧ P x

theorem separate_old (a : Name) {P : Value → Prop} (h : RespectsValue P) :
    ∃ b, Keeps (old a) P b := by
  let Q := fun x => P (old x)
  have stable : Respects Q := fun e => h (eqv_old.mpr e)
  refine ⟨old (separate a Q),fun x => ?_⟩
  constructor
  · intro m
    obtain ⟨p,q⟩ := in_old.mp m
    obtain ⟨k,e⟩ := (separation _ stable _).mp q
    exact ⟨in_old.mpr ⟨p,k⟩,h (from_body p).symm e⟩
  rintro ⟨m,t⟩
  obtain ⟨p,q⟩ := in_old.mp m
  exact in_old.mpr ⟨p,(separation _ stable _).mpr ⟨q,h (from_body p) t⟩⟩

theorem old_part (h : NoEmpty a) (m : Inside (old X) a) : X ∈ᵈ a.body := by
  rcases (listed h).mp m with ⟨v,p,e⟩|k
  · exact (e.2.new (point_data (y := a) p).1).elim
  exact old_inside.mp k

theorem in_powers (p : PowerSet (old omega) w) (h : Includes X omega) :
    Inside (old X) w := (p _).mpr fun _ m => (sub_old.mpr h).push m

theorem remove_empty (em : Cases) (p : PowerSet (old omega) w) :
    ¬∃ b, Keeps w (fun x => ∃ z, Inside z x) b := by
  rintro ⟨b,k⟩
  have h : NoEmpty b := by
    intro m
    obtain ⟨z,e⟩ := ((k _).mp m).2
    exact no_empty _ e
  apply no_bound (merge b.body (pair empty empty))
  intro X t
  apply (in_merge _ _ _).mpr
  rcases em (∃ z, z ∈ᵈ X) with ⟨z,e⟩|none
  · exact .inl (old_part h ((k _).mpr ⟨in_powers p t,old z,old_inside.mpr e⟩))
  have same : X ≈ᵈ empty :=
    extensionality.mpr fun z => ⟨fun m => (none ⟨z,m⟩).elim,fun m => (empty_set _ m).elim⟩
  exact .inr (same.symm.left (mem_left _ _))

def nonemptyFormula : Formula (Option Empty) := .ex (.member none (some none))

theorem no_separation (em : Cases) : ¬Coding.Separates Eqv Inside := by
  intro sep
  obtain ⟨w,p⟩ := power_set em (old omega)
  exact remove_empty em p (sep Empty nonemptyFormula Empty.elim w)

def singletonFormula : Formula (Option (Option Empty)) :=
  .all (.and (.imp (.member none (some none)) (.equal none (some (some none))))
    (.imp (.equal none (some (some none))) (.member none (some none))))

def Applies (p : Formula (Option (Option Empty))) (x y : Value) :=
  Holds Eqv Inside p (place (place Empty.elim x) y)

theorem is_single (x y : Value) : Applies singletonFormula x y ↔ Single x y :=
  ⟨fun h z => ⟨(h z).1,(h z).2⟩,fun h z => ⟨(h z).mp,(h z).mpr⟩⟩

def FunctionalOn (a : Value) (R : Rel) :=
  (∀ x, Inside x a → ∃ y, R x y) ∧
  ∀ x, Inside x a → ∀ y z, R x y → R x z → Eqv y z

def ExactImage (a : Value) (R : Rel) (b : Value) :=
  ∀ y, Inside y b ↔ ∃ x, Inside x a ∧ R x y

theorem singleton_function (em : Cases) (a : Value) :
    FunctionalOn a (Applies singletonFormula) := by
  constructor
  · intro x _
    obtain ⟨b,h,_⟩ := once x
    exact ⟨b,(is_single _ _).mpr h⟩
  intro x _ u v h k
  exact (ext em).mpr fun z => ((is_single _ _).mp h z).trans ((is_single _ _).mp k z).symm

theorem no_singletons (p : PowerSet (old omega) w) :
    ¬∃ b, ExactImage w (Applies singletonFormula) b := by
  rintro ⟨b,k⟩
  have h : NoEmpty b := by
    intro m
    obtain ⟨x,_,e⟩ := (k _).mp m
    exact no_empty x (((is_single _ _).mp e x).mpr (.refl _))
  apply no_bound (union b.body)
  intro X t
  have one : Single (old X) (old (pair X X)) :=
    fun z => (old_pair X X z).trans ⟨fun e => e.elim id id,Or.inl⟩
  exact (in_union _ _).mpr ⟨pair X X,old_part h ((k _).mpr
    ⟨_,in_powers p t,(is_single _ _).mpr one⟩),mem_left _ _⟩

end ReasonProblem.Diagrams.Extended
