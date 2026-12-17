import ReasonProblem.Diagrams.Infinity

/-! A single numeral can index a child of a diagram. The diagonal uses
the child *labels* of a proposed bound, so even a diagram with repeated
copies, extra members and unused labels cannot bound all subsets. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Power (a b : Name) := ∀ x, x ∈ᵈ b ↔ Includes x a
def Bounds (a b : Name) := ∀ x, Includes x a → x ∈ᵈ b

def missing (b : Name) := segment (fun n => ¬ordinal n ∈ᵈ b.node n)

theorem escape (b : Name) : Includes (missing b) omega ∧ ¬missing b ∈ᵈ b := by
  constructor
  · intro x h
    obtain ⟨i,_,t⟩ := (assembled _ _ _).mp h
    exact (in_omega x).mpr ⟨i,t⟩
  rintro ⟨n,_,t⟩
  have e := (member_congr (.refl (ordinal n)) t.symm).trans (in_segment _ n)
  have no := fun h => e.mp h h
  exact no (e.mpr no)

theorem no_bound (b : Name) : ¬Bounds omega b :=
  fun h => (escape b).2 (h _ (escape b).1)

theorem no_power : ¬∃ b, Power omega b :=
  fun ⟨b,h⟩ => no_bound b fun x => (h x).mpr

/-- All previously considered infinite subsets survive a change of
naming. Even if the new members are named by an arbitrary type, one
row of numeral-indexed candidates cannot suffice. -/
theorem beyond_rows {T : Type} (belongs : Count → T → Prop) (row : Count → T) :
    ∃ P : Count → Prop, ∀ i, ¬∀ n, belongs n (row i) ↔ P n := by
  refine ⟨fun n => ¬belongs n (row n),fun i h => ?_⟩
  have no := fun t => (h i).mp t t
  exact no ((h i).mpr no)

def Series (a : Name) (R : Count → Name → Prop) :=
  (∀ n, ∃ x, R n x ∧ x ∈ᵈ a) ∧
  (∀ i j x y, R i x → R j y → x ≈ᵈ y → i = j)

/-- Distinct positions must designate different values. One position
may have many representatives. -/
theorem unbounded {a : Name} {R : Count → Name → Prop} (h : Series a R)
    (b : Name) : ¬Bounds a b := by
  intro bound
  let P := fun x => ∃ i y, R i y ∧ x ≈ᵈ y ∧ ¬x ∈ᵈ b.node i
  have stable : Respects P := by
    rintro x y t ⟨i,z,r,g,m⟩
    exact ⟨i,z,r,t.symm.trans g,fun k => m (t.symm.left k)⟩
  obtain ⟨i,_,e⟩ := bound (separate a P) fun x m => ((separation a stable x).mp m).1
  obtain ⟨x,r,m⟩ := h.1 i
  have no : ¬x ∈ᵈ b.node i := by
    intro yes
    obtain ⟨j,y,q,g,k⟩ := ((separation a stable x).mp (e.symm.right yes)).2
    exact k (h.2 i j x y r q g ▸ yes)
  exact no (e.right ((separation a stable x).mpr ⟨m,i,x,r,.refl _,no⟩))

def Bounded (a : Name) :=
  ∃ n, ∀ x, x ∈ᵈ a → ∃ i, i <ₙ n ∧ a.child i ∧ x ≈ᵈ a.node i

def sample (a : Name) (b : Count) :=
  collect (fun i => a.child i ∧ Selection.member i b = true) a

theorem encapsulate (P : Count → Prop) (dec : ∀ i, P i ∨ ¬P i) :
    ∀ n, ∃ b, ∀ i, Selection.member i b = true ↔ i <ₙ n ∧ P i := by
  apply Attach.every (fun n => ∃ b, ∀ i, Selection.member i b = true ↔ i <ₙ n ∧ P i)
  · exact ⟨zero,fun i => ⟨fun h => (not_lt_zero i (Selection.smaller h)).elim,
      fun h => (not_lt_zero i h.1).elim⟩⟩
  rintro n ⟨b,t⟩
  rcases dec n with yes|no
  · refine ⟨Selection.insert n b,fun i => (Selection.inserted _ _ _).trans ?_⟩
    constructor
    · rintro (rfl|h)
      · exact ⟨before _,yes⟩
      exact ⟨lt_next.mpr ((t i).mp h).1.le,((t i).mp h).2⟩
    rintro ⟨k,m⟩
    exact (lt_next.mp k).cases.imp id fun u => (t i).mpr ⟨u,m⟩
  refine ⟨b,fun i => (t i).trans ?_⟩
  exact ⟨fun h => ⟨lt_next.mpr h.1.le,h.2⟩,fun h =>
    ⟨(lt_next.mp h.1).cases.resolve_left (fun e => no (e ▸ h.2)),h.2⟩⟩

def finitePower (a : Name) := assemble (fun _ => True) (sample a)

theorem bounded_power (em : ∀ Q : Prop, Q ∨ ¬Q) {a : Name} (h : Bounded a) :
    Power a (finitePower a) := by
  obtain ⟨n,k⟩ := h
  intro x
  apply (assembled _ _ _).trans
  constructor
  · rintro ⟨b,_,t⟩ y m
    obtain ⟨i,⟨g,_⟩,q⟩ := (collected _ _ _).mp (t.right m)
    exact ⟨i,g,q⟩
  intro sub
  obtain ⟨b,t⟩ := encapsulate (fun i => a.node i ∈ᵈ x) (fun _ => em _) n
  refine ⟨b,trivial,extensionality.mpr fun y => Iff.trans ?_ (collected _ _ _).symm⟩
  constructor
  · intro m
    obtain ⟨i,l,c,q⟩ := k y (sub y m)
    exact ⟨i,⟨c,(t i).mpr ⟨l,q.left m⟩⟩,q⟩
  exact fun ⟨i,⟨_,g⟩,q⟩ => q.symm.left ((t i).mp g).2

end ReasonProblem.Diagrams
