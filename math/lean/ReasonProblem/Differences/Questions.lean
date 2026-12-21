import ReasonProblem.Differences.Table

/-! The statement in the language of the Observer. No rank, share,
measure or choice of base occurs in the definitions. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper Term
namespace ReasonProblem.Differences
variable {I : Type*}

def OnThree (a b d : I) (t : Term I) :=
  ∀ i, occurs i t → i = a ∨ i = b ∨ i = d

def Prefers (r : Answers I) (p u v : Term I) := r p u v ∧ ¬ r p v u

/-- Logical Betweenness on three distinct labels. -/
structure Between (r : Answers I) (a b d : I) : Prop where
  ab : a ≠ b
  ad : a ≠ d
  bd : b ≠ d
  agrees : ∀ u v, OnThree a b d u → OnThree a b d v →
    Permitted (point a) u v → Permitted (point d) u v → Permitted (point b) u v →
    Prefers r (point a) u v → Prefers r (point d) u v → Prefers r (point b) u v

/-- With one shared end we can ask it directly. Identical pairs tie by
definition, so they require no question. -/
def atEnd (r : Answers I) (a b d : I) := b = d ∨ r (point a) (point b) (point d)

/-- AB ranks at most DE. Four distinct labels require one Collection question. -/
def NoGreater (r : Answers I) (a b d e : I) : Prop := by
  classical
  exact if a = d then atEnd r a b e else
    if a = e then atEnd r a b d else
    if b = d then atEnd r b a e else
    if b = e then atEnd r b a d else
    r (joint (point a) (point d)) (joint (point b) (point d)) (joint (point a) (point e))

def Equal (r : Answers I) (a b d e : I) :=
  NoGreater r a b d e ∧ NoGreater r d e a b

variable {r : Answers I} {a b d e f g : I}

theorem Between.rev (h : Between r a b d) : Between r d b a := by
  have flip {u} (p : OnThree d b a u) : OnThree a b d u :=
    fun i hi => by have v := p i hi; tauto
  exact ⟨h.bd.symm,h.ad.symm,h.ab.symm,fun u v i j k l m p q =>
    h.agrees u v (flip i) (flip j) l k m q p⟩

variable [Fintype I] {rules : Rules r}

private theorem answers (rules : Rules r) (p x y : Term I) :
    rules.toLaws.r (weights p) (weights x) (weights y) ↔ r p x y :=
  encode_weights rules p x y

/-- The description version of Betweenness is equivalent to the space definition. -/
theorem betweenIff (s : Laws I) {a b d : I}
    (ab : a ≠ b) (ad : a ≠ d) (bd : b ≠ d) :
    Between s.answers a b d ↔ s.between a b d := by
  have rest (u : Term I) : OnThree a b d u ↔ Restricted a b d (weights u) := by
    simp only [OnThree,occurs_iff,Restricted,and_iff_right (valid_weights u)]
  constructor
  · intro h x y i j k l m f g
    obtain ⟨u,rfl⟩ := i.1.finite
    obtain ⟨v,rfl⟩ := j.1.finite
    exact h.agrees u v ((rest u).mpr i) ((rest v).mpr j)
      ((permitted_iff ..).mpr k) ((permitted_iff ..).mpr l) ((permitted_iff ..).mpr m) f g
  · intro h
    refine ⟨ab,ad,bd,?_⟩
    intro u v i j k l m f g
    exact h _ _ ((rest u).mp i) ((rest v).mp j)
      ((permitted_iff ..).mp k) ((permitted_iff ..).mp l) ((permitted_iff ..).mp m) f g

theorem Between.stick (rules : Rules r) (h : Between r a b d) : Stick rules.toLaws a b d := by
  refine ⟨h.ab,h.ad,h.bd,(betweenIff _ h.ab h.ad h.bd).mp ?_⟩
  rw [rules.answers_toLaws]
  exact h

theorem Between.base (rules : Rules r) (h : Between r a b d) : Nonempty (Base rules.toLaws) := by
  let : Nonempty I := ⟨a⟩
  obtain ⟨p,hp⟩ := exists_full (I := I)
  exact ⟨⟨p,hp,(ask_atoms h.ab h.ad h.bd).three⟩⟩

variable (c : Base rules.toLaws)
include c

