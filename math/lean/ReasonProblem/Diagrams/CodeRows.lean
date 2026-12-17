import ReasonProblem.Diagrams.Codes

/-! A finite history checks the code of a particular numeral. The history can
be extended at the next row by one witness. Any two histories give the same
membership answers. -/
namespace ReasonProblem.Diagrams.Coding
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Quantity CollectionOrderSyntax Selection

variable {D O I V : Type} {E M : D → D → Prop} {F : Frame E M O I}

def Row (w : Bit) (i : Count) (s : Bit) := ∀ j, w (key i j) ↔ s j
def row (w : Bit) (i : Count) := fun j => w (key i j)

def extend (w : Bit) (n : Count) (s : Bit) : Bit :=
  fun k => (Arity.firstPart k = n ∧ s (Arity.secondPart k)) ∨
    (Arity.firstPart k ≠ n ∧ w k)

variable {w s t : Bit} {n i : Count}

theorem new_row (w : Bit) (n : Count) (s : Bit) : Row (extend w n s) n s := by
  intro j
  unfold extend
  rw [Arity.firstPart_key,Arity.secondPart_key]
  exact ⟨fun p => p.elim And.right (fun h => (h.1 rfl).elim),fun p => .inl ⟨rfl,p⟩⟩

theorem earlier (t : Bit) (h : i <ₙ n) (k : Row w i s) : Row (extend w n t) i s := by
  intro j
  unfold extend
  rw [Arity.firstPart_key]
  exact ⟨fun p => p.elim (fun e => (h.ne e.1).elim) (fun e => (k _).mp e.2),
    fun p => .inr ⟨h.ne,(k _).mpr p⟩⟩

namespace Codes
variable (A : Codes F V)

def Run (w : Bit) (n : Count) :=
  (∃ s, Row w zero s ∧ A.isZero s) ∧
  ∀ i, i <ₙ n → ∃ s t, Row w i s ∧ Row w (next i) t ∧ A.isNext s t

def Trace (s : Bit) (n : Count) := ∃ w, A.Run w n ∧ ∃ t, Row w n t ∧ A.mem t s

theorem same_row (p : Row w i s) (q : Row w i t) {x : D} (r : A.names s x) :
    A.names t x := A.bits s t (fun j => (p j).symm.trans (q j)) x r

theorem last (o : Ordinals F) (r : A.Run w n) (h : Row w n s)
    {x : D} (k : F.num n x) : A.names s x := by
  refine Attach.every (fun i => A.Run w i → ∀ t, Row w i t → ∀ y, F.num i y → A.names t y)
    ?_ ?_ n r s h x k
  · rintro ⟨⟨u,p,z⟩,_⟩ t q y e
    exact A.same_row p q ((A.zero_iff o e).mp z)
  intro i ih p t q y e
  obtain ⟨u,v,a,b,c⟩ := p.2 i (before i)
  obtain ⟨z,j⟩ := F.numbers i
  have small : A.Run w i := ⟨p.1,fun m d => p.2 m (lt_next.mpr d.le)⟩
  exact A.same_row b q ((A.next_iff o j e (ih small _ a _ j)).mp c)

theorem runs (o : Ordinals F) : ∀ n, ∃ w, A.Run w n := by
  apply Attach.every (fun n => ∃ w, A.Run w n)
  · obtain ⟨x,h⟩ := F.numbers zero
    obtain ⟨s,p⟩ := A.onto x
    exact ⟨_,⟨s,new_row (fun _ => False) zero s,(A.zero_iff o h).mpr p⟩,
      fun _ k => (not_lt_zero _ k).elim⟩
  rintro i ⟨w,d⟩
  obtain ⟨x,h⟩ := F.numbers i
  obtain ⟨y,k⟩ := F.numbers (next i)
  obtain ⟨t,p⟩ := A.onto y
  have u : Row w i (row w i) := fun _ => Iff.rfl
  obtain ⟨s,a,b⟩ := d.1
  refine ⟨extend w (next i) t,⟨s,earlier t (lt_next.mpr (first i)) a,b⟩,fun j g => ?_⟩
  rcases (lt_next.mp g).cases with rfl|f
  · exact ⟨_,_,earlier _ g u,new_row _ _ _,(A.next_iff o h k (A.last o d u h)).mpr p⟩
  obtain ⟨v,r,q,e,c⟩ := d.2 j f
  exact ⟨v,r,earlier _ g q,earlier _ f.keep e,c⟩

theorem trace_iff (o : Ordinals F) {x y : D} (h : A.names s x) (k : F.num n y) :
    A.Trace s n ↔ M y x := by
  constructor
  · rintro ⟨w,p,t,u,m⟩
    exact (A.atName (A.last o p u k) h).mp m
  intro j
  obtain ⟨w,p⟩ := A.runs o n
  have r : Row w n (row w n) := fun _ => Iff.rfl
  exact ⟨_,p,_,r,(A.atName (A.last o p r k) h).mpr j⟩

end Codes

namespace Codes
variable (A : Codes F V)

/-- Only rows up to the specified numeral have to be supplied.
The rows can be varied arbitrarily past that numeral. -/
theorem restrict_rows (h : A.Run w n) {v : Bit}
    (k : ∀ i, i ≤ₙ n → ∀ j, v (key i j) ↔ w (key i j)) : A.Run v n := by
  have save {i s} (q : i ≤ₙ n) (t : Row w i s) : Row v i s :=
    fun j => (k _ q _).trans (t j)
  obtain ⟨s,p,q⟩ := h.1
  refine ⟨⟨s,save (Quantity.first _) p,q⟩,fun i e => ?_⟩
  obtain ⟨u,t,g,b,f⟩ := h.2 _ e
  exact ⟨u,t,save e.le g,save e b,f⟩

theorem finite_rows (o : Ordinals F) (n : Count) :
    ∃ w, A.Run w n ∧ ∀ i, n <ₙ i → ∀ j, ¬w (key i j) := by
  obtain ⟨w,p⟩ := A.runs o n
  let v := fun k => Arity.firstPart k ≤ₙ n ∧ w k
  refine ⟨v,A.restrict_rows p ?_,?_⟩
  · intro i h j
    unfold v
    rw [Arity.firstPart_key]
    exact ⟨And.right,fun t => ⟨h,t⟩⟩
  intro i h j
  unfold v
  rw [Arity.firstPart_key]
  exact fun e => h.not_le e.1

end Codes

end ReasonProblem.Diagrams.Coding
