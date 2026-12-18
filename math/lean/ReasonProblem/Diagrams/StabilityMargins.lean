import ReasonProblem.Diagrams.AgreementInTheTermModel

/-! Choosing one small positive tolerance retains both strict inequalities in a
preference. This works for either orientation of the alternatives. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

variable {p q : Fraction}

theorem Wins.different (h : Wins p x y) : ¬Equal x y :=
  fun k => h.elim (fun g => conflict g.1 k.2) (fun g => conflict g.1 k.1)

theorem Wins.apart (h : Wins p x y) : ¬Equal p y := by
  intro k
  rcases h with ⟨l,t⟩|⟨l,t⟩
  · exact conflict t (chain (plusLe (weak l) (self _)) (k.plus k).2)
  exact conflict t (chain (k.plus k).1 (plusLe (weak l) (self _)))

theorem nearest (h : ¬Equal x y) : Wins x x y := by
  rcases compare x y with k|k|k
  · exact .inl ⟨k,plusStrict (self _) k⟩
  · exact .inr ⟨k,plusStrict (self _) k⟩
  exact (h k).elim

theorem nearSum (h : Near d x y) (a : Fraction) : Near d (a+x) (a+y) :=
  ⟨firstStrict (plusStrict (self _) h.1) (regroup _ _ _).2,
    firstStrict (plusStrict (self _) h.2) (regroup _ _ _).2⟩

theorem stillBelow (k : a+d < b) (h : Near d c b) : a < c :=
  removeStrict (firstStrict k (weak h.2))

theorem stillAbove (k : a+d < b) (h : Near d c a) : c < b :=
  firstStrict h.1 (weak k)

theorem commonRoom (h : a < b) (k : x < y) :
    ∃ r, origin < r ∧ a+r < b ∧ x+r < y := by
  obtain ⟨e,u,v⟩ := margin h
  obtain ⟨f,i,j⟩ := margin k
  obtain ⟨r,l,w,t⟩ := joint u i
  exact ⟨r,l,lastStrict (plusLe (self _) w) v,lastStrict (plusLe (self _) t) j⟩

theorem Wins.last (h : Wins p x y) :
    ∃ e, origin < e ∧ ∀ t, Near e t y → Wins p x t := by
  rcases h with ⟨l,r⟩|⟨l,r⟩
  · obtain ⟨e,w,i,j⟩ := commonRoom l r
    exact ⟨e,w,fun _ h => .inl ⟨stillBelow i h,stillBelow j (nearSum h _)⟩⟩
  obtain ⟨e,w,i,j⟩ := commonRoom l r
  exact ⟨e,w,fun _ h => .inr ⟨stillAbove i h,stillAbove j (nearSum h _)⟩⟩

end Fraction
end

/-! For two distinct positions one tolerance works for the two opposing strict
preferences used in Separation. -/
section
open Size
namespace Fraction
variable [Cases] {a b c d x y z : Fraction}

variable {p q : Fraction}

theorem Wins.change (h : Wins p x y) (l : Equal p q) (m : Equal x a) (n : Equal y b) :
    Wins q a b :=
  wins fun k => h.excludes (changePref k l.symm n.symm m.symm)

theorem nearSumFirst (h : Near d x y) (a : Fraction) : Near d (x+a) (y+a) :=
  let u := nearSum h a
  ⟨moveLt (commute _ _) u.1 ((commute _ _).plus (.refl d)),
   moveLt (commute _ _) u.2 ((commute _ _).plus (.refl d))⟩

theorem Wins.first (h : Wins p x y) :
    ∃ e, origin < e ∧ ∀ t, Near e t x → Wins p t y := by
  rcases h with ⟨l,r⟩|⟨l,r⟩
  · obtain ⟨e,w,i,j⟩ := commonRoom l r
    exact ⟨e,w,fun _ h => .inl ⟨stillAbove i h,stillBelow j (nearSumFirst h _)⟩⟩
  obtain ⟨e,w,i,j⟩ := commonRoom l r
  exact ⟨e,w,fun _ h => .inr ⟨stillBelow i h,stillAbove j (nearSumFirst h _)⟩⟩

theorem opposite (h : ¬Equal p q) :
    ∃ e, origin < e ∧ ∀ t, Near e t p →
      Wins p t (mid p q) ∧ Wins q (mid p q) t := by
  have k : ¬Equal p (mid p q) := by
    intro l
    have f := (l.plus l).trans (doubled p q)
    exact h ⟨removeLeft f.1,removeLeft f.2⟩
  have b := (closer (x := q) (y := p) (fun v => h v.symm)).change
    (.refl _) (balanced q p) (.refl _)
  obtain ⟨a,u,r⟩ := (nearest k).first
  obtain ⟨d,v,l⟩ := b.last
  obtain ⟨e,g,i,j⟩ := joint u v
  exact ⟨e,g,fun t f => ⟨r t (f.smaller i),l t (f.smaller j)⟩⟩

end Fraction
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