private theorem single (ab : a ≠ b) (ad : a ≠ d) :
    atEnd r a b d ↔ degree c a b ≤ degree c a d := by
  by_cases bd : b = d
  · subst d; simp [atEnd]
  rw [atEnd,or_iff_right bd,← answers rules]
  exact recover c (ask_atoms ab ad bd)

private theorem four (ab : a ≠ b) (de : d ≠ e) (ad : a ≠ d) (ae : a ≠ e)
    (_bd : b ≠ d) (be : b ≠ e) :
    r (joint (point a) (point d)) (joint (point b) (point d)) (joint (point a) (point e)) ↔
      degree c a b ≤ degree c d e := by
  have q := ask_disjoint ab ad ae be de
  have x : delta (two a d) (two b d) = cut 1 (changeOf a b) := by
    unfold changeOf
    rw [deltaEq (two_valid ..) (two_valid ..),deltaEq (atom_valid a) (atom_valid b)]
    ext1
    simp only [diff_eq,two,pair,cut_val,share,pow_one]
    module
  have y : delta (two a d) (two a e) = cut 1 (changeOf d e) := by
    unfold changeOf
    rw [deltaEq (two_valid ..) (two_valid ..),deltaEq (atom_valid d) (atom_valid e)]
    ext1
    simp only [diff_eq,two,pair,cut_val,share,pow_one]
    module
  rw [← answers rules]
  change rules.toLaws.r (two a d) (two b d) (two a e) ↔ _
  rw [recover c q,R,R,x,y,scale]

theorem test (ab : a ≠ b) (de : d ≠ e) :
    NoGreater r a b d e ↔ degree c a b ≤ degree c d e := by
  unfold NoGreater
  split
  · subst d; exact single c ab de
  split
  · subst e; rw [reverse c a d]; exact single c ab de.symm
  split
  · subst d; rw [reverse c b a]; exact single c ab.symm de
  split
  · subst e; rw [reverse c b a,reverse c b d]; exact single c ab.symm de.symm
  exact four c ab de (by assumption) (by assumption) (by assumption) (by assumption)

theorem eqTest (ab : a ≠ b) (de : d ≠ e) :
    Equal r a b d e ↔ degree c a b = degree c d e := by
  rw [Equal,test c ab de,test c de ab,le_antisymm_iff]

omit c in
/-- Lemma 2. Both ends can answer. They give opposite answers or both tie. -/
theorem endAnswers (rules : Rules r) (p : Between r a b d) (t : Term I)
    (l : occurs a t) (m : occurs d t) (only : ∀ i, occurs i t → i = a ∨ i = d) :
    Permitted (point a) (point b) t ∧ Permitted (point d) (point b) t ∧
    (r (point a) (point b) t ↔ r (point d) t (point b)) ∧
    (r (point a) t (point b) ↔ r (point d) (point b) t) := by
  obtain ⟨base⟩ := p.base rules
  have h : Edge a d (weights t) := ⟨valid_weights t,(occurs_iff ..).mp l,
    (occurs_iff ..).mp m,fun i g => only i ((occurs_iff ..).mpr g)⟩
  have hr : Edge d a (weights t) :=
    ⟨h.valid,h.last,h.first,fun i g => (h.only i g).symm⟩
  have ne := atomNe p.bd h.last
  have i := askAt p.ab p.ad p.bd (atom_valid _) h.valid (pos_atom _) h.last ne
  have j := askAt p.bd.symm p.ad.symm p.ab.symm (atom_valid _) h.valid (pos_atom _) h.first ne
  refine ⟨(permitted_iff ..).mpr i,(permitted_iff ..).mpr j,?_⟩
  have w := opposite base (p.stick rules) h
  have z := opposite base (p.rev.stick rules) hr
  simp only [← answers rules]
  change (rules.toLaws.r (atom a) (atom b) (weights t) ↔
    rules.toLaws.r (atom d) (weights t) (atom b)) ∧
    (rules.toLaws.r (atom a) (weights t) (atom b) ↔ rules.toLaws.r (atom d) (atom b) (weights t))
  rw [recover base i,recover base j.rev,recover base i.rev,recover base j]
  exact ⟨⟨fun g => of_not_not fun b => (z.1 (strictOf base b)).not_ge g,
           fun g => of_not_not fun b => (w.2 (strictOf base b)).not_ge g⟩,
         ⟨fun g => of_not_not fun b => (z.2 (strictOf base b)).not_ge g,
           fun g => of_not_not fun b => (w.1 (strictOf base b)).not_ge g⟩⟩

end ReasonProblem.Differences
