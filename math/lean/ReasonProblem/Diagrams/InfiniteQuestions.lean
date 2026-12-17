import ReasonProblem.Diagrams.RepeatedReference
import ReasonProblem.Formation.Numeral

/-! One family of actual questions, with legality and identity tested against
the stock grammar. No new labels, comparison answers or order on answers are
needed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

variable {s : Sign} {a b c : Label s}
def arm (a b : Label s) (n : Count) := encode (useAt a b n)

theorem armUses (a b : Label s) : ∀ n, Uses (arm a b n) b.val :=
  Attach.every _ (.one _) (fun _ k => .right _ k)

theorem armBuilt (ab : a.val ≠ b.val) (n : Count) : Built s (arm a b n) :=
  (paper_legal _).mpr (Formation.usable (fun e => ab (congrArg Subtype.val e)) n)

theorem armIdentity (ab : a.val ≠ b.val) (n m : Count) :
    Same s (arm a b n) (arm a b m) ↔ n = m :=
  same_iff.symm.trans ((paper_identity _ _).trans
    (Formation.exact (fun e => ab (congrArg Subtype.val e)) n m))

theorem otherArm (a : Label s) (bc : b.val ≠ c.val) (n : Count) :
    ¬Same s (point c.val) (arm a b n) :=
  fun e => bc (at_point.mp ((e.preserves _).mpr (armUses a b n)))

theorem armQuestion (d : Different a.val b.val c.val) (n : Count) :
    Ask s (point c.val) (point a.val) (arm a b n) :=
  ⟨.single c.property,.single a.property,encodes _,fun e => d.2.1 e.individuals.symm,
    otherArm a d.2.2 n,otherArm a d.1.symm n,
    c.val,a.val,b.val,.one _,.one _,armUses a b n,d.2.1.symm,d.2.2.symm,d.1⟩

def MatchPair (s x y u v : Sign) :=
  (Same s x u ∧ Same s y v) ∨ (Same s x v ∧ Same s y u)

theorem distinctQuestions (ab : a.val ≠ b.val) (n m : Count) :
    MatchPair s (point a.val) (arm a b (next n)) (point a.val) (arm a b (next m)) ↔ n = m := by
  refine ⟨?_,fun e => .inl ⟨.self (.single a.property),
    (armIdentity ab _ _).mpr (congrArg next e)⟩⟩
  rintro (⟨_,h⟩|⟨h,_⟩)
  · exact Arithmetic.cancel ((armIdentity ab _ _).mp h)
  exact (otherArm a ab.symm _ h).elim

def InfiniteQuestions (s : Sign) :=
  ∃ p x, ∃ f : Count → Sign, (∀ n : Count, Ask s p x (f n) ∧ Built s (f n)) ∧
    ∀ i j, MatchPair s x (f i) x (f j) ↔ i = j

theorem threshold (s : Sign) : InfiniteQuestions s ↔ Three s := by
  refine ⟨fun ⟨_,_,_,k,_⟩ => existing (k zero).1,?_⟩
  rintro ⟨i,j,k,u,v,w,d⟩
  let a : Label s := ⟨i,u⟩
  let b : Label s := ⟨j,v⟩
  let c : Label s := ⟨k,w⟩
  have t : Different a.val b.val c.val := d
  exact ⟨point k,point i,fun n => arm a b (next n),
    fun n => ⟨armQuestion t _,armBuilt (a := a) (b := b) t.1 _⟩,
    distinctQuestions (a := a) (b := b) t.1⟩

/-- The forward direction of the permission test constructs its three
witnesses, so needs no classical cases even for the negative abbreviation
of existential quantification. -/
theorem Ask.tested {s p x y : Sign} (h : Ask s p x y) :
    sat (N := Empty) (V := Empty) Empty.elim Empty.elim
      (ask (.lit s) (.lit p) (.lit x) (.lit y)) := by
  obtain ⟨a,b,c,u,v,w,i,j,k,d,e,f,g⟩ := h
  let ρ : Empty → Sign := Empty.elim
  let δ : Assign Empty := Empty.elim
  refine ⟨(namesAt ρ δ _ _).mpr ?_,(namesAt ρ δ _ _).mpr ?_,
    (namesAt ρ δ _ _).mpr ?_,?_,?_,?_,fun ni => ni i fun nj => nj j fun nk => nk k ?_⟩
  · change Form (signs.read _) (signs.read _)
    rw [self_read,self_read]
    exact a
  · change Form (signs.read _) (signs.read _)
    rw [self_read,self_read]
    exact b
  · change Form (signs.read _) (signs.read _)
    rw [self_read,self_read]
    exact c
  · intro z
    have t := (identifiesAt ρ δ (.lit s) (.lit p) (.lit x)).mp z
    change Same (signs.read _) (signs.read _) (signs.read _) at t
    rw [self_read,self_read,self_read] at t
    exact u t
  · intro z
    have t := (identifiesAt ρ δ (.lit s) (.lit p) (.lit y)).mp z
    change Same (signs.read _) (signs.read _) (signs.read _) at t
    rw [self_read,self_read,self_read] at t
    exact v t
  · intro z
    have t := (identifiesAt ρ δ (.lit s) (.lit x) (.lit y)).mp z
    change Same (signs.read _) (signs.read _) (signs.read _) at t
    rw [self_read,self_read,self_read] at t
    exact w t
  apply (repsAt _ _ _ _ _ _ _ _).mpr
  change Uses (signs.read p) i ∧ Uses (signs.read x) j ∧ Uses (signs.read y) k ∧ Different i j k
  rw [self_read,self_read,self_read]
  exact ⟨d,e,f,g⟩

end Space

end ReasonProblem.Diagrams.Reflection
