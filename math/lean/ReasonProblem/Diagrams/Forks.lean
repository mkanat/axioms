import ReasonProblem.Diagrams.Formulas

/-! Use two constructors for signs. They give exactly the Collection numeral
labels. The comparison in this file needs no choice of a decoding function. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Arithmetic Quantity CollectionOrderSyntax

inductive Sign where
  | tip
  | fork (left right : Sign)

namespace Sign

def label : Sign → Count
  | .tip => zero
  | .fork u v => key (label u) (label v)

theorem apart (a b : Count) : key a b ≠ zero := by
  intro h
  have e := key_left b a
  rw [h] at e
  exact e.not_le (first _)

theorem exact_label (t u : Sign) (h : t.label = u.label) : t = u := by
  induction t generalizing u with
  | tip =>
    cases u with
    | tip => rfl
    | fork _ _ => exact (apart _ _ h.symm).elim
  | fork x y l r =>
    cases u with
    | tip => exact (apart _ _ h).elim
    | fork z w =>
      have e := key_unique x.label y.label z.label w.label h
      exact congrArg₂ fork (l _ e.1) (r _ e.2)

theorem present : ∀ n, ∃ t, label t = n := by
  apply descend (fun n => ∃ t, label t = n)
  intro n ih
  rcases split n with rfl|⟨i,rfl⟩
  · exact ⟨.tip,rfl⟩
  obtain ⟨a,b,h⟩ := nonzero_key (next i) (no_zero _)
  obtain ⟨x,rfl⟩ := ih a (h ▸ key_left b a)
  obtain ⟨y,rfl⟩ := ih b (h ▸ key_right b x.label)
  exact ⟨.fork x y,h⟩

theorem generated (P : Count → Prop) (z : P zero)
    (f : ∀ a b, P a → P b → P (key a b)) (n : Count) : P n := by
  obtain ⟨t,rfl⟩ := present n
  induction t with
  | tip => exact z
  | fork a b l r => exact f _ _ l r

end Sign

structure Alphabet (D : Type) where
  blank : D
  join : D → D → D

variable {D : Type}

def Alphabet.read (A : Alphabet D) : Sign → D
  | .tip => A.blank
  | .fork a b => A.join (A.read a) (A.read b)

def signs : Alphabet Sign := ⟨.tip,.fork⟩
def labels : Alphabet Count := ⟨zero,key⟩

theorem self_read (s : Sign) : signs.read s = s := by
  induction s with
  | tip => rfl
  | fork a b l r => exact congrArg₂ Sign.fork l r

theorem read_label (s : Sign) : labels.read s = s.label := by
  induction s with
  | tip => rfl
  | fork a b l r => exact congrArg₂ key l r

end ReasonProblem.Diagrams.Reflection
