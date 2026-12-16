import Mathlib.Data.Fintype.Card
import ReasonMinimality.Transfer
import ReasonAlgorithm.Change
import ReasonAlgorithm.Necessity

/-! Three independent capabilities on actual legal configurations. -/
noncomputable section
namespace ReasonMinimality.Observer
open ReasonSpace ReasonSpace.Paper ReasonAlgorithm ReasonMinimality.Transfer

instance : Fintype Action := ⟨{.read,.impose,.create},by intro a; cases a <;> simp⟩

structure Stock where
  I : Type
  [finite : Fintype I]
  s : Laws I
  x : I
  a : I
  b : I
  xa : x ≠ a
  xb : x ≠ b
  ab : a ≠ b

attribute [instance] Stock.finite

abbrev Reply := Option Bool

def size (w : Stock) := Fintype.card w.I
def favorsA (w : Stock) := Prefers w.s w.x w.a w.b
def favorsB (w : Stock) := Prefers w.s w.x w.b w.a

open scoped Classical in
def read (w : Stock) : Reply :=
  if favorsA w then some true else if favorsB w then some false else none

def write (w : Stock) (s : Laws w.I) : Stock := { w with s := s }

def grow (w : Stock) (s : Laws (Option w.I)) : Stock :=
  ⟨Option w.I,s,some w.x,some w.a,some w.b,
    mt Option.some.inj w.xa,mt Option.some.inj w.xb,mt Option.some.inj w.ab⟩

inductive steps : Law Stock Action Reply where
  | inspect (w) : steps .read w (read w) w (.act .read)
  | set (w) (s : Laws w.I) (other : FixedExcept w.x w.s s) (ok : Prefers s w.x w.a w.b) :
      steps .impose w none (write w s) (.act .impose)
  | add (w) (s : Laws (Option w.I)) (old : Extends w.s s) :
      steps .create w none (grow w s) (.act .create)

theorem enabled (a : Action) (w : Stock) : live steps a w := by
  cases a with
  | read => exact ⟨_,_,_,.inspect w⟩
  | impose =>
    obtain ⟨s,e,h⟩ := writable w.s w.xa w.xb w.ab
    exact ⟨_,_,_,.set w s e h⟩
  | create =>
    let _ : Nontrivial w.I := ⟨w.x,w.a,w.xa⟩
    obtain ⟨s,e,_⟩ := w.s.fresh
    exact ⟨_,_,_,.add w s e⟩

theorem opposite : ∃ w v, favorsA w ∧ favorsB v ∧ read w ≠ read v := by
  let s := system (base 1) (valid_base 1).1
  let x : Labels 1 := some (some 0)
  let a : Labels 1 := none
  let b : Labels 1 := some none
  have xa : x ≠ a := by simp [x,a]
  have xb : x ≠ b := by simp [x,b]
  have ab : a ≠ b := by simp [a,b]
  obtain ⟨t,_,ht⟩ := writable s xa xb ab
  obtain ⟨u,_,hu⟩ := writable s xb xa (Ne.symm ab)
  let w : Stock := ⟨_,t,x,a,b,xa,xb,ab⟩
  let v : Stock := ⟨_,u,x,a,b,xa,xb,ab⟩
  have h : ¬favorsA v := fun z => hu.2 z.1
  exact ⟨w,v,ht,hu,by simp [read,show favorsA w from ht,show favorsB v from hu,h]⟩

variable {C D O : Type} {T : Law Stock C D} {P : Code C D O}
  {l : P.L} {w : Stock} {Q : Goal Stock O}

/-- Even a competitor with a larger vocabulary is covered. Disabled actions
cannot be used to branch. A blind instruction has a fixed acknowledgement. -/
def Blind (T : Law Stock C D) :=
  ∀ c x y b d u v r s, T c x b u r → T c y d v s → b = d

