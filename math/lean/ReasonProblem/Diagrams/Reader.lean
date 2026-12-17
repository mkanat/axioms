import ReasonProblem.Diagrams.Replacement
import ReasonProblem.Possibility.Representation

/-! The domain test, equality and membership as formulas over numeral
positions and answer systems. A match of two diagrams can itself be
represented by a system and the induction test ranges over systems. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax Current Selection Possibility
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Reader (S : Type) where
  ask : S → Count → Bool
  allowed : S → Prop

namespace Reader
variable {S : Type} (r : Reader S)

def Full := ∀ P, Representation.Represents r.ask r.allowed P
def yes (s : S) (n : Count) := r.ask s n = true
def edge (s : S) (i j : Count) := r.yes s (key i j)

def domain (s : S) :=
  r.allowed s ∧ ∀ p, r.allowed p →
    (∀ i, (∀ j, r.edge s j i → r.yes p j) → r.yes p i) → ∀ i, r.yes p i

def link (s t : S) (i j : Count) :=
  ∃ u, r.allowed u ∧ Matches (r.edge s) (r.edge t) (r.edge u) ∧ r.edge u i j

def equal (s t : S) := r.link s t zero zero
def member (s t : S) := ∃ j, r.edge t j zero ∧ r.link s t zero j

variable {r}

theorem classical_logic (h : r.Full) : ∀ Q : Prop, Q ∨ ¬Q :=
  Representation.excluded_middle (read := r.ask) (allowed := r.allowed) zero h

theorem represent (h : r.Full) (E : Edges) :
    ∃ s, r.allowed s ∧ ∀ i j, r.edge s i j ↔ E i j := by
  obtain ⟨s,a,t⟩ := h (fun k => E (Arity.firstPart k) (Arity.secondPart k))
  refine ⟨s,a,fun i j => (t (key i j)).trans ?_⟩
  change E (Arity.firstPart (key i j)) (Arity.secondPart (key i j)) ↔ E i j
  rw [Arity.firstPart_key,Arity.secondPart_key]

theorem check (h : r.Full) {s : S} :
    r.domain s ↔ r.allowed s ∧ Founded (r.edge s) := by
  refine ⟨fun ⟨g,w⟩ => ⟨g,?_⟩, fun ⟨g,w⟩ => ⟨g,fun p _ => w (r.yes p)⟩⟩
  intro P step i
  obtain ⟨p,a,t⟩ := h P
  exact (t i).mp (w p a (fun k ih =>
    (t k).mpr (step k fun j q => (t j).mp (ih j q))) i)

def atNode (h : r.Full) (s : {s // r.domain s}) (i : Count) : Name :=
  ⟨r.edge s.val,((check h).mp s.property).2,i⟩

def value (h : r.Full) (s : {s // r.domain s}) := atNode h s zero

theorem link_iff (h : r.Full) (s t : {s // r.domain s}) (i j : Count) :
    r.link s.val t.val i j ↔ atNode h s i ≈ᵈ atNode h t j := by
  refine ⟨fun ⟨u,_,m,e⟩ => ⟨_,m,e⟩,?_⟩
  rintro ⟨R,m,e⟩
  obtain ⟨u,a,g⟩ := represent h R
  refine ⟨u,a,?_,(g i j).mpr e⟩
  intro x y k
  obtain ⟨f,b⟩ := m x y ((g x y).mp k)
  constructor
  · intro v p
    obtain ⟨w,q,z⟩ := f v p
    exact ⟨w,q,(g v w).mpr z⟩
  intro w q
  obtain ⟨v,p,z⟩ := b w q
  exact ⟨v,p,(g v w).mpr z⟩

theorem equal_iff (h : r.Full) (s t : {s // r.domain s}) :
    r.equal s.val t.val ↔ value h s ≈ᵈ value h t := link_iff h s t _ _

theorem member_iff (h : r.Full) (s t : {s // r.domain s}) :
    r.member s.val t.val ↔ value h s ∈ᵈ value h t :=
  exists_congr fun j => and_congr Iff.rfl (link_iff h s t zero j)

theorem covers (h : r.Full) (a : Name) : ∃ s, value h s ≈ᵈ a := by
  let b := collect a.child a
  have same : b ≈ᵈ a := extensionality.mpr fun x => collected _ _ x
  obtain ⟨s,p,g⟩ := represent h b.edge
  have wf : Founded (r.edge s) := fun P step =>
    b.induction P fun i ih => step i fun j m => ih j ((g j i).mp m)
  let t : {s // r.domain s} := ⟨s,(check h).mpr ⟨p,wf⟩⟩
  refine ⟨t,Same.trans ?_ same⟩
  refine ⟨Eq,?_,rfl⟩
  rintro i _ rfl
  exact ⟨fun j m => ⟨j,(g j i).mp m,rfl⟩,fun j m => ⟨j,(g j i).mpr m,rfl⟩⟩

end Reader
end ReasonProblem.Diagrams
