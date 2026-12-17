import ReasonProblem.Diagrams.Equality

/-! One name for the selected entries of a supplied sequence of names.
The index and the old node together identify a node of a disjoint copy.
The unused numeral zero becomes the new root. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current Selection Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable (P : Count → Prop) (f : Count → Name)

def copies (u v : Count) :=
  (v = zero ∧ ∃ i, P i ∧ u = key i (f i).root) ∨
  ∃ i j k, u = key i j ∧ v = key i k ∧ (f i).edge j k

theorem key_ne (i j : Count) : key i j ≠ zero :=
  fun e => not_lt_zero _ (e ▸ key_left j i)

theorem within (i u k : Count) :
    copies P f u (key i k) ↔ ∃ j, u = key i j ∧ (f i).edge j k := by
  constructor
  · rintro (⟨e,_⟩|⟨a,j,b,h,t,w⟩)
    · exact (key_ne _ _ e).elim
    obtain ⟨rfl,rfl⟩ := key_unique _ _ _ _ t
    exact ⟨j,h,w⟩
  exact fun ⟨j,e,m⟩ => .inr ⟨i,j,k,e,rfl,m⟩

theorem at_root (u : Count) :
    copies P f u zero ↔ ∃ i, P i ∧ u = key i (f i).root := by
  constructor
  · rintro (⟨_,h⟩|⟨i,_,k,_,t,_⟩)
    · exact h
    exact (key_ne i k t.symm).elim
  exact fun h => .inl ⟨rfl,h⟩

theorem copies_founded : Founded (copies P f) := by
  intro Q step
  have sub (i : Count) : ∀ k, Q (key i k) := by
    apply (f i).induction (fun k => Q (key i k))
    intro k ih
    apply step
    intro u h
    obtain ⟨j,rfl,m⟩ := (within P f i u k).mp h
    exact ih j m
  exact fun v => step v fun u h => by
    rcases h with ⟨_,i,_,rfl⟩|⟨i,j,_,rfl,_⟩
    · exact sub i _
    exact sub i j

def assemble : Name := ⟨copies P f,copies_founded P f,zero⟩

theorem copy (i k : Count) : (assemble P f).node (key i k) ≈ᵈ (f i).node k := by
  refine ⟨fun u v => u = key i v,?_,rfl⟩
  rintro _ v rfl
  exact ⟨fun u h => by
    obtain ⟨j,e,m⟩ := (within P f i u v).mp h
    exact ⟨j,m,e⟩,
    fun j m => ⟨key i j,(within P f i _ v).mpr ⟨j,rfl,m⟩,rfl⟩⟩

theorem assembled (x : Name) :
    x ∈ᵈ assemble P f ↔ ∃ i, P i ∧ x ≈ᵈ f i := by
  constructor
  · rintro ⟨u,h,t⟩
    obtain ⟨i,p,rfl⟩ := (at_root P f u).mp h
    exact ⟨i,p,t.trans (copy _ _ _ _)⟩
  rintro ⟨i,p,t⟩
  exact ⟨_,(at_root P f _).mpr ⟨i,p,rfl⟩,t.trans (copy P f i (f i).root).symm⟩

/-- The rows can share one diagram. In particular, duplicate members
can be retained or dropped. -/
def collect (a : Name) := assemble P a.node

theorem collected (a x : Name) :
    x ∈ᵈ collect P a ↔ ∃ i, P i ∧ x ≈ᵈ a.node i := assembled _ _ _

def Includes (a b : Name) := ∀ x, x ∈ᵈ a → x ∈ᵈ b

def Respects (Q : Name → Prop) := ∀ {a b}, a ≈ᵈ b → Q a → Q b

def separate (a : Name) (Q : Name → Prop) :=
  collect (fun i => a.child i ∧ Q (a.node i)) a

theorem separation (a : Name) {Q : Name → Prop} (stable : Respects Q) (x : Name) :
    x ∈ᵈ separate a Q ↔ x ∈ᵈ a ∧ Q x := by
  apply (collected _ _ _).trans
  exact ⟨fun ⟨i,⟨h,p⟩,t⟩ => ⟨⟨i,h,t⟩,stable t.symm p⟩,
    fun ⟨⟨i,h,t⟩,p⟩ => ⟨i,⟨h,stable t p⟩,t⟩⟩

def empty : Name := ⟨fun _ _ => False,fun _ step i => step i fun _ h => h.elim,zero⟩

theorem empty_set (x : Name) : ¬x ∈ᵈ empty := fun ⟨_,h,_⟩ => False.elim h

def pair (a b : Name) := assemble (fun _ => True)
  (fun i => if agrees i zero then a else b)

theorem pairing (a b x : Name) : x ∈ᵈ pair a b ↔ x ≈ᵈ a ∨ x ≈ᵈ b := by
  apply (assembled _ _ _).trans
  constructor
  · rintro ⟨i,_,t⟩
    cases e : agrees i zero with
    | false => rw [e] at t; exact .inr t
    | true => rw [e] at t; exact .inl t
  rintro (h|h)
  · refine ⟨zero,trivial,?_⟩
    rw [ite_eq_left ((agrees_iff _ _).mpr rfl)]
    exact h
  refine ⟨next zero,trivial,?_⟩
  rw [ite_eq_right (fun t => Arithmetic.no_zero _ ((agrees_iff _ _).mp t))]
  exact h

def union (a : Name) := collect (fun j => ∃ i, a.child i ∧ a.edge j i) a

theorem in_union (a x : Name) :
    x ∈ᵈ union a ↔ ∃ b, b ∈ᵈ a ∧ x ∈ᵈ b := by
  apply (collected _ _ _).trans
  constructor
  · rintro ⟨j,⟨i,e,g⟩,t⟩
    exact ⟨_,child_mem e,j,g,t⟩
  rintro ⟨b,⟨i,e,r⟩,m⟩
  obtain ⟨j,g,t⟩ := r.right m
  exact ⟨j,⟨i,e,g⟩,t⟩

end ReasonProblem.Diagrams
