import ReasonProblem.Diagrams.ClosedRules

/-! Formulas in the two-sorted language of signs and predicates. A book's
entire closure condition is one formula with a free predicate slot. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Sentence : Type → Type → Type 1 where
  | eq {N V} (p q : Pattern N) : Sentence N V
  | bit {N V} (i : V) (p : Pattern N) : Sentence N V
  | absurd {N V} : Sentence N V
  | and {N V} (p q : Sentence N V) : Sentence N V
  | imp {N V} (p q : Sentence N V) : Sentence N V
  | allN {N V} (p : Sentence (Option N) V) : Sentence N V
  | allP {N V} (p : Sentence N (Option V)) : Sentence N V

variable {D N V : Type}

def Sentence.eval (A : Alphabet D) (P : Range D) :
    {N V : Type} → Sentence N V → (N → D) → (V → D → Prop) → Prop
  | _,_,.eq p q,ρ,_ => p.value A ρ = q.value A ρ
  | _,_,.bit i p,ρ,δ => δ i (p.value A ρ)
  | _,_,.absurd,_,_ => False
  | _,_,.and p q,ρ,δ => p.eval A P ρ δ ∧ q.eval A P ρ δ
  | _,_,.imp p q,ρ,δ => p.eval A P ρ δ → q.eval A P ρ δ
  | _,_,.allN p,ρ,δ => ∀ x, p.eval A P (place ρ x) δ
  | _,_,.allP p,ρ,δ => ∀ U, P U → p.eval A P ρ (place δ U)

def Rules.say (i : V) : {N : Type} → Rules N → Sentence N V
  | _,.mark p => .bit i p
  | _,.given p r => .imp (.bit i p) (r.say i)
  | _,.both r s => .and (r.say i) (s.say i)
  | _,.every r => .allN (r.say i)

theorem Rules.says (A : Alphabet D) (P : Range D) (i : V)
    (r : Rules N) (ρ : N → D) (δ : V → D → Prop) :
    (r.say i).eval A P ρ δ ↔ r.test A (δ i) ρ := by
  induction r with
  | mark _ => exact Iff.rfl
  | given _ _ h => exact imp_congr Iff.rfl (h _)
  | both _ _ h g => exact and_congr (h _) (g _)
  | every _ h => exact forall_congr' fun _ => h _

def Pattern.change {M : Type} (f : N → M) : Pattern N → Pattern M
  | .var i => .var (f i)
  | .lit a => .lit a
  | .pair p q => .pair (p.change f) (q.change f)

def Rules.change {M : Type} : {N : Type} → Rules N → (N → M) → Rules M
  | _,.mark p,f => .mark (p.change f)
  | _,.given p r,f => .given (p.change f) (r.change f)
  | _,.both r s,f => .both (r.change f) (s.change f)
  | _,.every r,f => .every (r.change (place (fun i => some (f i)) none))

variable {M : Type} {ρ : N → D} {σ : M → D} {f : N → M}

theorem Pattern.changed (A : Alphabet D) (g : ∀ i, σ (f i) = ρ i)
    (p : Pattern N) : (p.change f).value A σ = p.value A ρ := by
  induction p with
  | var i => exact g i
  | lit _ => rfl
  | pair _ _ l r => exact congrArg₂ A.join l r

theorem Rules.changed (A : Alphabet D) (U : D → Prop) (g : ∀ i, σ (f i) = ρ i)
    (r : Rules N) : (r.change f).test A U σ ↔ r.test A U ρ := by
  induction r generalizing M with
  | mark p => exact (congrArg U (p.changed A g)).to_iff
  | given p _ h => exact imp_congr (congrArg U (p.changed A g)).to_iff (h g)
  | both _ _ h k => exact and_congr (h g) (k g)
  | every _ h =>
    apply forall_congr'
    intro x
    apply h
    rintro (_|i)
    · rfl
    exact g i

end ReasonProblem.Diagrams.Reflection
