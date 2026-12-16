import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Data.Fintype.EquivFin
import ReasonAlgorithm.Actions
import Mathlib.Basic.Finite.Sum
import Mathlib.Basic.Finite.Sigma
import Mathlib.Data.Fintype.Option
import Mathlib.Data.Fintype.Pi
import Mathlib.Basic.Finite.Prod

/-! Local replacement versus transfer for all total-correctness tasks.
Internal jumps carry no data, and a cycle of jumps has no finite derivation. -/
namespace ReasonMinimality.Transfer
open ReasonAlgorithm

structure Bill where
  units : Action → ℕ
  layers : ℕ

def bill (r : Run) : Bill := ⟨fun a => r.count a,r.depth⟩
def empty := bill .done
def plus (s t : Bill) : Bill := ⟨fun a => s.units a + t.units a,s.layers + t.layers⟩

theorem sequence (r s : Run) : bill (.seq r s) = plus (bill r) (bill s) := rfl

@[simp] theorem finish (s : Bill) : plus s empty = s := rfl

abbrev Rate := Bill → Bill → Prop

structure Composes (E : Rate) : Prop where
  stop : E empty empty
  seq : ∀ {x y z w}, E x y → E z w → E (plus x z) (plus y w)

inductive Op (A B L O : Type) where
  | ret (o : O)
  | go (l : L)
  | ask (a : A) (next : B → L)

structure Code (A B O : Type) where
  L : Type
  [finite : Finite L]
  start : L
  atLabel : L → Op A B L O

attribute [instance] Code.finite

abbrev Law (X : Type*) (A B : Type) := A → X → B → X → Run → Prop
abbrev Goal (X : Type*) (O : Type) := O → X → Bill → Prop

variable {X : Type*} {A B C D O : Type} {S : Law X A B} {T : Law X C D}
  {P : Code A B O} {E : Rate}

/-- The law describes all legal replies, resulting states and action traces.
An instruction with no outcome is disabled. Success needs a nonempty set
of outcomes and must cover every one of them. -/
inductive Meets (S : Law X A B) (P : Code A B O) : P.L → X → Goal X O → Prop
  | ret {l x Q o} (atL : P.atLabel l = .ret o) (ok : Q o x empty) : Meets S P l x Q
  | go {l x Q m} (atL : P.atLabel l = .go m) (next : Meets S P m x Q) : Meets S P l x Q
  | ask {l x Q a next} (atL : P.atLabel l = .ask a next)
      (live : ∃ b y r, S a x b y r)
      (all : ∀ b y r, S a x b y r →
        Meets S P (next b) y (fun o z c => Q o z (plus (bill r) c))) : Meets S P l x Q

theorem weaken {l x} {Q R : Goal X O} (h : Meets S P l x Q)
    (imp : ∀ o z c, Q o z c → R o z c) : Meets S P l x R := by
  induction h generalizing R with
  | ret eq ok => exact .ret eq (imp _ _ _ ok)
  | go eq _ ih => exact .go eq (ih imp)
  | ask eq live _ ih =>
    exact .ask eq live (fun b y r e => ih b y r e (fun _ _ _ g => imp _ _ _ g))

def lift (E : Rate) (Q : Goal X O) : Goal X O :=
  fun o z t => ∃ s, Q o z s ∧ E s t

def Transfers (S : Law X A B) (T : Law X C D) (E : Rate) :=
  ∀ (O : Type) (active : X → Prop) (Q : X → Goal X O),
    (∃ P : Code A B O, ∀ x, active x → Meets S P P.start x (Q x)) →
    ∃ R : Code C D O, ∀ x, active x → Meets T R R.start x (lift E (Q x))

def live (S : Law X A B) (a : A) (x : X) := ∃ b y r, S a x b y r
def contract (S : Law X A B) (a : A) (x : X) : Goal X B :=
  fun b y s => ∃ r, S a x b y r ∧ bill r = s

def Local (S : Law X A B) (T : Law X C D) (E : Rate) :=
  ∀ a, ∃ R : Code C D B, ∀ x, live S a x →
    Meets T R R.start x (lift E (contract S a x))

def once (a : A) (B : Type) [Finite B] : Code A B B where
  L := Option B
  start := none
  atLabel
    | none => .ask a some
    | some b => .ret b

theorem necessary [Finite B] (h : Transfers S T E) : Local S T E := by
  intro a
  apply h B (live S a) (contract S a)
  refine ⟨once a B,fun x live => ?_⟩
  exact .ask (a := a) (next := some) rfl live fun b y r e =>
    .ret (o := b) rfl ⟨r,e,rfl⟩

section Compile
variable [Finite A] [Finite B] (P : Code A B O) (R : A → Code C D B)

/-- A block label records the finite return table, the operation and
a local label. The program cannot access the state to compute a label. -/
def link : Code C D O where
  L := P.L ⊕ ((B → P.L) × Σ a, (R a).L)
  start := .inl P.start
  atLabel
    | .inl l => match P.atLabel l with
      | .ret o => .ret o
      | .go j => .go (.inl j)
      | .ask a k => .go (.inr (k,⟨a,(R a).start⟩))
    | .inr (k,⟨a,j⟩) => match (R a).atLabel j with
      | .ret b => .go (.inl (k b))
      | .go i => .go (.inr (k,⟨a,i⟩))
      | .ask c q => .ask c (fun d => .inr (k,⟨a,q d⟩))

def outer (l : P.L) : (link P R).L := Sum.inl l
def inner (k : B → P.L) (a : A) (j : (R a).L) : (link P R).L := Sum.inr (k,⟨a,j⟩)

