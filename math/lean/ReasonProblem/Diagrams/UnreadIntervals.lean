import ReasonProblem.Diagrams.PathPrefix

/-! Beyond any finite record there is a common prefix for two intervals of
entirely unused alternatives. Every pair of continuations is permitted. The
comparison in one arrangement and the classification of necessary answers are
unchanged. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

variable {s : Sign} (F : Axis s) {t : Sign} {u : Path → Sign} {p : Path}

theorem Skips.extend (h : Skips s t u p) (q : Path) : Skips s t u (p.append q) := by
  intro a
  rw [Path.appendTwice]
  exact h _

def Avoids (r : Record) (u : Path → Sign) (p : Path) :=
  ∀ q, ¬Mentioned s (u (p.append q)) r

theorem Avoids.extend {r : Record} (h : Avoids (s := s) r u p) (q : Path) :
    Avoids (s := s) r u (p.append q) := by
  intro a
  rw [Path.appendTwice]
  exact h _

theorem oneSide (avoid : ∀ t (p : Path), ∃ w, Skips s t u (p.append w)) (r : Record) (p : Path) :
    ∃ w, Avoids (s := s) r u (p.append w) := by
  induction r generalizing p with
  | blank => exact ⟨.center,fun _ => id⟩
  | decide t x y _ r k =>
    obtain ⟨a,ha⟩ := avoid t p
    obtain ⟨b,hb⟩ := avoid x (p.append a)
    obtain ⟨c,hc⟩ := avoid y ((p.append a).append b)
    obtain ⟨d,hd⟩ := k (((p.append a).append b).append c)
    refine ⟨a.append (b.append (c.append d)),?_⟩
    rw [← Path.appendTwice,← Path.appendTwice,← Path.appendTwice]
    intro q
    rintro (e|e|e|e)
    · exact (((ha.extend b).extend c).extend d) _ e
    · exact ((hb.extend c).extend d) _ e
    · exact hc.extend d _ e
    exact hd _ e

theorem unused (k : Record) (p : Path) :
    ∃ u, Avoids (s := s) k F.firstAt (p.append u) ∧
      Avoids (s := s) k F.secondAt (p.append u) := by
  obtain ⟨u,h⟩ := oneSide F.skipFirst k p
  obtain ⟨v,g⟩ := oneSide F.skipSecond k (p.append u)
  refine ⟨u.append v,?_⟩
  rw [← Path.appendTwice]
  exact ⟨h.extend v,g⟩

theorem wholeInterval (k : Record) :
    ∃ u : Path, ∀ p q : Path,
      let x := F.firstAt (u.append p)
      let y := F.secondAt (u.append q)
      Built s x ∧ Built s y ∧ ¬Mentioned s x k ∧ ¬Mentioned s y k ∧ Ask s F.fixed x y ∧
        answers F.replies F.fixed x y (compare p q) ∧
        ((∀ r, Lawful s r → answers r F.fixed x y .tie) ↔ p = q) := by
  obtain ⟨u,h,g⟩ := F.unused k .center
  refine ⟨u,fun p q => ⟨F.innerBuilt _,F.innerBuilt _,h p,g q,F.permitted _ _,?_,?_⟩⟩
  · rw [← u.common p q]
    exact F.distinguishes _ _
  apply (F.forcedExactly _ _).trans
  refine ⟨fun e => equalPaths _ _ ?_,fun e => congrArg u.append e⟩
  rw [← u.common p q,e,equalTie]

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
