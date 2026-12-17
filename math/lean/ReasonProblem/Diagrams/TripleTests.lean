import ReasonProblem.Diagrams.OldPart

/-! All quantifiers in the test for a coded triple are bounded by objects
already in hand. The witnesses for the intermediate pair lie inside its
Kuratowski pair. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure BTest (V : Type) where
  text : Formula V
  limited : Limited text
  meaning : (V → Name) → Prop
  reads : ∀ δ, Holds Same Member text δ ↔ meaning δ

namespace BTest
variable {V : Type}

def eq (x y : V) : BTest V :=
  ⟨.equal x y,.equal x y,fun δ => δ x ≈ᵈ δ y,fun _ => Iff.rfl⟩
def mem (x y : V) : BTest V :=
  ⟨.member x y,.member x y,fun δ => δ x ∈ᵈ δ y,fun _ => Iff.rfl⟩

def and (p q : BTest V) : BTest V :=
  ⟨.and p.text q.text,.and p.limited q.limited,fun δ => p.meaning δ ∧ q.meaning δ,
    fun δ => and_congr (p.reads δ) (q.reads δ)⟩
def or (p q : BTest V) : BTest V :=
  ⟨.or p.text q.text,.or p.limited q.limited,fun δ => p.meaning δ ∨ q.meaning δ,
    fun δ => or_congr (p.reads δ) (q.reads δ)⟩
def all (x : V) (p : BTest (Option V)) : BTest V :=
  ⟨.all (.imp (.member none (some x)) p.text),.all _ p.limited,
    fun δ => ∀ y, y ∈ᵈ δ x → p.meaning (place δ y),
    fun _ => forall_congr' fun _ => imp_congr_right fun _ => p.reads _⟩
def ex (x : V) (p : BTest (Option V)) : BTest V :=
  ⟨.ex (.and (.member none (some x)) p.text),.ex _ p.limited,
    fun δ => ∃ y, y ∈ᵈ δ x ∧ p.meaning (place δ y),
    fun _ => exists_congr fun _ => and_congr Iff.rfl (p.reads _)⟩

theorem pair_iff (x y z : Name) :
    (x ∈ᵈ z ∧ y ∈ᵈ z ∧ ∀ u, u ∈ᵈ z → u ≈ᵈ x ∨ u ≈ᵈ y) ↔ z ≈ᵈ pair x y := by
  constructor
  · rintro ⟨p,q,h⟩
    apply extensionality.mpr
    intro u
    exact ⟨fun m => (pairing _ _ _).mpr (h _ m),
      fun m => ((pairing _ _ _).mp m).elim (fun e => e.symm.left p) (fun e => e.symm.left q)⟩
  intro e
  exact ⟨e.symm.right (mem_left _ _),e.symm.right (mem_right _ _),
    fun _ m => (pairing _ _ _).mp (e.right m)⟩

def pairAt (x y z : V) : BTest V :=
  let p := and (mem x z) (and (mem y z) (all z (or (eq none (some x)) (eq none (some y)))))
  ⟨p.text,p.limited,fun δ => δ z ≈ᵈ pair (δ x) (δ y),
    fun δ => (p.reads δ).trans (pair_iff _ _ _)⟩

def up (x : V) := some (some x)
def up3 (x : V) := some (up x)

theorem ordered_test (x y z : Name) :
    (∃ a, a ∈ᵈ z ∧ ∃ b, b ∈ᵈ z ∧ a ≈ᵈ pair x x ∧ b ≈ᵈ pair x y ∧ z ≈ᵈ pair a b)
      ↔ z ≈ᵈ ordered x y := by
  constructor
  · rintro ⟨a,_,b,_,h,k,t⟩
    exact t.trans (pair_congr h k)
  intro h
  exact ⟨_,h.symm.right (mem_left _ _),_,h.symm.right (mem_right _ _),.refl _,.refl _,h⟩

def orderedAt (x y z : V) : BTest V :=
  let p := ex z (ex (some z) (and (pairAt (up x) (up x) (some none))
    (and (pairAt (up x) (up y) none) (pairAt (some none) none (up z)))))
  ⟨p.text,p.limited,fun δ => δ z ≈ᵈ ordered (δ x) (δ y),
    fun δ => (p.reads δ).trans (ordered_test _ _ _)⟩

def triple (x y z : Name) := ordered (ordered x y) z

theorem triple_test (x y z g : Name) :
    (∃ t, t ∈ᵈ g ∧ ∃ u, u ∈ᵈ t ∧ ∃ v, v ∈ᵈ u ∧
      v ≈ᵈ ordered x y ∧ t ≈ᵈ ordered v z) ↔ triple x y z ∈ᵈ g := by
  constructor
  · rintro ⟨t,k,u,_,v,_,h,q⟩
    exact (q.trans (ordered_congr h (.refl _))).left k
  intro m
  exact ⟨_,m,_,mem_left _ _,_,mem_left _ _,.refl _,.refl _⟩

def tripleAt (x y z g : V) : BTest V :=
  let p := ex g (ex none (ex none (and (orderedAt (up3 x) (up3 y) none)
    (orderedAt none (up3 z) (up none)))))
  ⟨p.text,p.limited,fun δ => triple (δ x) (δ y) (δ z) ∈ᵈ δ g,
    fun δ => (p.reads δ).trans (triple_test _ _ _ _)⟩

end BTest

end ReasonProblem.Diagrams.Coding
