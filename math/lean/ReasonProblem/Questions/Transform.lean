import ReasonProblem.Questions.Rename

/-! Specializing free roles transforms a proof line by line.
There is no rule licensing substitution of an arbitrary meaning. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Form
namespace Proof
variable {m : Mode}

def specializeAt : {V W : Type} → {h a : Form V W} → Proof m h a →
    {X Y : Type} → (σ : V → Expr X) → (τ : W → Y) → Proof m (h.sub σ τ) (a.sub σ τ)
  | _,_,_,_,.given,_,_,_,_ => .given
  | _,_,_,_,.pass p q,_,_,σ,τ => .pass (p.specializeAt σ τ) (q.specializeAt σ τ)
  | _,_,_,_,.impossible p,_,_,σ,τ => .impossible (p.specializeAt σ τ)
  | _,_,_,_,.pair p q,_,_,σ,τ => .pair (p.specializeAt σ τ) (q.specializeAt σ τ)
  | _,_,_,_,.left p,_,_,σ,τ => .left (p.specializeAt σ τ)
  | _,_,_,_,.right p,_,_,σ,τ => .right (p.specializeAt σ τ)
  | _,_,_,_,.first p,_,_,σ,τ => .first (p.specializeAt σ τ)
  | _,_,_,_,.second p,_,_,σ,τ => .second (p.specializeAt σ τ)
  | _,_,_,_,.divide p q r,_,_,σ,τ =>
    .divide (p.specializeAt σ τ) (q.specializeAt σ τ) (r.specializeAt σ τ)
  | _,_,_,_,.assumeThat p,_,_,σ,τ => .assumeThat (p.specializeAt σ τ)
  | _,_,_,_,.applyTo p q,_,_,σ,τ => .applyTo (p.specializeAt σ τ) (q.specializeAt σ τ)
  | _,_,h,_,.generalize p,_,_,σ,τ => .generalize
    (weakened σ τ h ▸ p.specializeAt (Expr.under σ) τ)
  | _,_,_,_,.specialize x p,_,_,σ,τ => by
    rw [Form.inserted]
    exact .specialize (x.sub σ) (p.specializeAt σ τ)
  | _,_,_,_,.exhibit x p,_,_,σ,τ => by
    have e := p.specializeAt σ τ
    rw [Form.inserted] at e
    exact .exhibit (x.sub σ) e
  | _,_,h,a,.openWitness p q,_,_,σ,τ => by
    have e := q.specializeAt (Expr.under σ) τ
    change Proof m (.both (sub (Expr.under σ) τ h.weaken) _) (sub (Expr.under σ) τ a.weaken) at e
    rw [weakened,weakened] at e
    exact .openWitness (p.specializeAt σ τ) e
  | _,_,h,_,.arbitrary p,_,_,σ,τ => .arbitrary
    (raised σ τ h ▸ p.specializeAt σ (Option.map τ))
  | _,_,_,_,.ask j p,_,_,σ,τ => by
    rw [supplied]
    exact .ask (τ j) (p.specializeAt σ τ)
  | _,_,_,_,.propose j p,_,_,σ,τ => by
    have e := p.specializeAt σ τ
    rw [supplied] at e
    exact .propose (τ j) e
  | _,_,h,a,.openQuestion p q,_,_,σ,τ => by
    have e := q.specializeAt σ (Option.map τ)
    change Proof m (.both (sub σ (Option.map τ) h.raise) _) (sub σ (Option.map τ) a.raise) at e
    rw [raised,raised] at e
    exact .openQuestion (p.specializeAt σ τ) e
  | _,_,_,_,.same x,_,_,σ,_ => .same (x.sub σ)
  | _,_,_,_,.replace p e q,_,_,σ,τ => by
    have u := q.specializeAt σ τ
    rw [Form.inserted] at u
    rw [Form.inserted]
    exact .replace (sub (Expr.under σ) τ p) (e.specializeAt σ τ) u
  | _,_,_,_,.compute e,_,_,σ,_ => .compute (e.change σ)
  | _,_,_,_,.apart p,_,_,σ,τ => .apart (p.specializeAt σ τ)
  | _,_,_,_,.cancel p,_,_,σ,τ => .cancel (p.specializeAt σ τ)
  | _,_,h,_,.induct p q,_,_,σ,τ => by
    have e := p.specializeAt σ τ
    rw [Form.inserted] at e
    have u := q.specializeAt (Expr.under σ) τ
    change Proof m (.both (sub (Expr.under σ) τ h.weaken) _) _ at u
    rw [weakened,after] at u
    exact .induct e u
  | _,_,_,_,.comprehend a e,_,_,σ,τ => by
    rw [comprehended]
    exact .comprehend _ (numerical_sub (Expr.under σ) τ _ e)
  | _,_,_,_,.remove e p,_,_,σ,τ => .remove e (p.specializeAt σ τ)

variable {V W : Type}

def fresh {p h : Form (Option V) W} (d : Proof m h (weaken (.all p))) : Proof m h p :=
  recover p ▸ Proof.specialize (.var none) (p := sub (Expr.under Expr.shift) id p) d

def freshQ {p h : Form V (Option W)} (d : Proof m h (raise (.every p))) : Proof m h p :=
  recovered p ▸ Proof.ask none (p := sub Expr.var (Option.map some) p) d

end Proof
end ReasonProblem.Questions
