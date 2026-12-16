import Knowing.Votes

/-!
# The two lists supplied by a circuit with b negations

Every test in either list is a small monotone circuit on the original
wires. The difference between the counts of positive and negative
votes is exactly the output bit. It matters which list is longer.
-/

noncomputable section
namespace Knowing.Inversions.Dual
open Votes
open scoped Classical

variable {X : Type} {src A : Set (Signal X)} {s b t u : ℕ}

def Small (src : Set (Signal X)) (s : ℕ) (f : Signal X) :=
  ∃ t ≤ s, Computes src t f

def Signed (src : Set (Signal X)) (s M : ℕ) (f : Signal X) :=
  ∃ P N : List (Signal X),
    P.length = M ∧ N.length + 1 = M ∧ (∀ g ∈ P, Small src s g) ∧
    (∀ g ∈ N, Small src s g) ∧ ∀ x, votes P x = votes N x + bit (f x)

variable {f g : Signal X} {M : ℕ}

theorem Small.weaken (h : Small src s g) (k : s ≤ t) : Small src t g := by
  obtain ⟨_,le,c⟩ := h
  exact ⟨_,le.trans k,c⟩

private theorem transform (h : Signed src s M f) (gc : Computes src t g)
    (op : Bool) (k : t+s+1 ≤ u) : Signed src u M (binaryGate op g f) := by
  obtain ⟨P,N,p,n,a,d,e⟩ := h
  let v := binaryGate op g
  have good (l : List (Signal X)) (hl : ∀ w ∈ l, Small src s w) :
      ∀ w ∈ l.map v, Small src u w := by
    intro w hw
    obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hw
    obtain ⟨i,le,c⟩ := hl _ hr
    exact ⟨_,by omega,combine gc c op⟩
  refine ⟨P.map v,N.map v,by simpa,by simpa,good _ a,good _ d,fun x => ?_⟩
  have retain (l : List (Signal X)) (h : ∀ r, v r x ↔ r x) :
      votes (l.map v) x = votes l x := by
    induction l with
    | nil => rfl
    | cons r l ih => simp [h,ih]
  have drop (l : List (Signal X)) (p : Prop) (h : ∀ r, v r x ↔ p) :
      votes (l.map v) x = l.length * bit p := by
    induction l with
    | nil => simp
    | cons r l ih => simp [h,ih,add_mul,add_comm]
  change votes (P.map v) x = votes (N.map v) x + bit (v f x)
  by_cases r : ∀ w, v w x ↔ w x
  · rw [retain P r,retain N r,propext (r f)]
    exact e x
  have fixed : ∀ w, v w x ↔ g x := by
    cases op <;> by_cases a : g x <;> simp [v,binaryGate,a] at *
  rw [drop P _ fixed,drop N _ fixed,propext (fixed f),p,← n,Nat.succ_mul]

theorem signed (c : Code src s b A) (out : f ∈ A)
    (constants : ∀ p : Prop, (fun _ => p) ∈ src) :
    Signed src ((b+1)*(s+1)) (2^b) f := by
  induction b generalizing s A f with
  | zero =>
    refine ⟨[f],[],by simp,by simp,?_,by simp,by simp⟩
    exact fun g h => (List.mem_singleton.mp h).symm ▸
      (show Small src ((0+1)*(s+1)) f from ⟨s,by simp,A,zero c,out⟩)
  | succ b ih =>
    obtain ⟨t,u,B,g,sz,pre,hg,post⟩ := first c
    obtain ⟨_,a,c₀,ha,e₀⟩ := freeze pre post out constants False
    obtain ⟨_,d,c₁,hd,e₁⟩ := freeze pre post out constants True
    have gc : Computes src t g := ⟨B,zero pre,hg⟩
    have k : t+(b+1)*(t+u+1)+1 ≤ (b+1+1)*(s+1) := by
      rw [Nat.succ_mul (b+1),← sz,Nat.mul_succ (b+1) (t+u+1)]
      omega
    obtain ⟨P,N,p,n,ap,an,v⟩ := transform (ih c₀ ha) gc false k
    obtain ⟨Q,R,q,r,bp,bn,w⟩ := transform (ih c₁ hd) gc true k
    refine ⟨P++Q,g::(N++R),?_,?_,?_,?_,fun x => ?_⟩
    · rw [pow_succ,List.length_append]; omega
    · rw [pow_succ,List.length_cons,List.length_append]; omega
    · exact fun j hj => (List.mem_append.mp hj).elim (ap j) (bp j)
    · intro j hj
      rcases List.mem_cons.mp hj with rfl|old
      · exact ⟨t,by omega,gc⟩
      exact (List.mem_append.mp old).elim (an j) (bn j)
    have cat (l m : List (Signal X)) : votes (l++m) x = votes l x + votes m x := by
      simp [votes]
    rw [add,cat,cat,v,w]
    by_cases p : g x
    · simp [binaryGate,p,e₁ x (iff_true_intro p),bit]
      omega
    simp [binaryGate,p,e₀ x (iff_false_intro p),bit]
    omega

end Knowing.Inversions.Dual
