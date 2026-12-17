import ReasonProblem.Diagrams.CombineTables

/-! The trace of any one predicate is determined by coherent tables. The two
directions of the trace equivalence use existence and uniqueness separately. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {D H : Type} {A : Alphabet D} {B : Alphabet H}
  {S : Naming D H} {s t : Local D}

namespace Coherent
variable (g : Generation A) (l : Coherent A B S s)

include g l in
theorem attach {a b : D} {x y : H} (u : s.has a) (v : s.has b)
    (h : S.names (s.data a) x) (k : S.names (s.data b) y) :
    Covers A B S (A.join a b) (B.join x y) := by
  rcases l.asks (A.join a b) with w|w
  · exact ⟨s,l,w,l.extendsAt w h k⟩
  obtain ⟨r,j⟩ := S.present (B.join x y)
  have e : S.names ((s.insert (A.join a b) r).data (A.join a b)) (B.join x y) :=
    S.agrees (fun i => (Local.newAt w r i).symm) j
  refine ⟨s.insert (A.join a b) r,?_,.inr rfl,e⟩
  constructor
  · intro d
    rcases l.asks d with o|o
    · exact .inl (.inl o)
    rcases g.decide d (A.join a b) with z|z
    · exact .inl (.inr z)
    exact .inr fun p => p.elim o z
  · rintro (m|m)
    · exact S.agrees (fun i => (Local.old m _ _ i).symm) (l.starts m)
    exact (g.distinct _ _ m).elim
  · rintro c d (m|m)
    · exact (l.prior _ _ m).imp Or.inl Or.inl
    obtain ⟨rfl,rfl⟩ := g.unique _ _ _ _ m
    exact ⟨.inl u,.inl v⟩
  rintro c d p q (m|m) f z
  · obtain ⟨i,o⟩ := l.prior _ _ m
    exact S.agrees (fun j => (Local.old m _ _ j).symm)
      (l.extendsAt m (S.agrees (Local.old i _ _) f) (S.agrees (Local.old o _ _) z))
  obtain ⟨rfl,rfl⟩ := g.unique _ _ _ _ m
  cases S.only h (S.agrees (Local.old u _ _) f)
  cases S.only k (S.agrees (Local.old v _ _) z)
  exact e

end Coherent

namespace Generation
variable (g : Generation A) (B : Alphabet H) (S : Naming D H)

include g in
theorem blank : Covers A B S A.blank B.blank := by
  obtain ⟨u,h⟩ := S.present B.blank
  refine ⟨⟨fun d => d = A.blank,fun _ => u⟩,
    ⟨fun a => g.decide _ _,fun _ => h,?_,?_⟩,rfl,h⟩
  · exact fun a b e => (g.distinct a b e.symm).elim
  exact fun {a b _ _} e => (g.distinct a b e.symm).elim

include g in
theorem join {a b : D} {x y : H}
    (h : Covers A B S a x) (k : Covers A B S b y) :
    Covers A B S (A.join a b) (B.join x y) := by
  obtain ⟨s,l,u,p⟩ := h
  obtain ⟨t,r,v,q⟩ := k
  exact (l.unite g r).attach g (.inl u) (.inr v)
    (S.agrees (fun i => (Local.left u i).symm) p) ((l.right g r v).mpr q)

include g in
theorem total : ∀ a, ∃ x, Covers A B S a x := by
  apply g.build (fun a => ∃ x, Covers A B S a x) ⟨_,g.blank B S⟩
  rintro a b ⟨x,h⟩ ⟨y,k⟩
  exact ⟨_,g.join B S h k⟩

include g in
def copy : Copy A B := ⟨Covers A B S,g.total B S,g.blank B S,g.join B S⟩

include g in
theorem uniqueAt {a : D} {x y : H} (h : Covers A B S a x) (k : Covers A B S a y) :
    x = y := by
  obtain ⟨_,l,u,p⟩ := h
  obtain ⟨_,r,v,q⟩ := k
  exact S.only (l.same g r _ u v _ p) q

def trace (W : H → Prop) (a : D) := ∃ x, Covers A B S a x ∧ W x

theorem reads (W : H → Prop) : (g.copy B S).Trace (trace (A := A) B S W) W := by
  intro a y k
  exact ⟨fun ⟨_,p,u⟩ => (g.uniqueAt B S p k) ▸ u,fun u => ⟨_,k,u⟩⟩

include g in
theorem carry {P : Range D} {Q : Range H}
    (available : ∀ W, Q W → P (trace (A := A) B S W)) (h : Inspection B Q Raw.calculus) :
    Says A P (question Raw.calculus) (A.read Raw.diagonalInput) :=
  (g.copy B S).reflect (fun W q => ⟨_,available W q,g.reads B S W⟩) h

end Generation

theorem one_trace (g : Generation A) (B : Alphabet H) (S : Naming D H)
    {r : Book} (W : H → Prop) (c : Closed B r W) (h : ¬W (B.read (atSelf r))) :
    Closed A r (Generation.trace (A := A) B S W) ∧
      ¬Generation.trace (A := A) B S W (A.read (atSelf r)) := by
  have k := g.reads B S W
  exact ⟨(g.copy B S).pulls k r _ _ (fun i => i.elim) c,
    fun m => h ((k _ _ ((g.copy B S).literal _)).mp m)⟩

end ReasonProblem.Diagrams.Reflection
