import ReasonProblem.Diagrams.Forks

/-! A finite list of inference rules with blank, pair, and literal signs. The
answer predicate can be pulled back from a second reading along a relation,
even when a sign has many representatives there. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Pattern (V : Type) where
  | var (i : V)
  | lit (s : Sign)
  | pair (p q : Pattern V)

inductive Rules : Type → Type 1 where
  | mark {V} (p : Pattern V) : Rules V
  | given {V} (p : Pattern V) (r : Rules V) : Rules V
  | both {V} (r s : Rules V) : Rules V
  | every {V} (r : Rules (Option V)) : Rules V

variable {D H V : Type}

def Pattern.value (A : Alphabet D) (ρ : V → D) : Pattern V → D
  | .var i => ρ i
  | .lit s => A.read s
  | .pair p q => A.join (p.value A ρ) (q.value A ρ)

def Rules.test (A : Alphabet D) (U : D → Prop) : {V : Type} → Rules V → (V → D) → Prop
  | _,.mark p,ρ => U (p.value A ρ)
  | _,.given p r,ρ => U (p.value A ρ) → r.test A U ρ
  | _,.both r s,ρ => r.test A U ρ ∧ s.test A U ρ
  | _,.every r,ρ => ∀ x, r.test A U (place ρ x)

abbrev Book := Rules Empty

def Closed (A : Alphabet D) (r : Book) (U : D → Prop) :=
  r.test A U (fun i => i.elim)

abbrev Range (D : Type) := (D → Prop) → Prop

def Forced (A : Alphabet D) (P : Range D) (r : Book) (x : D) :=
  ∀ U, P U → Closed A r U → U x

variable {A : Alphabet D} {B : Alphabet H}

structure Copy (A : Alphabet D) (B : Alphabet H) where
  represents : D → H → Prop
  present : ∀ x, ∃ y, represents x y
  blank : represents A.blank B.blank
  join : ∀ {a b x y}, represents a x → represents b y → represents (A.join a b) (B.join x y)

namespace Copy
variable (f : Copy A B)

theorem literal (s : Sign) : f.represents (A.read s) (B.read s) := by
  induction s with
  | tip => exact f.blank
  | fork _ _ l r => exact f.join l r

theorem value (p : Pattern V) (ρ : V → D) (σ : V → H)
    (h : ∀ i, f.represents (ρ i) (σ i)) : f.represents (p.value A ρ) (p.value B σ) := by
  induction p with
  | var i => exact h i
  | lit s => exact f.literal s
  | pair _ _ l r => exact f.join l r

def Trace (U : D → Prop) (W : H → Prop) :=
  ∀ x y, f.represents x y → (U x ↔ W y)

theorem pulls {U : D → Prop} {W : H → Prop} (t : f.Trace U W)
    (r : Rules V) (ρ : V → D) (σ : V → H)
    (h : ∀ i, f.represents (ρ i) (σ i)) :
    r.test B W σ → r.test A U ρ := by
  induction r with
  | mark p => exact (t _ _ (f.value p ρ σ h)).mpr
  | given p _ ih =>
    exact fun g u => ih _ _ h (g ((t _ _ (f.value p ρ σ h)).mp u))
  | both _ _ l d => exact fun g => ⟨l _ _ h g.1,d _ _ h g.2⟩
  | every _ ih =>
    intro g x
    obtain ⟨y,e⟩ := f.present x
    apply ih (place ρ x) (place σ y) _ (g y)
    rintro (_|i)
    · exact e
    exact h i

def Traces (P : Range D) (Q : Range H) :=
  ∀ W, Q W → ∃ U, P U ∧ f.Trace U W

theorem transfer {P : Range D} {Q : Range H} (h : f.Traces P Q)
    {r : Book} {x y} (k : f.represents x y)
    (u : Forced A P r x) : Forced B Q r y := by
  intro W q g
  obtain ⟨U,p,t⟩ := h W q
  exact (t _ _ k).mp (u U p (f.pulls t r _ _ (fun i => i.elim) g))

end Copy

end ReasonProblem.Diagrams.Reflection
