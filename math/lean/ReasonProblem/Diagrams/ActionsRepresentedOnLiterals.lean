import ReasonProblem.Diagrams.AProgramOnWritings

/-! What it means for a step to be expressible inside the
model. It may behave arbitrarily on objects with no external spelling.
The formulas can have parameters. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

def Expresses (K : Carrier U) (p : Sign → Sign) (r : Obj U → Obj U → Prop) :=
  ∀ s z, r (K.literal s) z ↔ z ≈ᵛ K.literal (p s)

def Expressible (K : Carrier U) (p : Sign → Sign) := ∃ r, Relation r ∧ Expresses K p r

def Available (K : Carrier U) (q : Sign → Bool) :=
  ∃ r, Property r ∧ ∀ s, r (K.literal s) ↔ q s = true

theorem always (K : Carrier U) : Available K silent :=
  ⟨fun _ => False,fun _ => Says.falsehood _,fun _ => ⟨False.elim,fun e => Bool.false_ne_true e⟩⟩

theorem source (K : Carrier U) (x : Obj U) (q : Sign → Bool)
    (h : ∀ s, K.literal s ∈ᵛ x ↔ q s = true) : Available K q :=
  ⟨fun t => t ∈ᵛ x,fun u => u.mem (.param _),h⟩

theorem unchanged (K : Carrier U) : Expressible K id :=
  ⟨fun x z => z ≈ᵛ x,fun i j => j.eq i,fun _ _ => Iff.rfl⟩

theorem constant (K : Carrier U) (u : Sign) : Expressible K (fun _ => u) :=
  ⟨fun _ z => z ≈ᵛ K.literal u,fun _ j => j.eq (.param _),fun _ _ => Iff.rfl⟩

variable {p q : Sign → Sign}

theorem Expressible.thenDo (a : Expressible K p) (b : Expressible K q) :
    Expressible K (fun s => q (p s)) := by
  obtain ⟨r,h,t⟩ := a
  obtain ⟨k,u,v⟩ := b
  refine ⟨fun x z => ∃ y, r x y ∧ k y z,?_,?_⟩
  · intro C x z i j
    apply Says.existsOne
    exact (h i.old (.here _)).and (u (.here _) j.old)
  intro s z
  refine ⟨?_,fun e => ⟨_,(t s _).mpr (.refl _),(v _ _).mpr e⟩⟩
  rintro ⟨_,l,w⟩
  exact (v _ _).mp ((Relation.respects u ((t _ _).mp l) (.refl _)).mp w)

theorem Expressible.build (a : Expressible K p) (b : Expressible K q) :
    Expressible K (fun s => fork (p s) (q s)) := by
  obtain ⟨r,h,t⟩ := a
  obtain ⟨k,u,v⟩ := b
  refine ⟨fun x z => ∃ y w, r x y ∧ k x w ∧ z ≈ᵛ K.bracket y w,?_,?_⟩
  · intro C x z i j
    apply Says.existsOne
    apply Says.existsOne
    have l := (Term.here C).old
    have s := Term.here C.more
    exact (h i.old.old l).and ((u i.old.old s).and (j.old.old.eq (K.bracketTerm l s)))
  intro s z
  refine ⟨?_,fun e => ⟨_,_,(t s _).mpr (.refl _),(v s _).mpr (.refl _),e⟩⟩
  rintro ⟨_,_,l,w,e⟩
  exact e.trans (K.bracketEq ((t s _).mp l) ((v s _).mp w))

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
