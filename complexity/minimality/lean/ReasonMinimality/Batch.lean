import ReasonMinimality.Irreducible

/-! A sharp transfer factor for actual iterations of fresh creation. -/
namespace ReasonMinimality.Observer
open ReasonAlgorithm ReasonMinimality.Transfer

inductive Many : ℕ → Stock → Stock → Prop
  | done (w) : Many 0 w w
  | more {w v z k} : steps .create w none v (.act .create) → Many k v z → Many (k+1) w z

theorem possible (k : ℕ) (x : Stock) : ∃ y, Many k x y := by
  induction k generalizing x with
  | zero => exact ⟨_,.done _⟩
  | succ k ih =>
    let _ : Nontrivial x.I := ⟨x.x,x.a,x.xa⟩
    obtain ⟨s,e,_⟩ := x.s.fresh
    obtain ⟨z,h⟩ := ih (grow x s)
    exact ⟨z,.more (.add x s e) h⟩

theorem increase {k w z} (h : Many k w z) : size z = size w + k := by
  induction h with
  | done => rfl
  | @more w v z n t _ ih =>
    cases t
    change size z = Fintype.card w.I + (n+1)
    change size z = Fintype.card (Option w.I) + n at ih
    rw [Fintype.card_option] at ih
    omega

def chain : ℕ → Run
  | 0 => .done
  | k+1 => .seq (.act .create) (chain k)

theorem charge (k : ℕ) : work (bill (chain k)) = k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [chain,sequence,plus_work,ih]
    exact Nat.one_add _

def loop (k : ℕ) : Code Action Reply Unit where
  L := Fin (k+1)
  start := ⟨k,by omega⟩
  atLabel l := if l.val = 0 then .ret () else
    .ask .create (fun _ => ⟨l.val-1,by omega⟩)

theorem expand (w : Stock) (k : ℕ) (l : Fin (k+1)) :
    Meets steps (loop k) l w (fun _ y t => Many l.val w y ∧ t = bill (chain l.val)) := by
  obtain ⟨i,hi⟩ := l
  induction i generalizing w with
  | zero => exact .ret (o := ()) (by simp [loop]) ⟨.done _,rfl⟩
  | succ i ih =>
    let j : Fin (k+1) := ⟨i,by omega⟩
    refine .ask (a := .create) (next := fun _ => j) (by simp [loop,j]) (enabled _ w) ?_
    intro b y r e
    cases e with
    | add _ s old =>
      apply weaken (ih (grow w s) j.isLt)
      rintro _ z t ⟨m,rfl⟩
      exact ⟨.more (.add w s old) m,rfl⟩

def batch (k : ℕ) (price : Run) : Law Stock Unit Unit :=
  fun _ w _ z r => Many k w z ∧ r = price

theorem replace {k : ℕ} {r : Run} {E : Rate} (rate : Composes E) (h : E (bill r) (bill (chain k))) :
    Transfers (batch k r) steps E := by
  apply (transfer_iff rate).mpr
  intro a
  refine ⟨loop k,fun w _ => ?_⟩
  apply weaken (expand w k ⟨k,by omega⟩)
  rintro b z t ⟨g,rfl⟩
  exact ⟨_,⟨_,⟨g,rfl⟩,rfl⟩,h⟩

theorem growth_bound {P : Code Action Reply Unit} {l w Q} (h : Meets steps P l w Q) :
    ∃ b z t, Q b z t ∧ size z ≤ size w + work t := by
  induction h with
  | ret _ ok => exact ⟨_,_,_,ok,Nat.le_add_right _ _⟩
  | go _ _ ih => exact ih
  | @ask l x Q a k _ live _ ih =>
    obtain ⟨b,y,r,e⟩ := live
    obtain ⟨d,z,t,q,u⟩ := ih b y r e
    refine ⟨d,z,_,q,?_⟩
    rw [plus_work]
    have bound : size y ≤ size x + work (bill r) := by
      cases e with
      | inspect => exact Nat.le_add_right _ _
      | set => exact Nat.le_add_right _ _
      | add =>
        change Fintype.card (Option x.I) ≤ Fintype.card x.I + 1
        exact (Fintype.card_option (α := x.I)).le
    omega

/-- The least conversion rate is determined even when the replacement
can use every instruction of this fragment and arbitrarily many jumps. -/
theorem batch_rate (k d : ℕ) (r : Run) :
    Transfers (batch k r) steps (scale d) ↔ k ≤ d * work (bill r) := by
  constructor
  · intro h
    obtain ⟨P,ok⟩ := necessary h ()
    obtain ⟨w,_⟩ := opposite
    obtain ⟨y,m⟩ := possible k w
    obtain ⟨_,z,t,⟨s,⟨u,⟨g,rfl⟩,rfl⟩,cheap⟩,bound⟩ :=
      growth_bound (ok w ⟨(),y,r,m,rfl⟩)
    rw [increase g] at bound
    exact (Nat.le_of_add_le_add_left bound).trans cheap
  · intro h
    apply replace (scale_composes d)
    rwa [scale,charge]

theorem full_price (k : ℕ) : Transfers (batch k (chain k)) steps Eq :=
  replace ⟨rfl,fun a b => congrArg₂ plus a b⟩ rfl

theorem unit_price (k d : ℕ) :
    Transfers (batch k (.act .create)) steps (scale d) ↔ k ≤ d := by
  rw [batch_rate,show work (bill (.act .create)) = 1 by rfl,Nat.mul_one]

end ReasonMinimality.Observer
