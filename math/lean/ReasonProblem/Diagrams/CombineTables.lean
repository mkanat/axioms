import ReasonProblem.Diagrams.LocalTables

/-! On a common label both tables already give the same value. One may
therefore keep the first name and use the second table only at new labels. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D H : Type} {A : Alphabet D} {B : Alphabet H}
  {S : Naming D H} {s t : Local D}

def Local.unite (s t : Local D) : Local D where
  has a := s.has a ∨ t.has a
  data a i := (s.has a ∧ s.data a i) ∨ (¬s.has a ∧ t.data a i)

theorem Local.left {a : D} (h : s.has a) (i : D) :
    ((s.unite t).data a i ↔ s.data a i) :=
  ⟨fun u => u.elim (fun g => g.2) (fun g => (g.1 h).elim),fun k => .inl ⟨h,k⟩⟩

theorem Local.right {a : D} (h : ¬s.has a) (i : D) :
    ((s.unite t).data a i ↔ t.data a i) :=
  ⟨fun u => u.elim (fun g => (h g.1).elim) (fun g => g.2),fun k => .inr ⟨h,k⟩⟩

namespace Coherent
variable (g : Generation A) (l : Coherent A B S s) (r : Coherent A B S t)
  {a : D} {x : H}

include g l r in
theorem right (h : t.has a) :
    S.names ((s.unite t).data a) x ↔ S.names (t.data a) x := by
  rcases l.asks a with u|u
  · exact ⟨fun k => l.same g r _ u h _ (S.agrees (Local.left u) k),
      fun k => S.agrees (fun i => (Local.left u i).symm) (r.same g l _ h u _ k)⟩
  exact ⟨S.agrees (Local.right u),S.agrees (fun i => (Local.right u i).symm)⟩

include g l r in
theorem unite : Coherent A B S (s.unite t) := by
  constructor
  · intro a
    rcases l.asks a with h|h
    · exact .inl (.inl h)
    rcases r.asks a with k|k
    · exact .inl (.inr k)
    exact .inr fun p => p.elim h k
  · rintro (m|m)
    · exact S.agrees (fun i => (Local.left m i).symm) (l.starts m)
    exact (l.right g r m).mpr (r.starts m)
  · rintro a b (m|m)
    · exact (l.prior _ _ m).imp Or.inl Or.inl
    exact (r.prior _ _ m).imp Or.inr Or.inr
  rintro a b x y (m|m) u v
  · obtain ⟨h,k⟩ := l.prior _ _ m
    exact S.agrees (fun i => (Local.left m i).symm)
      (l.extendsAt m (S.agrees (Local.left h) u) (S.agrees (Local.left k) v))
  obtain ⟨h,k⟩ := r.prior _ _ m
  exact (l.right g r m).mpr (r.extendsAt m ((l.right g r h).mp u) ((l.right g r k).mp v))

end Coherent

def Local.insert (s : Local D) (d : D) (u : D → Prop) : Local D where
  has a := s.has a ∨ a = d
  data a i := (s.has a ∧ s.data a i) ∨ (¬s.has a ∧ u i)

theorem Local.old {a : D} (h : s.has a) (d : D) (u : D → Prop) (i : D) :
    ((s.insert d u).data a i ↔ s.data a i) :=
  ⟨fun p => p.elim And.right (fun z => (z.1 h).elim),fun k => .inl ⟨h,k⟩⟩

theorem Local.newAt {a : D} (h : ¬s.has a) (u : D → Prop) (i : D) :
    ((s.insert a u).data a i ↔ u i) :=
  ⟨fun p => p.elim (fun z => (h z.1).elim) And.right,fun k => .inr ⟨h,k⟩⟩

end ReasonProblem.Diagrams.Reflection
