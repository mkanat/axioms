import ReasonProblem.Diagrams.NoFaithful

/-! Describe codes by their domain and incidence formulas alone. The only
number clauses needed below are the empty set and successor equations. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def SameIn {D : Type} (M : D → D → Prop) (x y : D) := ∀ t, M t x ↔ M t y

variable {D O I V : Type} {E M : D → D → Prop} {F : Frame E M O I}

structure Ordinals (F : Frame E M O I) : Prop where
  start : ∀ z, F.num zero z → ∀ t, ¬M t z
  step : ∀ n x y, F.num n x → F.num (next n) y →
    ∀ t, M t y ↔ M t x ∨ SameIn M t x

structure Codes (F : Frame E M O I) (V : Type) where
  names : Bit → D → Prop
  onto : ∀ y, ∃ s, names s y
  congruent : ∀ s x y, names s x → SameIn M x y → names s y
  agrees : ∀ s x y, names s x → names s y → ∀ z, M x z ↔ M y z
  bits : ∀ s t, (∀ n, s n ↔ t n) → ∀ x, names s x → names t x
  params : V → Bit
  slots : V → I
  available : ∀ i, F.reads (params i) (F.env (slots i))
  domain : Query O Empty (Option V)
  incidence : Query O Empty (Option (Option V))
  valid : ∀ s, Eval F.source domain Empty.elim (place params s) ↔ ∃ x, names s x
  incident : ∀ s c y, names c y →
    (Eval F.source incidence Empty.elim (place (place params c) s) ↔ ∃ x, names s x ∧ M x y)

namespace Codes
variable (A : Codes F V) {s t u v : Bit} {x y : D} {n : Count}

def validCode (s : Bit) := Eval F.source A.domain Empty.elim (place A.params s)
def mem (s t : Bit) := Eval F.source A.incidence Empty.elim (place (place A.params t) s)
def identifies (s t : Bit) := ∀ r, A.mem r s ↔ A.mem r t

def isZero (s : Bit) := A.validCode s ∧ ∀ u, ¬A.mem u s
def isNext (s t : Bit) := A.validCode s ∧ A.validCode t ∧
  ∀ u, A.validCode u → (A.mem u t ↔ A.mem u s ∨ A.identifies u s)

theorem atName (p : A.names s x) (q : A.names t y) : A.mem s t ↔ M x y :=
  (A.incident s t y q).trans ⟨fun ⟨_,h,m⟩ => (A.agrees _ _ _ h p y).mp m,
    fun m => ⟨_,p,m⟩⟩

theorem identifies_iff (p : A.names s x) (q : A.names t y) :
    A.identifies s t ↔ SameIn M x y := by
  constructor
  · intro e z
    obtain ⟨r,h⟩ := A.onto z
    exact (A.atName h p).symm.trans ((e r).trans (A.atName h q))
  intro e r
  exact (A.incident _ _ _ p).trans
    ((exists_congr fun z => and_congr Iff.rfl (e z)).trans (A.incident _ _ _ q).symm)

theorem zero_iff (o : Ordinals F) (p : F.num zero x) :
    A.isZero s ↔ A.names s x := by
  constructor
  · rintro ⟨d,h⟩
    obtain ⟨u,t⟩ := (A.valid _).mp d
    apply A.congruent s _ _ t
    intro z
    obtain ⟨v,j⟩ := A.onto z
    exact ⟨fun e => (h v ((A.atName j t).mpr e)).elim,fun e => (o.start _ p _ e).elim⟩
  intro k
  refine ⟨(A.valid _).mpr ⟨_,k⟩,fun u m => ?_⟩
  obtain ⟨_,_,j⟩ := (A.incident _ _ _ k).mp m
  exact o.start _ p _ j

theorem next_iff (o : Ordinals F) (p : F.num n x) (q : F.num (next n) y)
    (h : A.names s x) : A.isNext s t ↔ A.names t y := by
  constructor
  · rintro ⟨_,d,k⟩
    obtain ⟨b,f⟩ := (A.valid _).mp d
    apply A.congruent _ _ _ f
    intro z
    obtain ⟨r,j⟩ := A.onto z
    refine (A.atName j f).symm.trans ((k r ((A.valid _).mpr ⟨_,j⟩)).trans ?_)
    exact (or_congr (A.atName j h) (A.identifies_iff j h)).trans (o.step _ _ _ p q z).symm
  intro g
  refine ⟨(A.valid _).mpr ⟨_,h⟩,(A.valid _).mpr ⟨_,g⟩,fun u d => ?_⟩
  obtain ⟨z,j⟩ := (A.valid _).mp d
  exact (A.atName j g).trans ((o.step _ _ _ p q z).trans
    (or_congr (A.atName j h).symm (A.identifies_iff j h).symm))

end Codes

end ReasonProblem.Diagrams.Coding
