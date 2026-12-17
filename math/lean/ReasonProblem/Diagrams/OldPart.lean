import ReasonProblem.Diagrams.BoundedTests

/-! An extension retains each old diagram and all its members. Its old
substructure need not have a selected embedding function. Bounded formulas
transfer through this relation. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D V : Type} {E M : D → D → Prop}

def Extensional (M : D → D → Prop) :=
  ∀ x y, SameIn M x y → ∀ z, M x z ↔ M y z

structure OldPart (E M : D → D → Prop) where
  copy : Name → D → Prop
  total : ∀ a, ∃ x, copy a x
  rename : ∀ {a b x}, copy a x → a ≈ᵈ b → copy b x
  same : ∀ {a b x y}, copy a x → copy b y → (E x y ↔ a ≈ᵈ b)
  member : ∀ {a b x y}, copy a x → copy b y → (M x y ↔ a ∈ᵈ b)
  closed : ∀ {a x}, copy a x → ∀ z, M z x → ∃ b, b ∈ᵈ a ∧ copy b z

namespace OldPart
variable (B : OldPart E M) {a b : Name} {x y w p : D}

theorem carries (h : B.copy a x) (k : B.copy b y) (e : a ≈ᵈ b) :
    SameIn M x y := by
  intro z
  constructor
  · intro m
    obtain ⟨u,r,t⟩ := B.closed h _ m
    exact (B.member t k).mpr (e.right r)
  intro m
  obtain ⟨u,r,t⟩ := B.closed k _ m
  exact (B.member t h).mpr (e.symm.right r)

theorem transfer {φ : Formula V} (limited : Limited φ) (ρ : V → D) (δ : V → Name)
    (k : ∀ i, B.copy (δ i) (ρ i)) :
    Holds E M φ ρ ↔ Holds Same Member φ δ := by
  have extend {W : Type} {f : W → D} {g : W → Name} (s : ∀ i, B.copy (g i) (f i))
      {d y} (t : B.copy d y) : ∀ i, B.copy (place g d i) (place f y i) := by
    rintro (_|i)
    · exact t
    exact s i
  induction limited with
  | equal i j => exact B.same (k i) (k j)
  | member i j => exact B.member (k i) (k j)
  | bot => exact Iff.rfl
  | and _ _ h g => exact and_congr (h _ _ k) (g _ _ k)
  | or _ _ h g => exact or_congr (h _ _ k) (g _ _ k)
  | imp _ _ h g => exact imp_congr (h _ _ k) (g _ _ k)
  | ex i _ ih =>
    constructor
    · rintro ⟨y,p,q⟩
      obtain ⟨u,t,v⟩ := B.closed (k i) y p
      exact ⟨u,t,(ih _ _ (extend k v)).mp q⟩
    rintro ⟨u,p,q⟩
    obtain ⟨y,v⟩ := B.total u
    exact ⟨y,(B.member v (k i)).mpr p,(ih _ _ (extend k v)).mpr q⟩
  | all i _ ih =>
    constructor
    · intro h u p
      obtain ⟨y,v⟩ := B.total u
      exact (ih _ _ (extend k v)).mp (h y ((B.member v (k i)).mpr p))
    intro h y p
    obtain ⟨u,t,v⟩ := B.closed (k i) y p
    exact (ih _ _ (extend k v)).mpr (h u t)

theorem standard (h : B.copy omega w) (x : D) :
    M x w ↔ ∃ n, B.copy (ordinal n) x := by
  constructor
  · intro j
    obtain ⟨v,m,t⟩ := B.closed h _ j
    obtain ⟨n,r⟩ := (in_omega v).mp m
    exact ⟨n,B.rename t r⟩
  rintro ⟨n,t⟩
  exact (B.member t h).mpr (ordinal_mem n)

theorem empty_at (h : B.copy (ordinal zero) x) (z : D) : ¬M z x := by
  intro m
  obtain ⟨v,t,_⟩ := B.closed h _ m
  exact empty_set _ (ordinal_zero.right t)

theorem successor (ex : Extensional M) {n : Count} (h : B.copy (ordinal n) x)
    (k : B.copy (ordinal (next n)) y) (z : D) :
    M z y ↔ M z x ∨ SameIn M z x := by
  constructor
  · intro m
    obtain ⟨u,t,r⟩ := B.closed k _ m
    exact ((ordinal_next n _).mp t).imp (B.member r h).mpr (B.carries r h)
  rintro (m|e)
  · obtain ⟨u,t,r⟩ := B.closed h _ m
    exact (B.member r k).mpr ((ordinal_next _ _).mpr (.inl t))
  exact (ex _ _ e y).mpr ((B.member h k).mpr ((ordinal_next _ _).mpr (.inr (.refl _))))

end OldPart

def HasPower (M : D → D → Prop) (w p : D) :=
  ∀ x, M x p ↔ ∀ z, M z x → M z w

theorem OldPart.available (B : OldPart E M) {w p : D}
    (h : B.copy omega w) (k : HasPower M w p)
    {s : Bit} {x : D} (e : B.copy (segment s) x) :
    M x p ∧ ∀ n y, B.copy (ordinal n) y → (M y x ↔ s n) := by
  refine ⟨(k _).mpr ?_,fun n _ t => (B.member t e).trans (in_segment s n)⟩
  intro z m
  obtain ⟨u,g,r⟩ := B.closed e _ m
  obtain ⟨n,_,t⟩ := (assembled _ _ _).mp g
  exact (B.standard h z).mpr ⟨n,B.rename r t⟩

end ReasonProblem.Diagrams.Coding
