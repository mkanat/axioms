import ReasonProblem.Diagrams.Fresh

/-! Diagonalization on an old set after any finite list of its members is
reserved. Removing finitely many marks leaves the input infinite. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Extended.Seq
variable {a b g v : Value} {l : List Value} {A B : Name}

theorem not_listed (p : Many a) (k : Lists l a) : False := by
  obtain ⟨x,m,h⟩ := p l
  exact h ((k x).mp m)

theorem old_many (em : Cases) (p : Many (old A)) : ¬Bounded A := by
  intro h
  obtain ⟨l,k⟩ := finite_old em h
  exact not_listed p k

theorem plain_many (em : Cases) (p : g.large) (q : ¬g.fresh) : ¬Bounded g.body :=
  old_many em (Plenty.keep (abundant em g p) fun _ m => (from_body q).1.push m)

def Marked (l : List Value) (x : Name) := Covers Eqv l (old x)
def keep (l : List Value) (x : Name) := ¬Marked l x

theorem marked_change {x y : Name} (e : x ≈ᵈ y) (h : Marked l x) : Marked l y := by
  obtain ⟨v,p,k⟩ := h
  exact ⟨v,p,(eqv_old.mpr e.symm).trans k⟩

theorem keep_stable (l : List Value) : Respects (keep l) :=
  fun e p q => p (marked_change e.symm q)

theorem still_many (em : Cases) (p : ¬Bounded A) (l : List Value) :
    ¬Bounded (separate A (keep l)) := by
  apply old_many em
  apply Plenty.keep (Plenty.remove (plenty_old em p) l)
  rintro x ⟨m,h⟩
  obtain ⟨q,k⟩ := in_old.mp m
  exact in_old.mpr ⟨q,(separation _ (keep_stable l) _).mpr
    ⟨k,fun ⟨v,t,u⟩ => h ⟨_,t,(from_body q).trans u⟩⟩⟩

theorem marked_escape (em : Cases) (p : ¬Bounded A) (B : Name) (l : List Value) :
    ∃ X, Includes X A ∧ (∀ x, x ∈ᵈ A → Marked l x → x ∈ᵈ X) ∧ ¬X ∈ᵈ B := by
  obtain ⟨R,r⟩ := infinite_series em (still_many em p l)
  let P := fun x => Marked l x ∨ ∃ i y, R i y ∧ x ≈ᵈ y ∧ ¬x ∈ᵈ B.node i
  have stable : Respects P := by
    rintro x y e (m|⟨i,z,t,g,k⟩)
    · exact .inl (marked_change e m)
    exact .inr ⟨i,z,t,e.symm.trans g,fun h => k (e.symm.left h)⟩
  refine ⟨separate A P,fun x m => ((separation _ stable x).mp m).1,
    fun x m t => (separation _ stable x).mpr ⟨m,.inl t⟩,?_⟩
  rintro ⟨i,_,e⟩
  obtain ⟨x,t,m⟩ := r.1 i
  obtain ⟨a,b⟩ := (separation _ (keep_stable l) x).mp m
  have no : ¬x ∈ᵈ B.node i := by
    intro k
    rcases ((separation _ stable x).mp (e.symm.right k)).2 with h|⟨j,y,q,d,h⟩
    · exact b h
    exact h (r.2 i j x y t q d ▸ k)
  exact no (e.right ((separation _ stable x).mpr ⟨a,.inr ⟨i,x,t,.refl _,no⟩⟩))

def HoldsAll (l : List Value) (a : Value) := ∀ x, Has x l → Inside x a

def Avoids (g : Value) (l : List Value) (b : Value) :=
  ∃ x, Sub x g ∧ HoldsAll l x ∧ ¬InBody x b ∧ ¬Covers Eqv b.entries x

theorem avoid_plain (em : Cases) (p : g.large) (q : ¬g.fresh)
    (m : HoldsAll l g) (b : Value) : Avoids g l b := by
  obtain ⟨X,k,h,e⟩ := marked_escape em (plain_many em p q) b.body l
  refine ⟨old X,plain_sub id k,?_,fun t => e t.2,?_⟩
  · intro u j
    obtain ⟨s,r⟩ := in_old.mp ((from_body q).1.push (m _ j))
    exact in_old.mpr ⟨s,h _ r ⟨u,j,(from_body s).symm⟩⟩
  rintro ⟨v,t,w⟩
  exact w.2.new (point_data (y := b) t).1

end ReasonProblem.Diagrams.Extended
