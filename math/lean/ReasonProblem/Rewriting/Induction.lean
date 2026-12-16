import ReasonProblem.Rewriting.Descent

/-! Induction for arbitrary local designations of present participants.
The names need no decidable equality, finite enumeration or chosen
predecessor. In particular the premises have a concrete realization. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

variable {D P : Term I → Prop}

def Cases (a b : I) (D : Term I → Prop) :=
  ∀ x, D x → Regroup x (point b) ∨
    ∃ y, D y ∧ ¬Regroup (point a) y ∧ Regroup x (joint (point a) y)

theorem outside (ab : a ≠ b) (rule : Cases a b D) (h : D x) :
    ¬Regroup x (point a) := by
  intro e
  rcases rule x h with g|⟨y,_,d,t⟩
  · exact ab ((path (e.symm.trans g) b).mpr rfl)
  exact d (single y fun i g => (path (t.symm.trans e) i).mp (.inr g)).symm

theorem shorter (h : Stops a x (next n)) (g : Regroup x (joint (point a) y))
    (k : ¬Regroup x (point a)) : Stops a y n := by
  intro t e
  exact (k (h t (g.trans (.inside (.refl _) e)))).elim

theorem induction_rule (ab : a ≠ b) (rule : Cases a b D)
    (base : ∀ x, D x → Regroup x (point b) → P x)
    (step : ∀ x y, D x → D y → ¬Regroup (point a) y → Regroup x (joint (point a) y) →
      P y → P x) : ∀ x, D x → P x := by
  suffices ∀ n, ∀ x, Stops a x n → D x → P x by
    intro x d
    obtain ⟨k,h⟩ := stops a x
    exact this k x h d
  apply Attach.every
  · intro x h d
    exact (outside ab rule d (h x (.refl _))).elim
  intro k ih x h d
  rcases rule x d with e|⟨y,l,p,g⟩
  · exact base x d e
  exact step x y d l p g (ih y (shorter h g (outside ab rule d)) l)

def Named (a b : I) (x : Term I) := ∃ n, Regroup x (useAt a b n)

theorem all_named (ab : a ≠ b) (rule : Cases a b D) : ∀ x, D x → Named a b x :=
  induction_rule ab rule (fun _ _ e => ⟨zero,e⟩) fun _ _ _ _ _ e ⟨n,h⟩ =>
    ⟨next n,e.trans (.inside (.refl _) h)⟩

theorem named_iff (ab : a ≠ b) (x : Term I) :
    Named a b x ↔ ∃! n, Regroup x (useAt a b n) := by
  constructor
  · rintro ⟨n,h⟩
    exact ⟨n,h,fun m e => (Formation.exact ab m n).mp (e.symm.trans h)⟩
  exact ExistsUnique.exists

def Admits (a b : I) (x : Term I) := Legal x ∧ Named a b x

structure Laws (a b : I) (D : Term I → Prop) : Prop where
  valid : ∀ x, D x → Legal x
  same : ∀ x y, D x → Legal y → Regroup x y → D y
  first : D (point b)
  following : ∀ x, D x → D (joint (point a) x)
  rule : Cases a b D

theorem exact_range (ab : a ≠ b) (p : Laws a b D) (x : Term I) :
    D x ↔ Admits a b x := by
  have e : ∀ n, D (useAt a b n) :=
    Attach.every _ p.first fun n g => p.following _ g
  exact ⟨fun h => ⟨p.valid _ h,all_named ab p.rule _ h⟩,
    fun ⟨h,n,g⟩ => p.same _ _ (e n) h g.symm⟩

theorem present (a b : I) : ∀ n, Occurs b (useAt a b n) :=
  Attach.every _ rfl fun _ h => Or.inr h

theorem realized (ab : a ≠ b) : Laws a b (Admits a b) := by
  have d {y : Term I} (h : Named a b y) : ¬Regroup (point a) y := by
    obtain ⟨n,g⟩ := h
    exact fun k => ab ((path (k.trans g) b).mpr (present a b n))
  refine ⟨fun _ k => k.1,?_,⟨.single _,zero,.refl _⟩,?_,?_⟩
  · rintro x y ⟨_,n,h⟩ g e
    exact ⟨g,n,e.symm.trans h⟩
  · rintro x ⟨k,n,h⟩
    exact ⟨.group (.single _) k (d ⟨n,h⟩),next n,.inside (.refl _) h⟩
  rintro x ⟨_,n,h⟩
  rcases Arithmetic.split n with rfl|⟨m,rfl⟩
  · exact .inl h
  exact .inr ⟨_,⟨Formation.usable ab m,m,.refl _⟩,d ⟨m,.refl _⟩,h⟩

end ReasonProblem.Rewriting
