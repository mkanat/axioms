import ReasonProblem.Finite.Key

/-! A signed ratio request in Collection numerals, and a finite address
at which to read its answer. The denominator always has a last step. -/
namespace ReasonProblem.Continuum
open Current Selection CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Request where
  credit : Count
  debit : Count
  tail : Count

namespace Request

def den (q : Request) := next q.tail
def address (q : Request) := key q.credit (key q.debit q.tail)

theorem unique (p q : Request) (e : address p = address q) : p = q := by
  obtain ⟨a,b,c⟩ := p
  obtain ⟨d,e',f⟩ := q
  have u := key_unique a _ d _ e
  have v := key_unique b c e' f u.2
  cases u.1
  cases v.1
  cases v.2
  rfl

def side (p q : Request) := Current.plus (times p.credit q.den) (times q.debit p.den)
def lt (p q : Request) := side p q <ₙ side q p
def test (p q : Request) := Quantity.less (side p q) (side q p)

theorem test_iff (p q : Request) : test p q = true ↔ lt p q := Quantity.less_iff _ _

open Instructions Script

def issue {s : Kind} {a b c : Value s → Count}
    (x : Makes s a) (y : Makes s b) (z : Makes s c) :
    Makes s (fun t => address ⟨a t,b t,c t⟩) :=
  couple x (couple y z)

end Request
end ReasonProblem.Continuum
