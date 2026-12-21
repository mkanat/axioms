import ReasonProblem.Differences.Questions

/-! Adding Differences Before Measuring Them. Theorem 1 and §4.
The public results use only descriptions, their answers and the comparison laws. -/
noncomputable section
open ReasonSpace.Paper
namespace ReasonProblem.Differences
variable {I : Type*} {r : Answers I} {a b d e f g : I}

/-- Name a degree by the set of individual pairs ranking at most that high. -/
def grade (r : Answers I) (a b : I) : Set (I × I) :=
  {p | p.1 ≠ p.2 ∧ NoGreater r p.1 p.2 a b}

/-- A sum is exhibited by a triple of existing individuals. -/
def Sum (r : Answers I) (x y z : Set (I × I)) : Prop :=
  ∃ a b d, Between r a b d ∧ grade r a b = x ∧ grade r b d = y ∧ grade r a d = z

variable [Fintype I] (rules : Rules r)
include rules

/-- Theorem 1. Apply also with the triples exchanged to obtain the other
weak comparison. Together they determine the strict answers and ties. -/
theorem comparison (p : Between r a b d) (q : Between r e f g) (h : Equal r a b e f) :
    NoGreater r a d e g ↔ NoGreater r b d f g := by
  obtain ⟨c⟩ := p.base rules
  rw [test c p.ad q.ad,test c p.bd q.bd]
  exact compareRanks c (p.stick rules) (q.stick rules) ((eqTest c p.ab q.ab).mp h)

theorem equalIff (p : Between r a b d) (q : Between r e f g) (h : Equal r a b e f) :
    Equal r a d e g ↔ Equal r b d f g :=
  and_congr (comparison rules p q h) (comparison rules q p ⟨h.2,h.1⟩)

theorem partSmaller (p : Between r a b d) : ¬NoGreater r a d a b := by
  obtain ⟨c⟩ := p.base rules
  exact mt (test c p.ad p.ab).mp (proper c (p.stick rules)).not_ge

private theorem gradeIff (c : Base rules.toLaws) (ab : a ≠ b) (ef : e ≠ f) :
    grade r a b = grade r e f ↔ Equal r a b e f := by
  constructor
  · intro eq
    have self {x y : I} (xy : x ≠ y) : (x,y) ∈ grade r x y :=
      ⟨xy,(test c xy xy).mpr le_rfl⟩
    exact ⟨(show (a,b) ∈ grade r e f by rw [← eq]; exact self ab).2,
           (show (e,f) ∈ grade r a b by rw [eq]; exact self ef).2⟩
  intro h
  have u := (eqTest c ab ef).mp h
  ext ⟨i,j⟩
  change i ≠ j ∧ NoGreater r i j a b ↔ i ≠ j ∧ NoGreater r i j e f
  by_cases ij : i = j
  · simp [ij]
  rw [test c ij ab,test c ij ef,u]

variable {x y z y' z' : Set (I × I)}

/-- A single statement gives both uniqueness of the answer and cancellation. -/
theorem sumIff (p : Sum r x y z) (q : Sum r x y' z') : z = z' ↔ y = y' := by
  obtain ⟨a,b,d,u,ux,rfl,rfl⟩ := p
  obtain ⟨e,f,g,v,vx,rfl,rfl⟩ := q
  obtain ⟨c⟩ := u.base rules
  rw [gradeIff rules c u.ad v.ad,gradeIff rules c u.bd v.bd]
  exact equalIff rules u v ((gradeIff rules c u.ab v.ab).mp (ux.trans vx.symm))

theorem addition (p : Sum r x y z) (q : Sum r x y z') : z = z' :=
  (sumIff rules p q).mpr rfl

theorem cancellation (p : Sum r x y z) (q : Sum r x y' z) : y = y' :=
  (sumIff rules p q).mp rfl

theorem commutative (p : Sum r x y z) : Sum r y x z := by
  obtain ⟨a,b,d,u,rfl,rfl,rfl⟩ := p
  obtain ⟨c⟩ := u.base rules
  have rev {i j : I} (ij : i ≠ j) : grade r j i = grade r i j :=
    (gradeIff rules c ij.symm ij).mpr ((eqTest c ij.symm ij).mpr (reverse c i j))
  exact ⟨d,b,a,u.rev,rev u.bd,rev u.ab,rev u.ad⟩

/-- The greatest individual difference cannot be the first part of any sum. -/
theorem partialAddition (ab : a ≠ b) (ad : a ≠ d) (bd : b ≠ d) :
    ∃ i j : I, i ≠ j ∧ (∀ k l, k ≠ l → NoGreater r k l i j) ∧
      ∀ y z, ¬ Sum r (grade r i j) y z := by
  classical
  let _ : Nonempty I := ⟨a⟩
  obtain ⟨p,hp⟩ := exists_full (I := I)
  let c : Base rules.toLaws := ⟨p,hp,(ask_atoms ab ad bd).three⟩
  let pairs := Finset.univ.filter (fun p : I × I => p.1 ≠ p.2)
  have mem {i j : I} (ij : i ≠ j) : (i,j) ∈ pairs := Finset.mem_filter.mpr ⟨Finset.mem_univ _,ij⟩
  obtain ⟨⟨i,j⟩,inPairs,m⟩ := Finset.exists_maximalFor
    (fun p : I × I => degree c p.1 p.2) pairs ⟨_,mem ab⟩
  have ij : i ≠ j := (Finset.mem_filter.mp inPairs).2
  have high (k l : I) (kl : k ≠ l) : NoGreater r k l i j := by
    apply (test c kl ij).mpr
    exact (total c _ _).elim id (m (mem kl))
  refine ⟨i,j,ij,high,?_⟩
  rintro y z ⟨k,l,n,h,w,_,_⟩
  have u : (k,n) ∈ grade r i j := ⟨h.ad,high k n h.ad⟩
  rw [← w] at u
  exact partSmaller rules h u.2

end ReasonProblem.Differences
