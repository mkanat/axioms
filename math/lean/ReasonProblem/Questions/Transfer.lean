import ReasonProblem.Questions.Negate

/-! Translate proofs, including comprehension. First use direct
comprehension for the translated body. Membership in that particular
question is then stable. No stability of arbitrary questions is used. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Form
namespace Proof

variable {V W : Type} {h a b c : Form V W}

def lift_equiv (u : Stable b) : Derives (equiv a b) (equiv a.twice b) :=
  .pair (.assumeThat (absorb (.right .given)
    (.applyTo (.left (.left (.left .given))) (.right .given)) u))
    (.assumeThat (enter (.applyTo (.right (.left .given)) (.right .given))))

def witnessOf (x : Form (Option V) W) (e : x.numerical) :
    Derives h (negative x.comprehension) := by
  let t : Form (Option V) (Option W) := .test none (.var none)
  change Derives h (someQ (all (equiv t.twice x.raise.negative))).twice
  rw [negative_raise]
  refine enter (.openQuestion (.comprehend x.negative (stays x e)) ?_)
  apply Proof.propose none (p := sub Expr.var (Option.map some) (all (equiv t.twice x.negative.raise)))
  rw [recovered]
  exact .generalize
    (.pass (.fresh (.right .given))
      (lift_equiv (negative_raise x ▸ stable x.raise)))

def arm (p : Derives (.both h a) c) (b : Form V W) :
    Derives (.both (.both h b) a) c :=
  .pass (.pair (.left (.left .given)) (.right .given)) p

def divided (e : Derives h (either a b).twice) (l : Derives (.both h a) c)
    (r : Derives (.both h b) c) (ok : Stable c) : Derives h c :=
  absorb e (.divide (.right .given) (arm l _) (arm r _)) ok

def useValue {p : Form (Option V) W} (e : Derives h (witness p).twice)
    (f : Derives (.both h.weaken p) c.weaken) (ok : Stable c) : Derives h c :=
  absorb e (.openWitness (.right .given) (arm f _)) ok

def useQuestion {p : Form V (Option W)} (e : Derives h (someQ p).twice)
    (f : Derives (.both h.raise p) c.raise) (ok : Stable c) : Derives h c :=
  absorb e (.openQuestion (.right .given) (arm f _)) ok

def exchange {x y : Expr V} {p : Form (Option V) W}
    (e : Derives h (eq x y).twice) (f : Derives h (p.put x).negative) :
    Derives h (p.put y).negative := by
  apply absorb e _ (stable _)
  rw [negative_put]
  apply Proof.replace p.negative (.right .given)
  rw [← negative_put]
  exact .pass (.left .given) f

end Proof
end ReasonProblem.Questions

namespace ReasonProblem.Questions.Proof
open Written Form
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def translate : {V W : Type} → {h a : Form V W} → Proof .translated h a →
    Derives h.negative a.negative
  | _,_,_,_,.given => .given
  | _,_,_,_,.pass p q => .pass p.translate q.translate
  | _,_,_,_,.impossible p => .impossible p.translate
  | _,_,_,_,.pair p q => .pair p.translate q.translate
  | _,_,_,_,.left p => .left p.translate
  | _,_,_,_,.right p => .right p.translate
  | _,_,_,_,.first p => enter (.first p.translate)
  | _,_,_,_,.second p => enter (.second p.translate)
  | _,_,_,_,.divide p q r => divided p.translate q.translate r.translate (stable _)
  | _,_,_,_,.assumeThat p => .assumeThat p.translate
  | _,_,_,_,.applyTo p q => .applyTo p.translate q.translate
  | _,_,h,_,.generalize p => .generalize (negative_weaken h ▸ p.translate)
  | _,_,_,_,.specialize x p => by
    rw [negative_put]
    exact .specialize x p.translate
  | _,_,_,_,.exhibit x p => by
    have e := p.translate
    rw [negative_put] at e
    exact enter (.exhibit x e)
  | _,_,h,a,.openWitness p q => by
    have u := q.translate
    change Derives (.both h.weaken.negative _) a.weaken.negative at u
    rw [negative_weaken,negative_weaken] at u
    exact useValue p.translate u (stable a)
  | _,_,h,_,.arbitrary p => .arbitrary (negative_raise h ▸ p.translate)
  | _,_,_,_,.ask j p => by
    rw [negative_supply]
    exact .ask j p.translate
  | _,_,_,_,.propose j p => by
    have e := p.translate
    rw [negative_supply] at e
    exact enter (.propose j e)
  | _,_,h,a,.openQuestion p q => by
    have u := q.translate
    change Derives (.both h.raise.negative _) a.raise.negative at u
    rw [negative_raise,negative_raise] at u
    exact useQuestion p.translate u (stable a)
  | _,_,_,_,.same x => enter (.same x)
  | _,_,_,_,.replace p d q => exchange (p := p) d.translate q.translate
  | _,_,_,_,.compute e => enter (.compute e)
  | _,_,_,_,.apart p => .pass (push (.apart .given) p.translate) (stable .empty)
  | _,_,_,_,.cancel p => push (.cancel .given) p.translate
  | _,_,h,_,.induct p q => by
    have u := q.translate
    have e := p.translate
    rw [negative_put] at e
    change Derives (.both h.weaken.negative _) _ at u
    rw [negative_weaken,negative_following] at u
    exact .induct e u
  | _,_,_,_,.comprehend a e => witnessOf a e
  | _,_,_,a,.remove _ p => .pass p.translate (stable a)

def consequence {V W : Type} {a : Form V W} (p : Proof .translated .yes a) :
    Proof .direct .yes a.negative :=
  .pass (enter (.same .base)) p.translate

end ReasonProblem.Questions.Proof
