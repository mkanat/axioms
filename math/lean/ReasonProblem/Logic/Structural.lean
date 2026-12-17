/-! Which formation judgements follow from the local rules?
The trial conditions below belong to the proof. They need no induction,
choice of a reply or construction by the Observer. -/
namespace ReasonProblem.Structural
universe u
variable {X : Type u} {F : (X → Prop) → X → Prop}

def Below (A B : X → Prop) := ∀ x, A x → B x

def Positive (F : (X → Prop) → X → Prop) :=
  ∀ {A B}, Below A B → Below (F A) (F B)

/-- Exactly the local rule in each direction. -/
def Fits (F : (X → Prop) → X → Prop) (A : X → Prop) :=
  ∀ x, A x ↔ F A x

/-- What follows from the rule alone, without choosing between solutions. -/
def Forced (F : (X → Prop) → X → Prop) (x : X) :=
  ∀ A : X → Prop, Fits F A → A x

/-- Allow any supported proposal confined to the proposed property. This is
a union of proposals. None of them needs to be closed under the rule. -/
def Supported (F : (X → Prop) → X → Prop) (P : X → Prop) (x : X) :=
  ∃ A : X → Prop, Below A P ∧ Below A (F A) ∧ A x

theorem within {P : X → Prop} : Below (Supported F P) P :=
  fun x ⟨_,h,_,a⟩ => h x a

theorem justified (pos : Positive F) {P : X → Prop} :
    Below (Supported F P) (F (Supported F P)) :=
  fun x ⟨A,h,k,a⟩ =>
    pos (A := A) (fun _ b => ⟨A,h,k,b⟩) x (k x a)

/-- If P survives all applications of the rule, the supported part of P is
an exact solution. No generation relation appears in this argument. -/
theorem solution (pos : Positive F) {P : X → Prop} (step : Below (F P) P) :
    Fits F (Supported F P) := by
  have up := justified (P := P) pos
  exact fun x =>
    ⟨up x, fun h => ⟨F (Supported F P), fun y b => step y (pos within y b), pos up, h⟩⟩

theorem consistent (pos : Positive F) : ∃ A, Fits F A :=
  ⟨Supported F (fun _ => True),solution pos (fun _ _ => True.intro)⟩

theorem invariant (pos : Positive F) {P : X → Prop} (step : Below (F P) P) :
    Below (Forced F) P :=
  fun x h => within x (h _ (solution pos step))

theorem exact_iff (pos : Positive F) (x : X) :
    Forced F x ↔ ∀ P : X → Prop, Below (F P) P → P x :=
  ⟨fun h _ step => invariant pos step x h,
   fun h A fit => h A (fun y => (fit y).mpr)⟩

theorem closed (pos : Positive F) : Below (F (Forced F)) (Forced F) :=
  fun x h A fit =>
    (fit x).mpr (pos (A := Forced F) (fun _ f => f A fit) x h)

theorem forced_fits (pos : Positive F) : Fits F (Forced F) :=
  fun x => ⟨invariant pos (pos (closed pos)) x, closed pos x⟩

/-- Induction with access to all the already established premises. -/
theorem strong (pos : Positive F) {P : X → Prop}
    (step : Below (F (fun x => Forced F x ∧ P x)) P) :
    Below (Forced F) P := by
  have both : Below (F (fun x => Forced F x ∧ P x)) (fun x => Forced F x ∧ P x) :=
    fun x h => ⟨closed pos x (pos (A := fun y => Forced F y ∧ P y) (fun _ w => w.1) x h),step x h⟩
  exact fun x h => (invariant pos both x h).2

variable {D : X → Prop}

/-- No positive judgement asserted in D needs a choice between ways
of meeting the local equations. -/
def NoExtra (F : (X → Prop) → X → Prop) (D : X → Prop) :=
  ∀ A, Fits F A → Below D A

/-- The ordinary structural rule on D, with both the membership assumptions
and the induction hypotheses available for the premises. -/
def Induction (F : (X → Prop) → X → Prop) (D : X → Prop) :=
  ∀ P : X → Prop, Below (F (fun x => D x ∧ P x)) P → Below D P

theorem from_consequences (pos : Positive F) (closedD : Below (F D) D)
    (only : NoExtra F D) : Induction F D := by
  intro P h x hx
  have forward : Below (Forced F) D := invariant pos closedD
  have back : Forced F x := fun _ fit => only _ fit x hx
  apply strong pos _ x back
  exact fun y b => h y (pos (A := fun t => Forced F t ∧ P t)
      (fun t a => ⟨forward t a.1,a.2⟩) y b)

theorem necessary (pos : Positive F) (ind : Induction F D) : NoExtra F D :=
  fun A fit => ind A (fun x h =>
    (fit x).mpr (pos (A := fun y => D y ∧ A y) (fun _ w => w.2) x h))

theorem induction_iff (pos : Positive F) (closedD : Below (F D) D) :
    Induction F D ↔ NoExtra F D :=
  ⟨necessary pos,from_consequences pos closedD⟩

