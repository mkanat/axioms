import Affine

/-! A read can isolate a GCD input without making its unit available.
Write an affine point as an integer row acting on (p,q,Z), with a
common divisor 2^h. Z is the one surviving unrestricted helper. -/

namespace GCDHandoff
open GCDAffine GCDDyadic

abbrev Row := ℤ × ℤ × ℤ

def base : Set Row := {0, (1,0,0), (0,1,0), (0,0,1)}

/-- Keep even discarded points. The last placement at a two-helper
handoff has at most these four source roles, including the three inputs.
The earlier value of the overwritten role is unavailable. -/
inductive Draw : ℕ → ℕ → Set Row → Prop where
  | start : Draw 0 0 base
  | reflect {n h : ℕ} {S : Set Row} {a b : Row} :
      Draw n h S → a ∈ S → b ∈ S →
      Draw (n+1) h (insert ((2:ℤ) • a - b) S)
  | half {n h : ℕ} {S : Set Row} {a b : Row} :
      Draw n h S → a ∈ S → b ∈ S →
      Draw (n+1) (h+1) (insert (a+b) ((fun x => (2:ℤ) • x) '' S))

def proj (u v : ℤ) (x : Row) := u*x.1 + v*x.2.2

def Narrow (D u v : ℤ) : Prop :=
  -D ≤ u ∧ u ≤ D ∧ -D ≤ v ∧ v ≤ D ∧ -D ≤ u-v ∧ u-v ≤ D

theorem width {n h : ℕ} {S : Set Row} (path : Draw n h S)
    {D u v : ℤ} (pos : 0≤D) (bound : Narrow D u v) :
    h≤n ∧ ∀ a ∈ S, ∀ b ∈ S, proj u v a - proj u v b ≤ D * 2^n := by
  induction path with
  | start =>
    refine ⟨le_rfl,?_⟩
    intro a ha b hb
    unfold Narrow at bound
    simp [base] at ha hb
    rcases ha with rfl|rfl|rfl|rfl <;> rcases hb with rfl|rfl|rfl|rfl <;>
      simp [proj] <;> omega
  | @reflect n h S a b _ ha hb ih =>
    obtain ⟨old,small⟩ := ih
    refine ⟨by omega,?_⟩
    have id : proj u v ((2:ℤ) • a - b) = 2*proj u v a - proj u v b := by
      simp [proj];ring
    have nn : 0≤D*2^n := by positivity
    intro x hx y hy
    rw [pow_succ,← mul_assoc]
    rcases Set.mem_insert_iff.mp hx with rfl|hx <;>
      rcases Set.mem_insert_iff.mp hy with rfl|hy
    · omega
    · rw [id];linarith [small a ha b hb,small a ha y hy]
    · rw [id];linarith [small x hx a ha,small b hb a ha]
    · linarith [small x hx y hy]
  | @half n h S a b _ ha hb ih =>
    obtain ⟨old,small⟩ := ih
    refine ⟨by omega,?_⟩
    have id (x : Row) : proj u v ((2:ℤ) • x) = 2*proj u v x := by simp [proj];ring
    have add : proj u v (a+b) = proj u v a + proj u v b := by simp [proj];ring
    have nn : 0≤D*2^n := by positivity
    intro x hx y hy
    rw [pow_succ,← mul_assoc]
    rcases Set.mem_insert_iff.mp hx with rfl|⟨x,ux,rfl⟩ <;>
      rcases Set.mem_insert_iff.mp hy with rfl|⟨y,uy,rfl⟩
    · omega
    · rw [add,id];linarith [small a ha y uy,small b hb y uy]
    · rw [id,add];linarith [small x ux a ha,small x ux b hb]
    · rw [id,id];linarith [small x ux y uy]

def query (k e : ℤ) (x y z : Row) := k • (x-y) + e • (x-z)

theorem question {h : ℕ} {S : Set Row} (path : Draw 1 h S)
    {x y z : Row} (hx : x∈S) (hy : y∈S) (hz : z∈S)
    {k e : ℤ} (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1)
    {u v : ℤ} (bound : Narrow 1 u v) :
    -6 ≤ proj u v (query k e x y z) ∧ proj u v (query k e x y z) ≤ 6 := by
  have s := (width path (by decide) bound).2
  have a := s x hx y hy
  have b := s y hy x hx
  have c := s x hx z hz
  have d := s z hz x hx
  rw [show proj u v (query k e x y z) =
      k*(proj u v x-proj u v y)+e*(proj u v x-proj u v z) by simp [proj,query];ring]
  rcases scale with rfl|rfl <;> rcases side with rfl|rfl <;> norm_num at * <;> omega

