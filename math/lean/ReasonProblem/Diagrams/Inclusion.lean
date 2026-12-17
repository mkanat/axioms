import ReasonProblem.Diagrams.Descriptions

/-! Inclusion follows the finite test on two descriptions. Encode the positive
rules by closure, then unfold them in both directions. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Rel := Value → Value → Prop

def InBody (x a : Value) := ¬x.fresh ∧ x.body ∈ᵈ a.body
def Direct (x a : Value) := InBody x a ∨ Point x a

def Pass (R : Rel) (x b : Value) :=
  InBody x b ∨ (∃ v, Point v b ∧ R x v ∧ R v x) ∨ ∃ g, Arg g b ∧ R x g

def Step (R : Rel) (a b : Value) :=
  (∀ x, Direct x a → Pass R x b) ∧
    ∀ g, Arg g a → ∃ h, Arg h b ∧ R g h

def Sub (a b : Value) := ∀ R : Rel, (∀ x y, Step R x y → R x y) → R a b
def Eqv (x y : Value) := Sub x y ∧ Sub y x
def Inside := Pass Sub

variable {a b c x y z u g : Value}

theorem Step.mono {R S : Rel} (f : ∀ x y, R x y → S x y) (e : Step R a b) :
    Step S a b := by
  constructor
  · intro x h
    rcases e.1 _ h with p|⟨v,m,r,t⟩|⟨g,q,r⟩
    · exact .inl p
    · exact .inr (.inl ⟨v,m,f _ _ r,f _ _ t⟩)
    exact .inr (.inr ⟨g,q,f _ _ r⟩)
  intro g h
  obtain ⟨w,k,q⟩ := e.2 _ h
  exact ⟨w,k,f _ _ q⟩

theorem close (h : Step Sub a b) : Sub a b :=
  fun R k => k _ _ (h.mono fun _ _ p => p R k)

theorem Sub.out (h : Sub a b) : Step Sub a b :=
  h (Step Sub) fun _ _ s => s.mono fun _ _ e => close e

theorem Sub.direct (h : Sub a b) (p : Direct x a) : Inside x b := h.out.1 _ p
theorem Sub.rule (h : Sub a b) (p : Arg g a) : ∃ v, Arg v b ∧ Sub g v := h.out.2 _ p

theorem Sub.refl (a : Value) : Sub a a := by
  apply below (fun a => Sub a a) _ a
  intro y points gens
  apply close
  refine ⟨?_,fun g h => ⟨g,h,gens _ h⟩⟩
  rintro v (p|p)
  · exact .inl p
  exact .inr (.inl ⟨v,p,points _ p,points _ p⟩)

theorem Eqv.refl (a : Value) : Eqv a a := ⟨.refl a,.refl a⟩
theorem Eqv.symm (h : Eqv a b) : Eqv b a := ⟨h.2,h.1⟩
theorem direct_inside (h : Direct x a) : Inside x a := (Sub.refl a).direct h
theorem point_inside (h : Point x a) : Inside x a := direct_inside (.inr h)
theorem arg_inside (p : Arg g a) (h : Sub x g) : Inside x a := .inr (.inr ⟨g,p,h⟩)

theorem Sub.new (h : Sub a b) (s : a.fresh) : b.fresh := by
  rcases fresh_parts s with ⟨v,p⟩|⟨g,p⟩
  · rcases h.direct (.inr p) with q|⟨u,q,_⟩|⟨u,q,_⟩
    · exact (q.1 (point_data p).1).elim
    · exact (point_data q).2
    exact (arg_data q).2.1
  obtain ⟨u,q,_⟩ := h.rule p
  exact (arg_data q).2.1

