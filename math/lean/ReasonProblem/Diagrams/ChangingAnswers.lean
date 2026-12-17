import ReasonProblem.Diagrams.LocalPowerSets

/-! A transition test on two supplied systems of answers. The queries with no
contribution by the hand are fixed, including arbitrarily nested descriptions.
No axiom asserts a transition exists. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

variable {N V : Type}

def fixed (s i : Term N) (a b : V) : Saying N V :=
  three s fun u p x y => .imp (ask u p x y)
    (.imp (neg (contributes p (up3 i))) (.imp (neg (contributes x (up3 i)))
      (.imp (neg (contributes y (up3 i))) (agree (weak a p x y) (weak b p x y)))))

def preserve (s : Term N) (a b : V) : Saying N V :=
  three s fun u p x y => .imp (ask u p x y) (agree (weak a p x y) (weak b p x y))

def move (s i : Term N) (a b : V) : Saying N V :=
  .and (now s i) (.and (laws s a) (.and (laws s b) (fixed s i a b)))

def create (s j : Term N) (a b : V) : Saying N V :=
  .and (neg (now s j)) (.and (laws s a) (.and (laws (.pair j s) b) (preserve s a b)))

def trigger (p x y : Term N) (a b : V) : Saying N V :=
  .and (neg (weak a p x y)) (weak b p x y)

def Fixed (s i : Sign) (a b : Row) :=
  ∀ p x y, Ask s p x y → ¬Uses p i → ¬Uses x i → ¬Uses y i → (Weak a p x y ↔ Weak b p x y)

def Preserve (s : Sign) (a b : Row) :=
  ∀ p x y, Ask s p x y → (Weak a p x y ↔ Weak b p x y)

def Move (s i : Sign) (a b : Row) :=
  Listed s i ∧ Lawful s a ∧ Lawful s b ∧ Fixed s i a b

def Create (s j : Sign) (a b : Row) :=
  ¬Listed s j ∧ Lawful s a ∧ Lawful (fork j s) b ∧ Preserve s a b

variable (ρ : N → Sign) (δ : Assign V) (em : ClassicalCases)
  (s i : Term N) (a b : V)

theorem triggerAt (p x y : Term N) : sat ρ δ (trigger p x y a b) ↔
    ¬Weak (δ a) (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) ∧
      Weak (δ b) (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) := Iff.rfl

include em

theorem fixedAt :
    sat ρ δ (fixed s i a b) ↔ Fixed (givenAt ρ s) (givenAt ρ i) (δ a) (δ b) := by
  unfold fixed three Fixed
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y => ?_
  apply (imp_congr (askAt _ _ em _ _ _ _) (imp_congr (not_congr (contributesAt _ _ _ _))
    (imp_congr (not_congr (contributesAt _ _ _ _)) (imp_congr (not_congr (contributesAt _ _ _ _))
      (agreeAt _ _ _ _))))).trans
  rw [movedStock,movedStock]
  exact Iff.rfl

theorem preserveAt :
    sat ρ δ (preserve s a b) ↔ Preserve (givenAt ρ s) (δ a) (δ b) := by
  unfold preserve three Preserve
  refine forall_congr' fun p => forall_congr' fun x => forall_congr' fun y => ?_
  apply (imp_congr (askAt _ _ em _ _ _ _) (agreeAt _ _ _ _)).trans
  rw [movedStock]
  exact Iff.rfl

theorem moveAt : sat ρ δ (move s i a b) ↔ Move (givenAt ρ s) (givenAt ρ i) (δ a) (δ b) :=
  and_congr (nowAt _ _ _ _) (and_congr (lawsAt _ _ em _ _)
    (and_congr (lawsAt _ _ em _ _) (fixedAt _ _ em _ _ _ _)))

theorem createAt : sat ρ δ (create s i a b) ↔ Create (givenAt ρ s) (givenAt ρ i) (δ a) (δ b) :=
  and_congr (not_congr (nowAt _ _ _ _)) (and_congr (lawsAt _ _ em _ _)
    (and_congr (lawsAt _ _ em _ _) (preserveAt _ _ em _ _ _)))

omit em in
def response (s i j p x y : Term N) (a b c : V) : Saying N V :=
  .and (move s i a b) (.and (trigger p x y a b) (create s j b c))

def Response (s i j p x y : Sign) (a b c : Row) :=
  Move s i a b ∧ (¬Weak a p x y ∧ Weak b p x y) ∧ Create s j b c

theorem responseAt (j p x y : Term N) (c : V) : sat ρ δ (response s i j p x y a b c) ↔
    Response (givenAt ρ s) (givenAt ρ i) (givenAt ρ j)
      (givenAt ρ p) (givenAt ρ x) (givenAt ρ y) (δ a) (δ b) (δ c) :=
  and_congr (moveAt _ _ em _ _ _ _)
    (and_congr (triggerAt _ _ _ _ _ _ _) (createAt _ _ em _ _ _ _))

section
variable {s i j p x y : Sign} {a b c : Row}

theorem affects (h : Response s i j p x y a b c) : Uses p i ∨ Uses x i ∨ Uses y i := by
  rcases em (Uses p i) with t|t
  · exact .inl t
  rcases em (Uses x i) with k|k
  · exact .inr (.inl k)
  rcases em (Uses y i) with m|m
  · exact .inr (.inr m)
  have e := h.1.2.2.2 p x y (h.1.2.2.1.1 p x y h.2.1.2) t k m
  exact (h.2.1.1 (e.mpr h.2.1.2)).elim

omit em in
theorem preservedAfter (h : Response s i j p x y a b c) :
    Weak c p x y ∧ ¬Preserve s a c := by
  have k := h.1.2.2.1.1 p x y h.2.1.2
  have m := (h.2.2.2.2.2 p x y k).mp h.2.1.2
  exact ⟨m,fun l => h.2.1.1 ((l p x y k).mpr m)⟩

end

end Change

end ReasonProblem.Diagrams.Reflection
