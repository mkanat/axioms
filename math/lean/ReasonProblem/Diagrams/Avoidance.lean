import ReasonProblem.Diagrams.Marked

/-! Avoid finitely many new descriptions while retaining prescribed members. In
the last case we distinguish new proposals by the one singleton they omit. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq

variable {g d a x y u : Value} {l : List Value}

def Candidate (g : Value) (l : List Value) (y : Value) :=
  Sub y g ∧ HoldsAll l y ∧ y.fresh

theorem finish_avoidance (h : Plenty (Candidate g l)) (b : Value) : Avoids g l b := by
  obtain ⟨x,⟨p,q,v⟩,k⟩ := h b.entries
  exact ⟨x,p,q,fun e => e.1 v,k⟩

theorem fresh_candidates (em : Cases) (p : g.large) (m : HoldsAll l g)
    (h : u.fresh) (k : Inside u g) : Plenty (Candidate g l) := by
  let s := u :: l
  let R := fun x y => ¬Covers Eqv s x ∧ Lists (x :: s) y
  have inj : Reflects R := by
    intro x a y b t r e
    have i := (r.2 x).mp (e.1.push (t.2.at (.inl rfl)))
    exact (start.mp i).resolve_right t.1
  apply Plenty.image (Plenty.remove (abundant em g p) s) em R inj
  rintro x ⟨w,no⟩
  obtain ⟨y,t,q,_⟩ := span (x :: s)
  have yes : y.fresh := by
    rcases fresh_split y with e|e
    · exact e
    have j := in_old.mp ((from_body e).1.push (t.at (x := u) (.inr (.inl rfl))))
    exact (j.1 h).elim
  refine ⟨y,⟨no,t⟩,q g ?_,fun _ z => t.at (.inr (.inr z)),yes⟩
  rintro v (rfl|rfl|e)
  · exact w
  · exact k
  exact m v e

def Omit (d : Value) (X : Value) := old (separate d.body (keep [X]))

theorem omitted (q : ¬d.fresh) : Inside u (Omit d x) ↔ Inside u d ∧ ¬Eqv u x := by
  constructor
  · intro m
    obtain ⟨a,b⟩ := in_old.mp m
    obtain ⟨t,k⟩ := (separation _ (keep_stable [x]) _).mp b
    exact ⟨(from_body q).2.push (in_old.mpr ⟨a,t⟩),
      fun e => k ⟨x,.inl rfl,(from_body a).symm.trans e⟩⟩
  rintro ⟨m,e⟩
  obtain ⟨a,b⟩ := in_old.mp ((from_body q).1.push m)
  refine in_old.mpr ⟨a,(separation _ (keep_stable [x]) _).mpr ⟨b,?_⟩⟩
  rintro ⟨v,t,k⟩
  have eq : v = x := single.mp t
  exact e ((from_body a).trans (eq ▸ k))

theorem omit_sub (d x : Value) : Sub (Omit d x) d :=
  plain_sub id fun _ m => ((separation _ (keep_stable [x]) _).mp m).1

def Misses (d : Value) (x a : Value) :=
  Inside x d ∧ (∃ s, Single x s ∧ ¬Inside s a) ∧
    ∀ u s, Inside u d → Single u s → ¬Eqv u x → Inside s a

theorem misses_inj (em : Cases) : Reflects (Misses d) := by
  intro x a y b s t e
  obtain ⟨w,r,k⟩ := s.2.1
  exact (em _).resolve_right fun n => k (e.2.push (t.2.2 x w s.1 r n))

theorem power_candidates (em : Cases) (m : HoldsAll l g)
    (p : Arg d g) (q : ¬d.fresh) : Plenty (Candidate g l) := by
  have big := (arg_data p).1
  obtain ⟨b,t,h,_⟩ := span l
  obtain ⟨s,avoid⟩ := pullback em reflects_single l
  apply Plenty.image (Plenty.remove (abundant em d big) s) em (Misses d) (misses_inj em)
  rintro x ⟨k,w⟩
  have inf : (Omit d x).large := still_many em (plain_many em big q) [x]
  let y := combine b (power (Omit d x) inf)
  refine ⟨y,⟨k,?_,?_⟩,combine_sub (h _ m) (power_sub inf p (omit_sub _ _)),
    fun _ f => combine_iff.mpr (.inl (t.at f)),.inr trivial⟩
  · obtain ⟨v,r,_,_⟩ := once x
    refine ⟨v,r,fun z => ?_⟩
    rcases combine_iff.mp z with j|j
    · exact w (avoid _ _ r ((t _).mp j))
    have bad := ((power_iff inf).mp j).push ((r x).mpr (.refl _))
    exact ((omitted q).mp bad).2 (.refl _)
  intro u v j r n
  apply combine_iff.mpr
  apply Or.inr
  apply (power_iff inf).mpr
  apply close
  constructor
  · intro z f
    have e := (r z).mp (direct_inside f)
    exact (omitted q).mpr ⟨e.symm.left j,fun eq => n (e.symm.trans eq)⟩
  intro a f
  have one := (r _).mp (arg_inside f (Sub.refl _))
  have two := (r _).mp (arg_inside f (empty_sub _))
  have eq := one.trans two.symm
  obtain ⟨z,zv,_⟩ := abundant em a (arg_data f).1 []
  exact (no_empty _ (eq.1.push zv)).elim

theorem avoid (em : Cases) (p : g.large) (m : HoldsAll l g) (b : Value) :
    Avoids g l b := by
  rcases fresh_split g with h|h
  · apply finish_avoidance
    rcases em (∃ u, u.fresh ∧ Inside u g) with ⟨u,j,k⟩|none
    · exact fresh_candidates em p m j k
    rcases fresh_parts h with ⟨u,f⟩|⟨d,f⟩
    · exact (none ⟨u,(point_data f).1,point_inside f⟩).elim
    exact power_candidates em m f (fun z => none ⟨d,z,arg_inside f (.refl _)⟩)
  exact avoid_plain em p h m b

end ReasonProblem.Diagrams.Extended
