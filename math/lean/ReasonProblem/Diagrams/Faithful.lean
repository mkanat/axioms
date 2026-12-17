import ReasonProblem.Diagrams.Translation

/-! A faithful set interpretation of the two input sorts. Number
representatives and predicate representatives are relations. No function
selecting any representatives is assumed. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D O I N V W : Type} {E M : D → D → Prop}

structure Frame (E M : D → D → Prop) (O I : Type) where
  lang : Language I O
  env : I → D
  source : Law O
  num : Count → D → Prop
  numbers : ∀ n, ∃ x, num n x
  standard : ∀ x, M x (env lang.naturals) ↔ ∃ n, num n x
  compatible : ∀ n x y, num n x → num n y → ∀ z, M x z ↔ M y z
  subsets : ∀ x, M x (env lang.predicates) →
    ∀ y, M y x → M y (env lang.naturals)
  full : ∀ s : Bit, ∃ x, M x (env lang.predicates) ∧
    ∀ n y, num n y → (M y x ↔ s n)
  arithmetic : ∀ o i j k x y z, num i x → num j y → num k z →
    (Holds E M (lang.text o) (put3 env x y z) ↔ source o i j k)

namespace Frame
variable (F : Frame E M O I)

def w := F.env F.lang.naturals
def p := F.env F.lang.predicates
def reads (s : Bit) (x : D) := M x F.p ∧ ∀ n y, F.num n y → (M y x ↔ s n)

theorem extract (x : D) (m : M x F.p) : ∃ s, F.reads s x := by
  refine ⟨fun n => ∃ y, F.num n y ∧ M y x,m,fun n y t => ?_⟩
  exact ⟨fun k => ⟨_,t,k⟩,fun ⟨u,v,k⟩ => (F.compatible _ _ _ v t x).mp k⟩

theorem reads_same {s : Bit} {x y : D} (t : F.reads s x) (k : F.reads s y) :
    ∀ z, M z x ↔ M z y := by
  intro z
  have agree : M z F.w → (M z x ↔ M z y) := by
    intro m
    obtain ⟨n,h⟩ := (F.standard _).mp m
    exact (t.2 _ _ h).trans (k.2 _ _ h).symm
  exact ⟨fun h => (agree (F.subsets _ t.1 _ h)).mp h,
    fun h => (agree (F.subsets _ k.1 _ h)).mpr h⟩

def Assign {A J : Type} (r : A → D → Prop) (σ : J → A) (ρ : W → D) (m : J → W) :=
  ∀ i, r (σ i) (ρ (m i))

theorem Assign.up {A J : Type} {r : A → D → Prop} {σ : J → A}
    {ρ : W → D} {m : J → W} (h : Assign r σ ρ m) (z : D) :
    Assign r σ (place ρ z) (raise m) := fun _ => h _

theorem Assign.more {A J : Type} {r : A → D → Prop} {σ : J → A}
    {ρ : W → D} {m : J → W} (h : Assign r σ ρ m) {x : A} {z : D} (t : r x z) :
    Assign r (place σ x) (place ρ z) (liftVar m) := by
  rintro (_|i)
  · exact t
  exact h i

theorem bound {ρ : W → D} {c : I → W} (base : Assign Eq F.env ρ c) (z : D) (slot : I) :
    Holds E M (.member none (some (c slot))) (place ρ z) ↔ M z (F.env slot) := by
  change M z (ρ (c slot)) ↔ _
  rw [← base slot]

theorem truth (q : Query O N V) (ρ : W → D) (c : I → W)
    (n : N → W) (v : V → W) (σ : N → Count) (δ : V → Bit)
    (base : Assign Eq F.env ρ c) (h : Assign F.num σ ρ n) (k : Assign F.reads δ ρ v) :
    Holds E M (translate F.lang q c n v) ρ ↔ Eval F.source q σ δ := by
  induction q generalizing W with
  | atom o i j l =>
    apply (renamed E M (F.lang.text o) (put3 c (n i) (n j) (n l)) ρ
      (put3 F.env (ρ (n i)) (ρ (n j)) (ρ (n l))) ?_).trans
    · exact F.arithmetic _ _ _ _ _ _ _ (h i) (h j) (h l)
    rintro (_|(_|(_|u)))
    · rfl
    · rfl
    · rfl
    exact (base u).symm
  | bit s i => exact (k s).2 _ _ (h i)
  | bot => exact Iff.rfl
  | and _ _ f g => exact and_congr (f _ _ _ _ _ _ base h k) (g _ _ _ _ _ _ base h k)
  | or _ _ f g => exact or_congr (f _ _ _ _ _ _ base h k) (g _ _ _ _ _ _ base h k)
  | imp _ _ f g => exact imp_congr (f _ _ _ _ _ _ base h k) (g _ _ _ _ _ _ base h k)
  | exN _ ih =>
    constructor
    · rintro ⟨z,m,t⟩
      obtain ⟨i,e⟩ := (F.standard _).mp ((F.bound base z _).mp m)
      exact ⟨i,(ih _ _ _ _ _ _ (base.up z) (h.more e) (k.up z)).mp t⟩
    rintro ⟨i,t⟩
    obtain ⟨z,e⟩ := F.numbers i
    exact ⟨z,(F.bound base z _).mpr ((F.standard _).mpr ⟨_,e⟩),
      (ih _ _ _ _ _ _ (base.up z) (h.more e) (k.up z)).mpr t⟩
  | allN _ ih =>
    constructor
    · intro f i
      obtain ⟨z,e⟩ := F.numbers i
      have m := (F.standard _).mpr ⟨_,e⟩
      exact (ih _ _ _ _ _ _ (base.up z) (h.more e) (k.up z)).mp
        (f z ((F.bound base z _).mpr m))
    intro f z m
    obtain ⟨i,e⟩ := (F.standard z).mp ((F.bound base z _).mp m)
    exact (ih _ _ _ _ _ _ (base.up z) (h.more e) (k.up z)).mpr (f i)
  | exP _ ih =>
    constructor
    · rintro ⟨z,m,t⟩
      obtain ⟨s,e⟩ := F.extract z ((F.bound base z _).mp m)
      exact ⟨s,(ih _ _ _ _ _ _ (base.up z) (h.up z) (k.more e)).mp t⟩
    rintro ⟨s,t⟩
    obtain ⟨z,e⟩ := F.full s
    exact ⟨z,(F.bound base z _).mpr e.1,
      (ih _ _ _ _ _ _ (base.up z) (h.up z) (k.more e)).mpr t⟩
  | allP _ ih =>
    constructor
    · intro f s
      obtain ⟨z,e⟩ := F.full s
      exact (ih _ _ _ _ _ _ (base.up z) (h.up z) (k.more e)).mp (f z ((F.bound base z _).mpr e.1))
    intro f z m
    obtain ⟨s,e⟩ := F.extract z ((F.bound base z _).mp m)
    exact (ih _ _ _ _ _ _ (base.up z) (h.up z) (k.more e)).mpr (f s)

end Frame

end ReasonProblem.Diagrams.Coding