theorem same_report (blind : Blind T) (h : Meets T P l w Q) :
    ∀ v G, Meets T P l v G →
      ∃ o x y r s, Q o x r ∧ G o y s := by
  induction h with
  | ret e ok =>
    intro v G hv
    cases hv with
    | ret f done => rw [e] at f; cases f; exact ⟨_,_,_,_,_,ok,done⟩
    | go f | ask f => rw [e] at f; cases f
  | go e _ ih =>
    intro v G hv
    cases hv with
    | go f h => rw [e] at f; cases f; exact ih _ _ h
    | ret f | ask f => rw [e] at f; cases f
  | ask e enabled _ ih =>
    intro v G hv
    cases hv with
    | ret f | go f => rw [e] at f; cases f
    | ask f live all =>
      rw [e] at f
      cases f
      obtain ⟨b,x,r,t⟩ := enabled
      obtain ⟨d,y,s,u⟩ := live
      have eq := blind _ _ _ _ _ _ _ _ _ t u
      subst d
      obtain ⟨o,z,z',c,c',h,g⟩ := ih b x r t _ _ (all b y s u)
      exact ⟨o,z,z',_,_,h,g⟩

theorem invariant {I : Stock → Prop}
    (closed : ∀ c x b y r, T c x b y r → I x → I y)
    (h : Meets T P l w Q) (start : I w) : ∃ o x r, I x ∧ Q o x r := by
  induction h with
  | ret _ ok => exact ⟨_,_,_,start,ok⟩
  | go _ _ ih => exact ih start
  | ask _ enabled _ ih =>
    obtain ⟨b,y,r,e⟩ := enabled
    obtain ⟨o,x,s,good,ok⟩ := ih b y r e (closed _ _ _ _ _ e start)
    exact ⟨o,x,_,good,ok⟩

def PreservesSize (T : Law Stock C D) :=
  ∀ c x b y r, T c x b y r → size y = size x

def OnlyGrows (T : Law Stock C D) :=
  ∀ c x b y r, T c x b y r → y = x ∨ size x < size y

/-- No price or efficiency requirement is needed. -/
theorem necessary_capabilities {E : Rate} (h : Transfers steps T E) :
    ¬Blind T ∧ ¬PreservesSize T ∧ ¬OnlyGrows T := by
  obtain ⟨w,v,_,hv,ne⟩ := opposite
  have localSteps := necessary h
  refine ⟨?_,?_,?_⟩
  · intro blind
    obtain ⟨P,ok⟩ := localSteps .read
    obtain ⟨o,x,y,r,s,⟨_,⟨_,e,_⟩,_⟩,⟨_,⟨_,f,_⟩,_⟩⟩ :=
      same_report blind (ok w (enabled _ _)) v _ (ok v (enabled _ _))
    cases e
    have eq : ∀ z b u t, steps .read z b u t → b = read z := by
      intro z b u t hh
      cases hh
      rfl
    exact ne (eq _ _ _ _ f)
  · intro fixed
    obtain ⟨P,ok⟩ := localSteps .create
    obtain ⟨_,_,_,same,_,⟨_,e,_⟩,_⟩ :=
      invariant (I := fun x => size x = size w)
        (fun c x b y r t g => (fixed c x b y r t).trans g) (ok w (enabled _ _)) rfl
    cases e
    have e := Fintype.card_option (α := w.I)
    change Fintype.card (Option w.I) = Fintype.card w.I at same
    omega
  · intro growOnly
    obtain ⟨P,ok⟩ := localSteps .impose
    have closed : ∀ c x b y r, T c x b y r → (x = v ∨ size v < size x) →
        y = v ∨ size v < size y := by
      intro c x b y r t g
      rcases growOnly c x b y r t with rfl | lt
      · exact g
      · rcases g with rfl | prev
        · exact .inr lt
        · exact .inr (Nat.lt_trans prev lt)
    obtain ⟨_,_,_,same,_,⟨_,e,_⟩,_⟩ :=
      invariant (I := fun x => x = v ∨ size v < size x) closed (ok v (enabled _ _)) (.inl rfl)
    cases e with
    | set _ s _ good =>
      rcases same with eq | lt
      · have pref : favorsA (write v s) := good
        rw [eq] at pref
        exact hv.2 pref.1
      · exact Nat.lt_irrefl _ lt

