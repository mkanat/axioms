import ReasonProblem.Diagrams.ProofsWithChanges

/-! If two permitted positions disagree on a question, any supplied yes or no
schedule can be displayed by switching between them. The selected table and the
recovery of the schedule are explicit. No availability of the two positions is
postulated. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

variable {s i p x y : Sign} {a b c : Row}

theorem Move.reverse (h : Move s i a b) : Move s i b a :=
  ⟨h.1,h.2.2.1,h.2.1,fun p x y k l m n => (h.2.2.2 p x y k l m n).symm⟩

theorem Move.wait (h : Move s i a b) : Move s i a a :=
  ⟨h.1,h.2.1,h.2.1,fun _ _ _ _ _ _ _ => Iff.rfl⟩

def Matches (a b : Row) := ∀ z, a z ↔ b z

theorem Matches.weak (h : Matches a b) : Weak a p x y ↔ Weak b p x y := h _

theorem lawfulMatches (l : Lawful s a) (h : Matches a b) : Lawful s b := by
  obtain ⟨d,t,c,v,g,n,f,e⟩ := l
  have u : ∀ x y, Distinguish s a x y → Distinguish s b x y := by
    rintro z w ⟨x,y,hx,hy,k⟩
    exact ⟨x,y,hx,hy,fun m => k ((h _).trans (m.trans (h _).symm))⟩
  have w : ∀ x y, Distinguish s b x y → Distinguish s a x y := by
    rintro z w ⟨x,y,hx,hy,k⟩
    exact ⟨x,y,hx,hy,fun m => k ((h _).symm.trans (m.trans (h _)))⟩
  refine ⟨fun p x y m => d p x y ((h _).mpr m),
    fun p x y q => (t p x y q).imp (h _).mp (h _).mp,
    fun _ _ _ _ _ _ l r t => (h _).symm.trans ((c _ _ _ _ _ _ l r t).trans (h _)),
    fun p x y z m j q => (h _).mp (v p x y z ((h _).mpr m) ((h _).mpr j) q),
    ?_,fun i j k l r m d => u _ _ (n i j k l r m d),?_,?_⟩
  · intro p q x y l r m j
    have b := g p q x y l ((h _).mpr r) ((h _).mpr m) j
    exact ⟨(h _).mp b.1,fun f t => b.2 (fun z => f ((h _).mp z)) ((h _).mpr t)⟩
  · intro x y
    exact ⟨fun k => (h _).mp ((f _ _).1 k),fun k l m => (f _ _).2 k (w _ _ l) ((h _).mpr m)⟩
  intro p x y k
  obtain ⟨t,l,r,m,n⟩ := e p x y ⟨(h _).mpr k.1,fun j => k.2 ((h _).mp j)⟩
  exact ⟨t,l,r,(h _).mp m,fun j => n ((h _).mpr j)⟩

theorem Move.copy {u v : Row} (h : Move s i a b) (k : Matches a u) (l : Matches b v) :
    Move s i u v :=
  ⟨h.1,lawfulMatches h.2.1 k,lawfulMatches h.2.2.1 l,
    fun p x y g r t w => (k _).symm.trans ((h.2.2.2 p x y g r t w).trans (l _))⟩

def showAt (a b k : Row) : Row
  | tip => False
  | fork t z => (k t ∧ b z) ∨ (¬k t ∧ a z)

def snapshot (r : Row) (t z : Sign) := r (fork t z)

theorem display {k : Row} {t : Sign} (d : k t ∨ ¬k t) :
    Matches a (snapshot (showAt a b k) t) ∨ Matches b (snapshot (showAt a b k) t) :=
  d.elim (fun l => .inr fun _ =>
    ⟨fun h => .inl ⟨l,h⟩,fun g => g.elim And.right (fun n => (n.1 l).elim)⟩)
    (fun n => .inl fun _ =>
      ⟨fun h => .inr ⟨n,h⟩,fun g => g.elim (fun l => (n l.1).elim) And.right⟩)

theorem switches (h : Move s i a b) (k : Row) (d : ∀ t, k t ∨ ¬k t) (u v : Sign) :
    Move s i (snapshot (showAt a b k) u) (snapshot (showAt a b k) v) := by
  rcases display (a := a) (b := b) (d u) with l|l <;>
    rcases display (a := a) (b := b) (d v) with r|r
  · exact h.wait.copy l r
  · exact h.copy l r
  · exact h.reverse.copy l r
  exact h.reverse.wait.copy l r

def observe (r : Row) (p x y : Sign) : Row := fun t => Weak (snapshot r t) p x y

theorem recovered (n : ¬Weak a p x y) (m : Weak b p x y) (k : Row) (t : Sign) :
    observe (showAt a b k) p x y t ↔ k t :=
  ⟨fun z => z.elim And.left (fun g => (n g.2).elim),fun g => .inl ⟨g,m⟩⟩

theorem schedules (h : Move s i a b) (n : ¬Weak a p x y) (m : Weak b p x y) :
    Ask s p x y ∧ ∀ k : Row, (∀ t, k t ∨ ¬k t) →
      ∃ r, (∀ u v, Move s i (snapshot r u) (snapshot r v)) ∧ Matches (observe r p x y) k :=
  ⟨h.2.2.1.1 p x y m,fun k d => ⟨_,switches h k d,recovered n m k⟩⟩

theorem missingSchedule (h : Move s i a b) (n : ¬Weak a p x y) (m : Weak b p x y)
    (l : Sign → Row) (d : ∀ t, l t t ∨ ¬l t t) :
    ∃ r, (∀ u v, Move s i (snapshot r u) (snapshot r v)) ∧
      ∀ t, ¬Matches (observe r p x y) (l t) := by
  obtain ⟨r,f,g⟩ := (schedules h n m).2 (fun t => ¬l t t) (fun t =>
    (d t).elim (fun e => .inr (fun z => z e)) Or.inl)
  refine ⟨r,f,?_⟩
  intro t u
  have e : l t t ↔ ¬l t t := (u t).symm.trans (g t)
  have w : ¬l t t := fun v => (e.mp v) v
  exact w (e.mpr w)

end Change

end ReasonProblem.Diagrams.Reflection