theorem Sub.trans (h : Sub a b) (k : Sub b c) : Sub a c := by
  refine below (fun y => ∀ x z, Sub x y → Sub y z → Sub x z) ?_ b a c h k
  intro y points gens x z r t
  apply close
  constructor
  · intro u p
    rcases r.direct p with j|⟨v,q,e,d⟩|⟨g,q,e⟩
    · exact t.direct (.inl j)
    · rcases t.direct (.inr q) with j|⟨w,j,l,m⟩|⟨w,j,l⟩
      · exact (j.1 (point_data q).1).elim
      · exact .inr (.inl ⟨w,j,points _ q _ _ e l,points _ q _ _ m d⟩)
      exact arg_inside j (points _ q _ _ e l)
    obtain ⟨w,j,l⟩ := t.rule q
    exact arg_inside j (gens _ q _ _ e l)
  intro g p
  obtain ⟨v,q,e⟩ := r.rule p
  obtain ⟨w,j,l⟩ := t.rule q
  exact ⟨_,j,gens _ q _ _ e l⟩

theorem Eqv.trans (h : Eqv a b) (k : Eqv b c) : Eqv a c :=
  ⟨h.1.trans k.1,k.2.trans h.2⟩

theorem Sub.in_body (p : ¬b.fresh) (h : Sub a b) : Includes a.body b.body := by
  intro x m
  rcases h.direct (x := old x) (.inl ⟨id,m⟩) with e|⟨_,q,_⟩|⟨_,q,_⟩
  · exact e.2
  · exact (p (point_data q).2).elim
  exact (p (arg_data q).2.1).elim

theorem plain_sub (p : ¬a.fresh) (k : Includes a.body b.body) : Sub a b := by
  apply close
  refine ⟨?_,fun _ t => (p (arg_data t).2.1).elim⟩
  rintro x (⟨q,e⟩|j)
  · exact .inl ⟨q,k _ e⟩
  exact (p (point_data j).2).elim

theorem from_body (p : ¬a.fresh) : Eqv a (old a.body) :=
  ⟨plain_sub p (fun _ => id),plain_sub id (fun _ => id)⟩

theorem sub_old {A B : Name} : Sub (old A) (old B) ↔ Includes A B :=
  ⟨fun h => h.in_body id,fun h => plain_sub id h⟩

theorem eqv_old {A B : Name} : Eqv (old A) (old B) ↔ A ≈ᵈ B :=
  ⟨fun h => extensionality.mpr fun _ => ⟨h.1.in_body id _,h.2.in_body id _⟩,
    fun h => ⟨sub_old.mpr fun _ => h.right,sub_old.mpr fun _ => h.symm.right⟩⟩

theorem Eqv.left (e : Eqv x y) (m : Inside x a) : Inside y a := by
  rcases m with ⟨p,q⟩|⟨v,k,s,t⟩|⟨v,k,s⟩
  · have r : ¬y.fresh := fun h => p (e.2.new h)
    have same : x.body ≈ᵈ y.body :=
      eqv_old.mp ((from_body p).symm.trans (e.trans (from_body r)))
    exact .inl ⟨r,same.left q⟩
  · exact .inr (.inl ⟨v,k,e.2.trans s,t.trans e.1⟩)
  exact arg_inside k (e.2.trans s)

theorem Sub.push (h : Sub a b) (m : Inside x a) : Inside x b := by
  rcases m with p|⟨v,q,r,t⟩|⟨g,q,r⟩
  · exact h.direct (.inl p)
  · exact Eqv.left ⟨t,r⟩ (h.direct (.inr q))
  obtain ⟨u,j,l⟩ := h.rule q
  exact arg_inside j (r.trans l)

theorem inside_congr (e : Eqv x y) (k : Eqv a b) : Inside x a ↔ Inside y b :=
  ⟨fun h => k.1.push (e.left h),fun h => k.2.push (e.symm.left h)⟩

theorem in_old {a : Name} : Inside x (old a) ↔ ¬x.fresh ∧ x.body ∈ᵈ a := by
  refine ⟨?_,Or.inl⟩
  rintro (h|⟨_,p,_⟩|⟨_,p,_⟩)
  · exact h
  · exact p.elim
  exact p.elim

theorem old_inside {a b : Name} : Inside (old a) (old b) ↔ a ∈ᵈ b :=
  in_old.trans ⟨And.right,fun e => ⟨id,e⟩⟩

end ReasonProblem.Diagrams.Extended
