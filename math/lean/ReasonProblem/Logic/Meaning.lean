import ReasonProblem.Logic.Syntax

/-! Truth at an assignment, and the separate question of supplying evidence.
A predicate role is an open premise. The closed arithmetic fragment has none. -/
namespace ReasonProblem.Written
open Current Script
variable {R : Kind → Type}

abbrev Meaning (R : Kind → Type) := {s : Kind} → R s → Count → Prop
abbrev Check (R : Kind → Type) := {s : Kind} → R s → Count → Value s → Prop

def noChecks : Check Closed := fun r => Empty.elim r

def affirmed (C : Check R) : Meaning R := fun r x => ∃ v, C r x v
def noRoles : Meaning Closed := affirmed noChecks

namespace Claim
variable {V W : Type} {s t : Kind}

def trueAt (M : Meaning R) : {V : Type} → {s : Kind} →
    (V → Count) → Claim R V s → Prop
  | _,_,_,.empty => False
  | _,_,ρ,.eq a b => a.read ρ = b.read ρ
  | _,_,ρ,.test p x => M p (x.read ρ)
  | _,_,ρ,.both a b => trueAt M ρ a ∧ trueAt M ρ b
  | _,_,ρ,.either a b => trueAt M ρ a ∨ trueAt M ρ b
  | _,_,ρ,.give a b => trueAt M ρ a → trueAt M ρ b
  | _,_,ρ,.all p => ∀ x, trueAt M (bind ρ x) p
  | _,_,ρ,.witness p => ∃ x, trueAt M (bind ρ x) p

def supports (C : Check R) : {V : Type} → {s : Kind} →
    (V → Count) → Claim R V s → Value s → Prop
  | _,_,_,.empty,_ => False
  | _,_,ρ,.eq a b,_ => a.read ρ = b.read ρ
  | _,_,ρ,.test p x,v => C p (x.read ρ) v
  | _,_,ρ,.both a b,v => supports C ρ a v.1 ∧ supports C ρ b v.2
  | _,_,ρ,.either a b,v => Sum.elim (supports C ρ a) (supports C ρ b) v
  | _,_,ρ,.give a b,v =>
    (trueAt (affirmed C) ρ a → trueAt (affirmed C) ρ b) ∧
      ∀ x, supports C ρ a x → supports C ρ b (v x)
  | _,_,ρ,.all p,v => ∀ x, supports C (bind ρ x) p (v x)
  | _,_,ρ,.witness p,v => supports C (bind ρ v.1) p v.2

theorem established (C : Check R) (ρ : V → Count) (p : Claim R V s) (v : Value s)
    (ok : supports C ρ p v) : trueAt (affirmed C) ρ p := by
  induction p with
  | empty | eq => exact ok
  | test => exact ⟨_,ok⟩
  | both _ _ a b => exact ⟨a ρ _ ok.1,b ρ _ ok.2⟩
  | either _ _ a b =>
    change Sum _ _ at v
    cases v with
    | inl x => exact Or.inl (a ρ x ok)
    | inr x => exact Or.inr (b ρ x ok)
  | give => exact ok.1
  | all _ a => exact fun x => a _ _ (ok x)
  | witness _ a => exact ⟨v.1,a _ _ ok⟩

theorem truth_sub (M : Meaning R) (p : Claim R V s)
    {ρ : V → Count} {δ : W → Count} {σ : V → Expr W}
    (e : ∀ i, Expr.read δ (σ i) = ρ i) : trueAt M δ (sub σ p) ↔ trueAt M ρ p := by
  induction p generalizing W with
  | empty => exact Iff.rfl
  | eq a b => exact congrArg₂ Eq (Expr.subst_value e a) (Expr.subst_value e b) |>.to_iff
  | test r x => exact (congrArg (M r) (Expr.subst_value e x)).to_iff
  | both _ _ a b => exact and_congr (a e) (b e)
  | either _ _ a b => exact or_congr (a e) (b e)
  | give _ _ a b => exact imp_congr (a e) (b e)
  | all _ a => exact forall_congr' (fun x => a (Expr.raise e x))
  | witness _ a => exact exists_congr (fun x => a (Expr.raise e x))

theorem supports_sub (C : Check R) (p : Claim R V s)
    {ρ : V → Count} {δ : W → Count} {σ : V → Expr W}
    (e : ∀ i, Expr.read δ (σ i) = ρ i) (v : Value s) :
    supports C δ (sub σ p) v ↔ supports C ρ p v := by
  induction p generalizing W with
  | empty => exact Iff.rfl
  | eq a b => exact congrArg₂ Eq (Expr.subst_value e a) (Expr.subst_value e b) |>.to_iff
  | test r x => exact (congrArg (fun y => C r y v) (Expr.subst_value e x)).to_iff
  | both _ _ a b => exact and_congr (a e _) (b e _)
  | either _ _ a b =>
    change Sum _ _ at v
    cases v with
    | inl x => exact a e x
    | inr x => exact b e x
  | give p q a b =>
    exact and_congr (imp_congr (truth_sub (affirmed C) p e) (truth_sub (affirmed C) q e))
      (forall_congr' fun x => imp_congr (a e x) (b e _))
  | all _ a => exact forall_congr' fun x => a (Expr.raise e x) _
  | witness _ a => exact a (Expr.raise e _) _

variable (M : Meaning R) (C : Check R) (ρ : V → Count)

theorem truth_weaken (p : Claim R V s) (x : Count) :
    trueAt M (bind ρ x) p.weaken ↔ trueAt M ρ p :=
  truth_sub M p (σ := Expr.shift) (fun _ => rfl)

theorem supports_weaken (p : Claim R V s) (x : Count) (v : Value s) :
    supports C (bind ρ x) p.weaken v ↔ supports C ρ p v :=
  supports_sub C p (σ := Expr.shift) (fun _ => rfl) v

theorem truth_put (p : Claim R (Option V) s) (x : Expr V) :
    trueAt M ρ (p.put x) ↔ trueAt M (bind ρ (x.read ρ)) p :=
  truth_sub M p (σ := Expr.plug x) (by intro i; cases i <;> rfl)

theorem supports_put (p : Claim R (Option V) s) (x : Expr V) (v : Value s) :
    supports C ρ (p.put x) v ↔ supports C (bind ρ (x.read ρ)) p v :=
  supports_sub C p (σ := Expr.plug x) (by intro i; cases i <;> rfl) v

theorem truth_next (p : Claim R (Option V) s) (x : Count) :
    trueAt M (bind ρ x) p.following ↔ trueAt M (bind ρ (next x)) p :=
  truth_sub M p (σ := Expr.advance) (by intro i; cases i <;> rfl)

theorem supports_next (p : Claim R (Option V) s) (x : Count) (v : Value s) :
    supports C (bind ρ x) p.following v ↔ supports C (bind ρ (next x)) p v :=
  supports_sub C p (σ := Expr.advance) (by intro i; cases i <;> rfl) v

end Claim
end ReasonProblem.Written
