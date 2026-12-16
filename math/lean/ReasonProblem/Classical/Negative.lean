import ReasonProblem.Classical.Transfer

/-! Each classical proof translates for any requested conclusion D
and any substitution of its free roles, even in an enlarged context. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

def Uniform (a : Formula V s) := ∀ {W : Type} (σ : V → Expr W) {u : Kind} (d : Formula W u),
    Book yes (change d (sub σ a))

def PA.carry : {V : Type} → {s : Kind} → {a : Formula V s} → PA a → Uniform a
  | _,_,_,.initial e,_,σ,_,d =>
    let p := (Initial.derive (h := yes) e).substitute σ
    .thenShow (enter d (.same .base)) (transfer d p)
  | _,_,_,.remove a,_,σ,_,d => ClassicalProof.remove d (sub σ a)
  | _,_,_,.apply f x,_,σ,_,d => .applyTo (carry f σ d) (carry x σ d)
  | _,_,_,.close p,_,σ,_,d => .generalize (carry p (Expr.under σ) d.weaken)

def Uniform.atSelf (p : Uniform a) (d : Formula V u) : Book yes (change d a) :=
  Claim.identity a (σ := Expr.var) (fun _ => rfl) ▸ p Expr.var d

def PA.negative (p : PA a) : Source (change .empty a) :=
  (Uniform.atSelf p.carry .empty).discharge

def Uniform.openAll {p : Formula (Option V) s} (g : Uniform (.all p)) : Uniform p := by
  intro W σ u d
  let τ := fun i => σ (some i)
  let x := σ none
  have h := Book.specialize x (p := change d.weaken (sub (Expr.under τ) p)) (g τ d)
  rw [instance_at] at h
  have e : put (sub (Expr.under τ) p) x = sub σ p := by
    apply Claim.combine
    intro i
    cases i with
    | none => rfl
    | some i => exact Expr.plug_shift _ _
  rw [e] at h
  exact h

def rejects (g : PA (V := V) .empty) : Book (yes (R := Closed) (V := V)) .empty :=
  recoverAnswer (Uniform.atSelf g.carry .empty)

theorem consistency (g : PA (V := V) .empty) : False :=
  (rejects g).sound noRoles (fun _ => Current.zero) rfl

end ReasonProblem.Written.ClassicalProof