/-- Even when more permissive solutions exist, the forced judgements
themselves satisfy the induction rule. -/
theorem canonical_induction (pos : Positive F) : Induction F (Forced F) :=
  fun _ step => strong pos step

variable (atom : X → Prop) (branch : X → X → X → Prop)

/-- A proposed description or participant may have any number of spellings.
A branch must already meet the local distinctness requirement if applicable. -/
def localRule (A : X → Prop) (t : X) :=
  atom t ∨ ∃ l r, branch l r t ∧ A l ∧ A r

theorem positive : Positive (localRule atom branch) :=
  fun {_ _} h _ f => f.elim Or.inl
    (fun ⟨l,r,k,a,b⟩ => .inr ⟨l,r,k,h l a,h r b⟩)

abbrev Finished := Forced (localRule atom branch)

theorem leaf (t : X) (a : atom t) : Finished atom branch t :=
  closed (positive atom branch) t (.inl a)

theorem join (l r t : X) (k : branch l r t)
    (a : Finished atom branch l) (b : Finished atom branch r) :
    Finished atom branch t :=
  closed (positive atom branch) t (.inr ⟨l,r,k,a,b⟩)

theorem structural (P : X → Prop)
    (base : ∀ t, atom t → P t)
    (step : ∀ l r t, branch l r t → Finished atom branch l → Finished atom branch r →
      P l → P r → P t) :
    ∀ t, Finished atom branch t → P t :=
  strong (positive atom branch) (fun t h =>
    h.elim (base t) (fun ⟨l,r,k,a,b⟩ => step l r t k a.1 b.1 a.2 b.2))

/- A writing whose proposed completion depends on itself. This tests the
argument about rules. The leaf and the disputed judgement are the only roles. -/
section Loop
variable (p q : X)

def loop (A : X → Prop) (x : X) :=
  x = p ∨ (x = q ∧ A p ∧ A q)

theorem loop_pos : Positive (loop p q) :=
  fun {_ _} h _ v => v.elim Or.inl (fun k => .inr ⟨k.1,h p k.2.1,h q k.2.2⟩)

theorem smaller : Fits (loop p q) (fun x => x = p) :=
  fun _ => ⟨Or.inl,fun h => h.elim id (fun w => w.1.trans w.2.2)⟩

theorem larger : Fits (loop p q) (fun x => x = p ∨ x = q) :=
  fun _ => ⟨fun h => h.elim Or.inl (fun v => .inr ⟨v,Or.inl rfl,Or.inr rfl⟩),
    fun h => h.elim Or.inl (fun v => .inr v.1)⟩

theorem no_extra_step (diff : q ≠ p) :
    Forced (loop p q) p ∧ ¬Forced (loop p q) q ∧
      ¬ Induction (loop p q) (fun x => x = p ∨ x = q) :=
  ⟨fun _ fit => (fit p).mpr (.inl rfl),fun h => diff (h _ (smaller p q)),
    fun ind => diff (necessary (loop_pos p q) ind _ (smaller p q) q (.inr rfl))⟩

end Loop

/-- Restrict hypothetical interpretations to ones which settle each individual
judgement. No choice of a function returning all replies is required. -/
def SettledOnly {X : Type} (F : (X → Prop) → X → Prop) (D : X → Prop) :=
  ∀ A : X → Prop, (∀ x, A x ∨ ¬ A x) → Fits F A → Below D A

def SettledSuffices :=
  ∀ {X : Type} {F : (X → Prop) → X → Prop} {D : X → Prop},
    Positive F → Below (F D) D → SettledOnly F D → Induction F D

/-- A single claim that may either be given or refer back to itself.
We use this example to test logical strength alone. -/
def testRule (Q : Prop) (A : Unit → Prop) (x : Unit) := Q ∨ A x

theorem test_positive (Q : Prop) : Positive (testRule Q) :=
  fun {_ _} h x w => w.elim Or.inl (fun a => .inr (h x a))

theorem test_settled (Q : Prop) (nn : ¬¬Q) : SettledOnly (testRule Q) (fun _ => True) :=
  fun _ two fit x _ =>
    (two x).elim id (fun na => (nn (fun q => na ((fit x).mpr (.inl q)))).elim)

theorem recover (s : SettledSuffices) (Q : Prop) (nn : ¬¬ Q) : Q :=
  s (test_positive Q) (fun _ _ => True.intro) (test_settled Q nn)
    (fun _ => Q) (fun _ h => h.elim id And.right) () True.intro

theorem settled_iff : SettledSuffices ↔ ∀ Q : Prop, Q ∨ ¬Q := by
  constructor
  · exact fun s Q => recover s (Q ∨ ¬Q) (fun h => h (.inr (fun q => h (.inl q))))
  · exact fun em {_ _ _} pos closedD all =>
      from_consequences pos closedD (fun A => all A (fun x => em (A x)))

end ReasonProblem.Structural
