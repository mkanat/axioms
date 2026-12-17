import ReasonProblem.Diagrams.MissingProof

/-! How to transfer marks to an interpreted alphabet without selecting
representatives of all signs. Table entries are predicates on the original
signs. Only two such predicates are needed to describe a table. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D H : Type} {A : Alphabet D} {B : Alphabet H}

structure Generation (A : Alphabet D) : Prop where
  distinct : ∀ a b, A.blank ≠ A.join a b
  unique : ∀ a b c d, A.join a b = A.join c d → a = c ∧ b = d
  build : ∀ R : D → Prop, R A.blank → (∀ a b, R a → R b → R (A.join a b)) → ∀ a, R a

theorem Generation.decide (g : Generation A) : ∀ x y : D, x = y ∨ x ≠ y := by
  apply g.build (fun x => ∀ y, x = y ∨ x ≠ y)
  · exact g.build _ (.inl rfl) (fun a b _ _ => .inr (g.distinct a b))
  intro a b h k
  apply g.build (fun y => A.join a b = y ∨ A.join a b ≠ y)
  · exact .inr (g.distinct a b).symm
  intro x y _ _
  rcases h x with rfl|d
  · rcases k y with rfl|e
    · exact .inl rfl
    exact .inr fun u => e (g.unique _ _ _ _ u).2
  exact .inr fun u => d (g.unique _ _ _ _ u).1

theorem signs_generated : Generation signs :=
  ⟨Raw.apart,fun _ _ _ _ => Raw.parts,by
    intro R z k a
    induction a with
    | tip => exact z
    | fork a b l r => exact k _ _ l r⟩

structure Naming (D H : Type) where
  names : (D → Prop) → H → Prop
  present : ∀ a, ∃ u, names u a
  agrees : ∀ {u v a}, (∀ i, u i ↔ v i) → names u a → names v a
  only : ∀ {u a b}, names u a → names u b → a = b

structure Local (D : Type) where
  has : D → Prop
  data : D → D → Prop

variable {S : Naming D H} {s t : Local D}

structure Coherent (A : Alphabet D) (B : Alphabet H) (S : Naming D H) (s : Local D) : Prop where
  asks : ∀ a, s.has a ∨ ¬s.has a
  starts : s.has A.blank → S.names (s.data A.blank) B.blank
  prior : ∀ a b, s.has (A.join a b) → s.has a ∧ s.has b
  extendsAt : ∀ {a b x y}, s.has (A.join a b) →
    S.names (s.data a) x → S.names (s.data b) y → S.names (s.data (A.join a b)) (B.join x y)

def Covers (A : Alphabet D) (B : Alphabet H) (S : Naming D H) (a : D) (x : H) :=
  ∃ s, Coherent A B S s ∧ s.has a ∧ S.names (s.data a) x

namespace Coherent
variable (g : Generation A) (l : Coherent A B S s) (r : Coherent A B S t)

include g l in
theorem supplied : ∀ a, s.has a → ∃ x, S.names (s.data a) x := by
  apply g.build
  · exact fun m => ⟨_,l.starts m⟩
  intro a b h k m
  obtain ⟨x,u⟩ := h (l.prior _ _ m).1
  obtain ⟨y,v⟩ := k (l.prior _ _ m).2
  exact ⟨_,l.extendsAt m u v⟩

include g l r in
theorem same : ∀ a, s.has a → t.has a → ∀ x, S.names (s.data a) x → S.names (t.data a) x := by
  apply g.build
  · intro m n x u
    cases S.only (l.starts m) u
    exact r.starts n
  intro a b h k m n z w
  obtain ⟨ml,mr⟩ := l.prior _ _ m
  obtain ⟨nl,nr⟩ := r.prior _ _ n
  obtain ⟨x,u⟩ := l.supplied g a ml
  obtain ⟨y,v⟩ := l.supplied g b mr
  cases S.only (l.extendsAt m u v) w
  exact r.extendsAt n (h ml nl x u) (k mr nr y v)

end Coherent

end ReasonProblem.Diagrams.Reflection
