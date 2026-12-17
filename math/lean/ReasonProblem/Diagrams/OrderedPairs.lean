import ReasonProblem.Diagrams.MoreSets

/-! Kuratowski pairs in the enlarged interpretation, including the case of
coincident entries. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Ordered (x y z : Value) := ∃ i j, Pairs x x i ∧ Pairs x y j ∧ Pairs i j z

variable {x y u v a b c i j s t z w : Value}

theorem make_ordered (x y : Value) : ∃ z, Ordered x y z := by
  obtain ⟨i,p⟩ := pairing x x
  obtain ⟨j,q⟩ := pairing x y
  obtain ⟨z,k⟩ := pairing i j
  exact ⟨z,i,j,p,q,k⟩

theorem ordered_old (a b : Name) : Ordered (old a) (old b) (old (ordered a b)) :=
  ⟨_,_,old_pair _ _,old_pair _ _,old_pair _ _⟩

theorem Pairs.left (p : Pairs x y z) : Inside x z := (p x).mpr (.inl (.refl _))
theorem Pairs.right (p : Pairs x y z) : Inside y z := (p y).mpr (.inr (.refl _))

theorem Pairs.change (h : Pairs x y z) (p : Eqv x u) (q : Eqv y v) (e : Eqv z w) :
    Pairs u v w :=
  fun a => ((inside_congr (.refl _) e.symm).trans (h a)).trans
    (or_congr ⟨fun t => t.trans p,fun t => t.trans p.symm⟩
      ⟨fun t => t.trans q,fun t => t.trans q.symm⟩)

theorem Ordered.change (h : Ordered x y z) (p : Eqv x u) (q : Eqv y v) (e : Eqv z w) :
    Ordered u v w := by
  obtain ⟨i,j,f,g,k⟩ := h
  exact ⟨i,j,f.change p p (.refl _),g.change p q (.refl _),k.change (.refl _) (.refl _) e⟩

theorem Pairs.one (p : Pairs x x z) (h : Inside a z) : Eqv a x :=
  ((p a).mp h).elim id id

theorem Ordered.first (h : Ordered x y z) (k : Ordered u v z) : Eqv x u := by
  obtain ⟨i,j,p,q,r⟩ := h
  obtain ⟨s,t,f,_,d⟩ := k
  apply f.one
  exact ((r _).mp d.left).elim (fun e => e.2.push p.left) (fun e => e.2.push q.left)

theorem Ordered.either (h : Ordered x y z) (k : Ordered u v z) : Eqv y u ∨ Eqv y v := by
  obtain ⟨i,j,_,q,r⟩ := h
  obtain ⟨s,t,f,g,d⟩ := k
  rcases (d _).mp r.right with e|e
  · exact .inl (f.one (e.1.push q.right))
  exact (g _).mp (e.1.push q.right)

theorem Ordered.read (h : Ordered x y z) (k : Ordered u v z) : Eqv x u ∧ Eqv y v := by
  refine ⟨h.first k,?_⟩
  rcases h.either k with p|p
  · rcases k.either h with q|q
    · exact p.trans ((h.first k).symm.trans q.symm)
    exact q.symm
  exact p

def Link (g x y : Value) := ∃ z, Inside z g ∧ Ordered x y z

theorem Link.change (h : Link a x y) (p : Eqv x u) (q : Eqv y v) : Link a u v := by
  obtain ⟨z,k,r⟩ := h
  exact ⟨z,k,r.change p q (.refl _)⟩

theorem at_one (p : Single z a) (k : Ordered x y z) :
    Link a u v ↔ Eqv u x ∧ Eqv v y := by
  constructor
  · rintro ⟨w,m,t⟩
    exact t.read (k.change (.refl _) (.refl _) ((p _).mp m).symm)
  exact fun ⟨e,f⟩ => ⟨z,(p z).mpr (.refl _),k.change e.symm f.symm (.refl _)⟩

theorem link_combine : Link (combine a b) x y ↔ Link a x y ∨ Link b x y := by
  constructor
  · rintro ⟨z,m,t⟩
    exact (combine_iff.mp m).imp (fun p => ⟨z,p,t⟩) (fun p => ⟨z,p,t⟩)
  rintro (⟨z,m,t⟩|⟨z,m,t⟩)
  · exact ⟨z,combine_iff.mpr (.inl m),t⟩
  exact ⟨z,combine_iff.mpr (.inr m),t⟩

end ReasonProblem.Diagrams.Extended