/-- The first nonconstant tie at a large denominator must involve Z. -/
theorem isolate {p q h : ℕ} {S : Set Row} (path : Draw 1 h S)
    {x y z : Row} (hx : x∈S) (hy : y∈S) (hz : z∈S)
    {k e : ℤ} (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1)
    (cop : p.Coprime q) (large : 6<q) {Z : ℚ}
    (tie : let r := query k e x y z
           (r.1:ℚ)*p + r.2.1*q + r.2.2*Z = 0)
    (nonconstant : let r := query k e x y z
                   r.1≠0 ∨ r.2.2≠0) :
    let r := query k e x y z
    r.2.2≠0 ∧ Narrow 6 r.2.2 (-r.1) := by
  let r := query k e x y z
  have check := @question h S path x y z hx hy hz k e scale side
  have a := check (u:=1) (v:=0) (by unfold Narrow;decide)
  have b := check (u:=0) (v:=1) (by unfold Narrow;decide)
  have c := check (u:=1) (v:=1) (by unfold Narrow;decide)
  simp only [proj,one_mul,zero_mul,add_zero,zero_add] at a b c
  change -6≤r.1 ∧ r.1≤6 at a
  change r.2.2 ≠ 0 ∧ Narrow 6 r.2.2 (-r.1)
  constructor
  · intro zero
    change (r.1:ℚ)*p + r.2.1*q + r.2.2*Z = 0 at tie
    rw [zero,Int.cast_zero,zero_mul,add_zero] at tie
    have bound := denominator cop (nonconstant.resolve_right (by exact not_not.mpr zero))
      (B:=r.2.1) (by exact_mod_cast tie)
    change q ≤ r.1.natAbs at bound
    omega
  · unfold Narrow r;unfold r at a
    omega

def value (x : Row) (p q : ℕ) (Z : ℚ) : ℚ :=
  (x.1:ℚ)*p+x.2.1*q+x.2.2*Z

/-- A short integer combination left by producing the unit within l
further placements. Its right side has a small odd part. -/
def Short (p q l : ℕ) : Prop :=
  ∃ (h c : ℕ) (a b : ℤ), h≤l+1 ∧ 1≤c ∧ c≤6 ∧
    a.natAbs ≤ 12*2^l ∧ a*p+b*q=(c:ℤ)*2^h

theorem mono {p q l j : ℕ} (s : Short p q l) (le : l≤j) : Short p q j := by
  obtain ⟨h,c,a,b,m,u,v,w,r⟩ := s
  exact ⟨h,c,a,b,by omega,u,v,w.trans (by gcongr),r⟩

theorem report {p q h j l : ℕ} {S T : Set Row}
    (path : Draw 1 h S) {x y z : Row} (hx : x∈S) (hy : y∈S) (hz : z∈S)
    {k e : ℤ} (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1)
    (cop : p.Coprime q) (large : 6<q) {Z : ℚ}
    (tie : value (query k e x y z) p q Z = 0)
    (nonconstant : let r := query k e x y z
                   r.1≠0 ∨ r.2.2≠0)
    (after : Draw (l+1) j T) {X Y : Row} (hx' : X∈T) (hy' : Y∈T)
    (unit : value X p q Z - value Y p q Z = 2^j) :
    Short p q l := by
  let r := query k e x y z
  obtain ⟨nz,small⟩ := isolate path hx hy hz scale side cop large tie nonconstant
  change r.2.2≠0 at nz
  change Narrow 6 r.2.2 (-r.1) at small
  obtain ⟨jh,s⟩ := width after (by decide) small
  let a := proj r.2.2 (-r.1) X - proj r.2.2 (-r.1) Y
  let b := r.2.2*(X.2.1-Y.2.1)-r.2.1*(X.2.2-Y.2.2)
  have eq : a*p+b*q = r.2.2*(2:ℤ)^j := by
    have id : (a:ℚ)*p+(b:ℚ)*q = (r.2.2:ℚ)*2^j := by
      change value r p q Z = 0 at tie
      unfold value at unit tie
      unfold a b proj
      push_cast
      linear_combination (r.2.2:ℚ)*unit - ((X.2.2:ℚ)-Y.2.2)*tie
    exact_mod_cast id
  have bound : a.natAbs ≤ 12*2^l := by
    have f := s X hx' Y hy'
    have g := s Y hy' X hx'
    rw [pow_succ] at f g
    have eq2 : ((2^l:ℕ):ℤ)=2^l := by simp
    unfold a
    omega
  unfold Narrow at small
  rcases lt_or_gt_of_ne nz with neg|pos
  · refine ⟨j,r.2.2.natAbs,-a,-b,jh,by omega,by omega,by simpa,?_⟩
    rw [show (r.2.2.natAbs:ℤ) = -r.2.2 by omega]
    linear_combination -eq
  · refine ⟨j,r.2.2.natAbs,a,b,jh,by omega,by omega,bound,?_⟩
    rw [show (r.2.2.natAbs:ℤ) = r.2.2 by omega]
    exact eq

end GCDHandoff