/-- Keep exactly the named instructions, disabling the others. -/
def restrict (keep : Action → Prop) : Law Stock Action Reply :=
  fun a x b y r => keep a ∧ steps a x b y r

theorem deletion {E : Rate} (refl : ∀ b, E b b) (keep : Action → Prop) :
    Transfers steps (restrict keep) E ↔ ∀ a, keep a := by
  constructor
  · intro h
    obtain ⟨read,create,change⟩ := necessary_capabilities h
    intro a
    by_contra out
    cases a with
    | read =>
      apply read
      rintro c x y b d u v r s ⟨enabled,t⟩ ⟨_,g⟩
      cases t <;> cases g <;> first | rfl | exact (out enabled).elim
    | create =>
      apply create
      rintro c x b y r ⟨enabled,t⟩
      cases t <;> first | rfl | exact (out enabled).elim
    | impose =>
      apply change
      rintro c x b y r ⟨enabled,t⟩
      cases t with
      | inspect => exact .inl rfl
      | set => exact (out enabled).elim
      | add =>
        right
        change Fintype.card x.I < Fintype.card (Option x.I)
        rw [Fintype.card_option]
        exact Nat.lt_succ_self _
  · intro all
    have eq : restrict keep = steps := by
      funext a x b y r
      exact propext (and_iff_right (all a))
    rw [eq]
    rintro O active Q ⟨P,ok⟩
    exact ⟨P,fun x hx => weaken (ok x hx) (fun _ _ c e => ⟨c,e,refl c⟩)⟩

/-- In a target with at least one charged action per instruction, no
zero-work transfer is possible, even on the three-operation fragment. -/
theorem needs_work (paid : ∀ c x b y r, T c x b y r → 0 < work (bill r)) :
    ¬Transfers steps T (scale 0) := by
  intro h
  obtain ⟨P,ok⟩ := necessary h .create
  obtain ⟨w,_,_,_,_⟩ := opposite
  have zero {l x Q} (m : Meets T P l x Q) (free : ∀ b y t, Q b y t → work t = 0) :
      ∃ b, Q b x empty := by
    induction m with
    | ret _ good => exact ⟨_,good⟩
    | go _ _ ih => exact ih free
    | ask _ live all _ =>
      obtain ⟨b,y,r,e⟩ := live
      obtain ⟨d,z,t,_,g⟩ := invariant (I := fun _ => True)
        (fun _ _ _ _ _ _ _ => trivial) (all b y r e) trivial
      have cost := free d z _ g
      rw [plus_work] at cost
      have := paid _ _ _ _ _ e
      omega
  obtain ⟨b,_,⟨r,step,_⟩,_⟩ := zero (ok w (enabled _ _))
    (fun _ _ _ ⟨_,_,e⟩ => Nat.eq_zero_of_le_zero (by simpa [scale] using e))
  have inc : ∀ x b y r, steps .create x b y r → size x < size y := by
    intro x b y r e
    cases e
    change Fintype.card x.I < Fintype.card (Option x.I)
    rw [Fintype.card_option]
    exact Nat.lt_succ_self _
  exact Nat.lt_irrefl _ (inc _ _ _ _ step)

theorem exact_self (k : ℕ) : Transfers steps steps (scale k) ↔ 1 ≤ k := by
  constructor
  · intro h
    by_contra! lt
    have e : k = 0 := by omega
    subst k
    exact needs_work (fun c x b y r s => by cases s <;> decide) h
  · intro le
    rintro O active Q ⟨P,ok⟩
    refine ⟨P,fun x hx => weaken (ok x hx) ?_⟩
    intro b y t q
    exact ⟨t,q,by simpa [scale] using Nat.mul_le_mul_right (work t) le⟩

end ReasonMinimality.Observer