theorem block {a : A} {j : (R a).L} {x} {Q : Goal X B} {G : Goal X O}
    (k : B → P.L) (h : Meets T (R a) j x Q)
    (cont : ∀ b z t, Q b z t →
      Meets T (link P R) (outer P R (k b)) z (fun o y u => G o y (plus t u))) :
    Meets T (link P R) (inner P R k a j) x G := by
  induction h generalizing G with
  | @ret l x Q b eq ok =>
    refine .go (m := outer P R (k b)) ?_ ?_
    · simp [inner,outer,link,eq]
    · exact weaken (cont b x empty ok) (by
        intro o z c h
        simpa [plus,empty,bill,Run.count,Run.cost,Run.depth] using h)
  | @go l x Q m eq _ ih =>
    exact .go (m := inner P R k a m) (by simp [inner,link,eq]) (ih cont)
  | @ask l x Q c q eq live _ ih =>
    refine .ask (a := c) (next := fun d => inner P R k a (q d))
      (by simp [inner,link,eq]) live ?_
    intro d y r e
    refine ih d y r e (fun b z t ok => weaken (cont b z _ ok) ?_)
    intro o w u h
    simpa [plus,Nat.add_assoc] using h

theorem simulate (rate : Composes E)
    (impl : ∀ a x, live S a x → Meets T (R a) (R a).start x (lift E (contract S a x)))
    {l x Q} (h : Meets S P l x Q) :
    Meets T (link P R) (outer P R l) x (lift E Q) := by
  induction h with
  | @ret l x Q o eq ok =>
    exact .ret (o := o) (by simp [outer,link,eq]) ⟨_,ok,rate.stop⟩
  | @go l x Q m eq _ ih =>
    exact .go (m := outer P R m) (by simp [outer,link,eq]) ih
  | @ask l x Q a k eq live _ ih =>
    refine .go (m := inner P R k a (R a).start) (by simp [inner,outer,link,eq]) ?_
    apply block P R k (impl a x live)
    rintro b z t ⟨s,⟨r,e,rfl⟩,cheap⟩
    apply weaken (ih b z r e)
    rintro o y u ⟨v,ok,le⟩
    exact ⟨_,ok,rate.seq cheap le⟩

end Compile

theorem transfer_iff [Finite A] [Finite B] (rate : Composes E) :
    Transfers S T E ↔ Local S T E := by
  refine ⟨necessary,?_⟩
  intro h O active Q source
  obtain ⟨P,hP⟩ := source
  choose R impl using h
  exact ⟨link P R,fun x hx => simulate P R rate impl (hP x hx)⟩

/-- One rate for all resources at once, allowing a different multiplier
for each. Stock growth is the creation entry. -/
def factors (k : Bill) : Rate := fun x y =>
  (∀ a, y.units a ≤ k.units a * x.units a) ∧ y.layers ≤ k.layers * x.layers

theorem factors_compose (k : Bill) : Composes (factors k) := by
  constructor
  · exact ⟨fun a => by simp [empty,bill,Run.count,Run.cost],by simp [empty,bill,Run.depth]⟩
  · rintro x y z w ⟨u,v⟩ ⟨s,t⟩
    exact ⟨fun a => by simpa only [plus,Nat.mul_add] using Nat.add_le_add (u a) (s a),
      by simpa only [plus,Nat.mul_add] using Nat.add_le_add v t⟩

def work (s : Bill) := s.units .read + s.units .impose + s.units .create
def scale (k : ℕ) : Rate := fun x y => work y ≤ k * work x

theorem plus_work (s t : Bill) : work (plus s t) = work s + work t := by
  simp only [work,plus]
  omega

theorem scale_composes (k : ℕ) : Composes (scale k) := by
  constructor
  · simp [scale,empty,work,bill,Run.count,Run.cost]
  · intro x y z w h g
    unfold scale at *
    rw [plus_work,plus_work,Nat.mul_add]
    exact Nat.add_le_add h g

def Can (S : Law X A B) (T : Law X C D) (a : A) (k : ℕ) :=
  ∃ R : Code C D B, ∀ x, live S a x →
    Meets T R R.start x (lift (scale k) (contract S a x))

theorem can_more {a : A} {j k : ℕ} (h : Can S T a j) (le : j ≤ k) : Can S T a k := by
  obtain ⟨R,ok⟩ := h
  refine ⟨R,fun x active => weaken (ok x active) ?_⟩
  rintro o y t ⟨s,g,cheap⟩
  exact ⟨s,g,Nat.le_trans cheap (Nat.mul_le_mul_right _ le)⟩

/-- The best integer work multiplier is exactly the largest of the
separately optimal instruction multipliers. No supplied compiler is needed. -/
theorem best_rate [Finite A] [Finite B] (available : ∀ a, ∃ k, Can S T a k) :
    ∃ (m : A → ℕ) (K : ℕ),
      (∀ a k, Can S T a k ↔ m a ≤ k) ∧
      (∀ k, K ≤ k ↔ ∀ a, m a ≤ k) ∧
      (∀ k, Transfers S T (scale k) ↔ K ≤ k) := by
  classical
  let m := fun a => Nat.find (available a)
  have good (a : A) (k : ℕ) : Can S T a k ↔ m a ≤ k :=
    ⟨fun h => Nat.find_min' (available a) h,can_more (Nat.find_spec (available a))⟩
  let _ := Fintype.ofFinite A
  let K := Finset.univ.sup m
  have eq (k : ℕ) : K ≤ k ↔ ∀ a, m a ≤ k := by simp [K,Finset.sup_le_iff]
  refine ⟨m,K,good,eq,fun k => ?_⟩
  rw [transfer_iff (scale_composes k),eq]
  exact forall_congr' (fun a => good a k)

end ReasonMinimality.Transfer
