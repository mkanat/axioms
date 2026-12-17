import ReasonProblem.Diagrams.ProofSyntax

/-! Evaluation of a first-order claim and the correspondence between the
formula for a last step and the actual rules for writing a mark. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V W : Type}

abbrev Env (V : Type) := V → Sign
abbrev read (ρ : Env V) (p : Expr V) := p.value signs ρ

def Eval (b : Book) : {V : Type} → Env V → Claim V → Prop
  | _,_,.ff => False
  | _,ρ,.eq x y => read ρ x = read ρ y
  | _,ρ,.mark x => Written b (read ρ x)
  | _,ρ,.both p q => Eval b ρ p ∧ Eval b ρ q
  | _,ρ,.alt p q => Eval b ρ p ∨ Eval b ρ q
  | _,ρ,.imp p q => Eval b ρ p → Eval b ρ q
  | _,ρ,.any p => ∀ x, Eval b (place ρ x) p
  | _,ρ,.ex p => ∃ x, Eval b (place ρ x) p

variable {σ : V → Expr W} {ρ : Env W} {δ : Env V}

theorem read_replace (h : ∀ i, read ρ (σ i) = δ i) (p : Expr V) :
    read ρ (replace σ p) = read δ p := by
  induction p with
  | var i => exact h i
  | lit => rfl
  | pair _ _ l r => exact congrArg₂ fork l r

theorem read_up (ρ : Env V) (x : Sign) (p : Expr V) :
    read (place ρ x) (up p) = read ρ p := read_replace (fun _ => rfl) p

theorem extend (h : ∀ i, read ρ (σ i) = δ i) (x : Sign) :
    ∀ i, read (place ρ x) (under σ i) = place δ x i := by
  rintro (_|i)
  · rfl
  exact (read_up _ _ _).trans (h i)

variable (b : Book)

theorem eval_sub (h : ∀ i, read ρ (σ i) = δ i) (p : Claim V) :
    Eval b ρ (sub σ p) ↔ Eval b δ p := by
  induction p generalizing W with
  | ff => exact Iff.rfl
  | eq a c =>
    change read ρ (replace σ a) = read ρ (replace σ c) ↔ read δ a = read δ c
    rw [read_replace h,read_replace h]
  | mark t => exact (congrArg (Written b) (read_replace h t)).to_iff
  | both _ _ l r => exact and_congr (l h) (r h)
  | alt _ _ l r => exact or_congr (l h) (r h)
  | imp _ _ l r => exact imp_congr (l h) (r h)
  | any _ g => exact forall_congr' fun x => g (extend h x)
  | ex _ g => exact exists_congr fun x => g (extend h x)

theorem eval_raise (ρ : Env V) (x : Sign) (p : Claim V) :
    Eval b (place ρ x) (raise p) ↔ Eval b ρ p := eval_sub b (fun _ => rfl) p

theorem eval_put (ρ : Env V) (p : Claim (Option V)) (t : Expr V) :
    Eval b ρ (put p t) ↔ Eval b (place ρ (read ρ t)) p := by
  apply eval_sub
  rintro (_|_)
  · rfl
  rfl

theorem matching (r : Rules V) (h : ∀ i, read ρ (σ i) = δ i) (t : Expr W) :
    Eval b ρ (casesOf r σ t) ↔ Last b (read ρ t) r δ := by
  induction r generalizing W with
  | mark p => exact (congrArg (Eq (read ρ t)) (read_replace h p)).to_iff
  | given p _ g => exact and_congr (congrArg (Written b) (read_replace h p)).to_iff (g h _)
  | both _ _ l r => exact or_congr (l h t) (r h t)
  | every _ g =>
    apply exists_congr
    intro x
    apply (g (extend h x) (up t)).trans
    rw [read_up]

theorem reads_last (ρ : Env V) (t : Expr V) :
    Eval b ρ (last b t) ↔ Written b (read ρ t) :=
  (matching b b (fun i => i.elim) t).trans last_rule.symm

end FiniteProof

end ReasonProblem.Diagrams.Reflection
