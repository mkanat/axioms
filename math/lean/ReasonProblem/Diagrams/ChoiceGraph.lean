import ReasonProblem.Diagrams.OrderedPairs

/-! A choice graph for a family with no empty member. The old graph handles the
diagram part. The remaining inputs are presented by a finite list. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq
structure Selects (P : Value → Prop) (g : Value) : Prop where
  pairs : ∀ z, Inside z g → ∃ x y, Ordered x y z
  domain : ∀ x, P x ↔ ∃ y, Link g x y
  works : ∀ x y, Link g x y → Inside y x
  unique : ∀ x y v, Link g x y → Link g x v → Eqv y v

variable {a b g x y : Value} {P Q : Value → Prop}

theorem Selects.rewrite (h : Selects P g) (k : ∀ x, Q x ↔ P x) : Selects Q g :=
  ⟨h.pairs,fun x => (k x).trans (h.domain x),h.works,h.unique⟩

theorem lift_choice (em : Cases) (a : Name)
    (full : ∀ x, Inside x (old a) → ∃ y, Inside y x) :
    ∃ g, Selects (fun x => Inside x (old a)) g := by
  have some : ∀ u, u ∈ᵈ a → InhabitedByMember u := by
    intro u p
    obtain ⟨v,m⟩ := full _ (old_inside.mpr p)
    exact ⟨_,(in_old.mp m).2⟩
  obtain ⟨f,⟨pairs,total,unique⟩,correct⟩ := Diagrams.choice em _ some
  have info : ∀ z, Inside z (old f) → ∃ u v, u ∈ᵈ a ∧ Relates f u v ∧ Ordered (old u) (old v) z := by
    intro z m
    obtain ⟨p,q⟩ := in_old.mp m
    obtain ⟨u,v,k,e⟩ := pairs _ q
    exact ⟨u,v,k,e.left q,(ordered_old u v).change (.refl _) (.refl _)
      ((from_body p).trans (eqv_old.mpr e)).symm⟩
  have read : ∀ x y, Link (old f) x y →
      ∃ u v, u ∈ᵈ a ∧ Relates f u v ∧ Eqv x (old u) ∧ Eqv y (old v) := by
    rintro x y ⟨z,k,r⟩
    obtain ⟨u,v,h,t,w⟩ := info z k
    exact ⟨u,v,h,t,r.read w⟩
  refine ⟨old f,?_,?_,?_,?_⟩
  · intro z k
    obtain ⟨u,v,_,_,p⟩ := info _ k
    exact ⟨_,_,p⟩
  · intro x
    constructor
    · intro m
      obtain ⟨p,q⟩ := in_old.mp m
      obtain ⟨y,t⟩ := total _ q
      exact ⟨old y,_,old_inside.mpr t,
        (ordered_old _ _).change (from_body p).symm (.refl _) (.refl _)⟩
    rintro ⟨y,t⟩
    obtain ⟨u,v,k,_,e,_⟩ := read _ _ t
    exact e.symm.left (old_inside.mpr k)
  · intro x y t
    obtain ⟨u,v,_,k,e,d⟩ := read _ _ t
    exact (inside_congr d e).mpr (old_inside.mpr (correct _ _ k))
  intro x y z t j
  obtain ⟨u,v,_,k,e,d⟩ := read _ _ t
  obtain ⟨w,s,_,m,r,q⟩ := read _ _ j
  have same := eqv_old.mp (r.symm.trans e)
  have ok : Relates f u s := (ordered_congr same (.refl _)).left m
  exact d.trans ((eqv_old.mpr (unique u v s k ok)).trans q.symm)

