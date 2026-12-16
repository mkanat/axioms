import ReasonProblem.Logic.Substitution

/-! What determines the meaning of a connective? Requiring exactly the
indicated uses determines it up to proofs in both directions. These are
equivalences of derivability, without appealing to a model. -/
namespace ReasonProblem.Written
open Script Claim

variable {R : Kind → Type} {V : Type} {s t u v : Kind}

def Entails (p : Claim R V s) (q : Claim R V t) := Nonempty (Book p q)
def Exchangeable (p : Claim R V s) (q : Claim R V t) := Entails p q ∧ Entails q p

namespace Entails

theorem refl (p : Claim R V s) : Entails p p := ⟨.given⟩

theorem by_inputs {p : Claim R V s} {q : Claim R V t}
    (eq : ∀ {u} (a : Claim R V u), Entails a p ↔ Entails a q) : Exchangeable p q :=
  ⟨(eq p).mp (refl p),(eq q).mpr (refl q)⟩

theorem by_uses {p : Claim R V s} {q : Claim R V t}
    (eq : ∀ {u} (a : Claim R V u), Entails p a ↔ Entails q a) : Exchangeable p q :=
  ⟨(eq q).mpr (refl q),(eq p).mp (refl p)⟩

theorem falsehood (p : Claim R V t) : Entails .empty p := ⟨.impossible .given⟩

theorem together (h : Claim R V u) (a : Claim R V s) (b : Claim R V t) :
    Entails h (.both a b) ↔ Entails h a ∧ Entails h b := by
  constructor
  · rintro ⟨d⟩
    exact ⟨⟨.left d⟩,⟨.right d⟩⟩
  rintro ⟨⟨x⟩,⟨y⟩⟩
  exact ⟨.pair x y⟩

theorem alternatives (a : Claim R V s) (b : Claim R V t) (p : Claim R V u) :
    Entails (.either a b) p ↔ Entails a p ∧ Entails b p := by
  constructor
  · rintro ⟨d⟩
    exact ⟨⟨.thenShow (.first .given) d⟩,⟨.thenShow (.second .given) d⟩⟩
  rintro ⟨⟨x⟩,⟨y⟩⟩
  exact ⟨.casesOnEither .given (.thenShow (.right .given) x) (.thenShow (.right .given) y)⟩

theorem conditional (h : Claim R V u) (a : Claim R V s) (b : Claim R V t) :
    Entails h (.give a b) ↔ Entails (.both h a) b := by
  constructor
  · rintro ⟨f⟩
    exact ⟨.applyTo (.thenShow (.left .given) f) (.right .given)⟩
  rintro ⟨d⟩
  exact ⟨.assumeThat d⟩

theorem universal (h : Claim R V u) (p : Claim R (Option V) s) :
    Entails h (.all p) ↔ Entails (weaken h) p := by
  constructor
  · rintro ⟨d⟩
    let k := Book.specialize (.var none) (p := sub (Expr.under Expr.shift) p)
      (h := weaken h) (d.substitute Expr.shift)
    exact ⟨recover p ▸ k⟩
  rintro ⟨d⟩
  exact ⟨.generalize d⟩

theorem existence (p : Claim R (Option V) s) (q : Claim R V t) :
    Entails (.witness p) q ↔ Entails p (weaken q) := by
  constructor
  · rintro ⟨d⟩
    have k : Book p (weaken (witness p)) :=
      .exhibit (.var none) (p := sub (Expr.under Expr.shift) p)
        (by rw [recover]; exact .given)
    exact ⟨.thenShow k (d.substitute Expr.shift)⟩
  rintro ⟨d⟩
  exact ⟨.openWitness .given (.thenShow (.right .given) d)⟩

theorem equality (h : Claim R V s) (x y : Expr V) :
    Entails h (.eq x y) ↔ ∀ {t} (p : Claim R (Option V) t),
      Entails h (put p x) → Entails h (put p y) := by
  constructor
  · rintro ⟨d⟩ _ p ⟨k⟩
    exact ⟨.replace p d k⟩
  intro f
  let p : Claim R (Option V) .unit := .eq (x.sub Expr.shift) (.var none)
  have mark (t : Expr V) : put p t = .eq x t :=
    congrArg (fun z => eq z t) (Expr.plug_shift x t)
  have k : Entails h (put p x) := by rw [mark]; exact ⟨.same x⟩
  exact mark y ▸ f p k

theorem unique_all {p : Claim R (Option V) s} (q : Claim R V t)
    (law : ∀ {u} (h : Claim R V u), Entails h q ↔ Entails (weaken h) p) :
    Exchangeable q (all p) :=
  by_inputs fun h => (law h).trans (universal h p).symm

theorem unique_existence {p : Claim R (Option V) s} (q : Claim R V t)
    (law : ∀ {u} (h : Claim R V u), Entails q h ↔ Entails p (weaken h)) :
    Exchangeable q (witness p) :=
  by_uses fun h => (law h).trans (existence p h).symm

end Entails
end ReasonProblem.Written
