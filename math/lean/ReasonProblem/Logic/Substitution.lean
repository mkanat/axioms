import ReasonProblem.Logic.Book

/-! Substitution actually transforms proofs. The two rules for a
fresh role leave no place for a side assumption about scope. -/
namespace ReasonProblem.Written
open Script Claim

def Equation.change {V W : Type} {x y : Expr V} (e : Equation x y) (σ : V → Expr W) :
    Equation (x.sub σ) (y.sub σ) :=
  match e with
  | .addBase _ => .addBase _
  | .addStep _ _ => .addStep _ _
  | .mulBase _ => .mulBase _
  | .mulStep _ _ => .mulStep _ _

variable {R : Kind → Type}

def Book.substitute : {V : Type} → {s t : Kind} → {h : Claim R V s} → {p : Claim R V t} →
    Book h p → {W : Type} → (σ : V → Expr W) → Book (sub σ h) (sub σ p)
  | _,_,_,_,_,.given,_,_ => .given
  | _,_,_,_,_,.thenShow a b,_,σ => .thenShow (a.substitute σ) (b.substitute σ)
  | _,_,_,_,_,.impossible a,_,σ => .impossible (a.substitute σ)
  | _,_,_,_,_,.pair a b,_,σ => .pair (a.substitute σ) (b.substitute σ)
  | _,_,_,_,_,.left a,_,σ => .left (a.substitute σ)
  | _,_,_,_,_,.right a,_,σ => .right (a.substitute σ)
  | _,_,_,_,_,.first a,_,σ => .first (a.substitute σ)
  | _,_,_,_,_,.second b,_,σ => .second (b.substitute σ)
  | _,_,_,_,_,.casesOnEither a l r,_,σ =>
    .casesOnEither (a.substitute σ) (l.substitute σ) (r.substitute σ)
  | _,_,_,_,_,.assumeThat a,_,σ => .assumeThat (a.substitute σ)
  | _,_,_,_,_,.applyTo a b,_,σ => .applyTo (a.substitute σ) (b.substitute σ)
  | _,_,_,h,_,.generalize p,_,σ => .generalize (sub_weaken h σ ▸ p.substitute (Expr.under σ))
  | _,_,_,_,_,@Book.specialize _ _ _ _ _ x p a,_,σ => by
    rw [sub_put]
    exact .specialize (p := sub (Expr.under σ) p) _ (a.substitute σ)
  | _,_,_,_,_,.exhibit x a,_,σ => by
    have u := a.substitute σ
    rw [sub_put] at u
    exact .exhibit (x.sub σ) u
  | _,_,_,h,b,.openWitness a f,_,σ => by
    have g := f.substitute (Expr.under σ)
    change Book (.both (sub (Expr.under σ) h.weaken) _) (sub (Expr.under σ) b.weaken) at g
    rw [sub_weaken,sub_weaken] at g
    exact .openWitness (a.substitute σ) g
  | _,_,_,_,_,.same x,_,σ => .same (x.sub σ)
  | _,_,_,_,_,.replace p e a,_,σ => by
    have u := a.substitute σ
    rw [sub_put] at u
    rw [sub_put]
    exact .replace (sub (Expr.under σ) p) (e.substitute σ) u
  | _,_,_,_,_,.compute e,_,σ => .compute (e.change σ)
  | _,_,_,_,_,.apart a,_,σ => .apart (a.substitute σ)
  | _,_,_,_,_,.cancel a,_,σ => .cancel (a.substitute σ)
  | _,_,_,h,_,.induct z f,_,σ => by
    have b := z.substitute σ
    rw [sub_put] at b
    have g := f.substitute (Expr.under σ)
    change Book (.both (sub (Expr.under σ) h.weaken) _) _ at g
    rw [sub_weaken,sub_following] at g
    exact .induct b g

theorem Claim.recover {V : Type} {t : Kind} (p : Claim R (Option V) t) :
    put (sub (Expr.under Expr.shift) p) (.var none) = p := by
  refine (combine p (σ := Expr.under Expr.shift) (τ := Expr.plug (.var none)) (υ := Expr.var)
      ?_).trans (identity p (fun _ => rfl))
  intro i
  cases i <;> rfl

end ReasonProblem.Written