theorem Selects.insert (h : Selects P g) (em : Cases) (m : Inside y x) :
    ∃ b, Selects (fun u => Eqv u x ∨ P u) b := by
  rcases em (P x) with done|no
  · obtain ⟨v,k⟩ := (h.domain _).mp done
    exact ⟨g,h.rewrite fun u => ⟨fun p => p.elim
      (fun e => (h.domain _).mpr ⟨v,k.change e.symm (.refl _)⟩) id,Or.inr⟩⟩
  obtain ⟨z,p⟩ := make_ordered x y
  obtain ⟨s,r,_⟩ := once z
  have read : ∀ u v, Link s u v ↔ Eqv u x ∧ Eqv v y := fun _ _ => at_one r p
  have apart : ∀ u v t, Link s u v → Link g u t → False := by
    intro u v t i j
    exact no ((h.domain x).mpr ⟨t,j.change ((read u v).mp i).1 (.refl _)⟩)
  refine ⟨combine s g,?_,?_,?_,?_⟩
  · intro w k
    rcases combine_iff.mp k with t|t
    · exact ⟨x,y,p.change (.refl _) (.refl _) ((r w).mp t).symm⟩
    exact h.pairs _ t
  · intro u
    constructor
    · rintro (e|q)
      · exact ⟨y,link_combine.mpr (.inl ((read _ _).mpr ⟨e,.refl _⟩))⟩
      obtain ⟨v,t⟩ := (h.domain u).mp q
      exact ⟨v,link_combine.mpr (.inr t)⟩
    rintro ⟨v,t⟩
    exact (link_combine.mp t).imp (fun j => ((read u v).mp j).1)
      (fun j => (h.domain u).mpr ⟨v,j⟩)
  · intro u v k
    rcases link_combine.mp k with j|j
    · obtain ⟨e,t⟩ := (read u v).mp j
      exact (inside_congr t e).mpr m
    exact h.works _ _ j
  intro u v w j k
  rcases link_combine.mp j with c|c <;> rcases link_combine.mp k with d|d
  · exact ((read _ _).mp c).2.trans ((read _ _).mp d).2.symm
  · exact (apart _ _ _ c d).elim
  · exact (apart _ _ _ d c).elim
  exact h.unique _ _ _ c d

theorem enlarge (em : Cases) (h : Selects P g) (l : List Value)
    (nonempty : ∀ x, Has x l → ∃ y, Inside y x) :
    ∃ b, Selects (fun u => Covers Eqv l u ∨ P u) b := by
  induction l with
  | nil =>
    exact ⟨g,h.rewrite fun _ => ⟨fun t => t.resolve_left fun ⟨_,e,_⟩ => e.elim,Or.inr⟩⟩
  | cons x l ih =>
    obtain ⟨f,r⟩ := ih (fun _ m => nonempty _ (.inr m))
    obtain ⟨y,m⟩ := nonempty x (.inl rfl)
    obtain ⟨b,k⟩ := r.insert em m
    refine ⟨b,k.rewrite fun u => (or_congr start Iff.rfl).trans ?_⟩
    exact ⟨fun p => p.elim (Or.imp id Or.inl) (fun w => .inr (.inr w)),
      fun p => p.elim (fun w => .inl (.inl w)) (Or.imp Or.inr id)⟩

def NoEmpty (a : Value) := ¬Inside (old empty) a

theorem excludes (h : NoEmpty a) {u : Value} (t : Arg u a) : False :=
  h (arg_inside t (empty_sub _))

theorem listed (h : NoEmpty a) : Inside x a ↔
    Covers Eqv a.entries x ∨ Inside x (old a.body) := by
  constructor
  · rintro (k|⟨v,p,r⟩|⟨_,p,_⟩)
    · exact .inr (in_old.mpr k)
    · exact .inl ⟨v,p,r⟩
    exact (excludes h p).elim
  rintro (⟨v,p,r⟩|m)
  · exact .inr (.inl ⟨v,p,r⟩)
  exact .inl (in_old.mp m)

theorem choice (em : Cases) (a : Value)
    (full : ∀ x, Inside x a → ∃ y, Inside y x) :
    ∃ g, Selects (fun x => Inside x a) g := by
  have k : NoEmpty a := by
    intro p
    obtain ⟨v,m⟩ := full _ p
    exact no_empty _ m
  obtain ⟨f,h⟩ := lift_choice em a.body (fun x m => full _ (.inl (in_old.mp m)))
  obtain ⟨g,r⟩ := enlarge em h a.entries (fun _ e => full _ (point_inside e))
  exact ⟨g,r.rewrite fun _ => listed k⟩

end ReasonProblem.Diagrams.Extended
