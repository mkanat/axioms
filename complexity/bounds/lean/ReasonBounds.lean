import ReasonSpace.Consequences.Decisions.Ratios

/-! Selected steps of the counting arguments. The polynomial certificates
in count_roots are hypotheses, constructed in Appendix B of the paper. -/
noncomputable section
namespace ReasonBounds
open ReasonSpace ReasonSpace.Paper

/-- Inside every open subinterval there is a promised input on which
every legal answer is small. -/
def Tiny (goal : ℝ → ℝ → Prop) : Prop :=
  ∀ a b ε : ℝ, 0 ≤ a → a < b → b ≤ 1 → 0 < ε →
    ∃ t ∈ Set.Ioo a b, ∀ y, goal t y → y < ε

/-- Work on a connected part of the small neighborhood from Appendix A.
Off the promised inputs the goal relation can allow every output. -/
theorem isolated {goal : ℝ → ℝ → Prop} (small : Tiny goal)
    {E : Type} [TopologicalSpace E] {s : Set E} (conn : IsPreconnected s)
    {t y : E → ℝ} (ct : ContinuousOn t s) {ε : ℝ} (ep : 0 < ε)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc (0:ℝ) 1 ∧ goal (t z) (y z) ∧ ε ≤ y z)
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q := by
  have le {x z : E} (hx : x ∈ s) (hz : z ∈ s) : t x ≤ t z := by
    by_contra! h
    obtain ⟨r,hr,hit⟩ := small _ _ _ (valid z hz).1.1 h (valid x hx).1.2 ep
    obtain ⟨u,hu,rfl⟩ := conn.intermediate_value hz hx ct (Set.Ioo_subset_Icc_self hr)
    exact (not_lt.mpr (valid u hu).2.2) (hit _ (valid u hu).2.1)
  exact le_antisymm (le hp hq) (le hq hp)

/-- A legal comparison on the line is determined by the two factors.
The theorem includes arbitrary permissible Collection participants. -/
theorem factors {I : Type} [Fintype I] {s : Laws I} {p : I → ℝ}
    (hp : RepresentsAll p s) {u v w : W I} (h : Ask u v w) :
    let a := mark p u - mark p v
    let b := mark p u - mark p w
    s.r u v w ↔ (a-b)*(a+b) ≤ 0 := by
  dsimp only
  rw [hp.weak h,← dist_sq_le,Real.dist_eq,Real.dist_eq,sq_abs,sq_abs,
    ← sub_nonpos,show ∀ a b : ℝ, a^2-b^2 = (a-b)*(a+b) from fun a b => by ring]

/-- Coordinates of every fixed expression interpolate with the individuals. -/
theorem interpolate {I : Type} [Fintype I] (p q : I → ℝ) (u : W I) (a : ℝ) :
    mark (fun i => (1-a)*p i+a*q i) u = (1-a)*mark p u+a*mark q u := by
  simp only [mark,smul_eq_mul,Finset.mul_sum,← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => by ring

/-- Once the refined records separate inputs, count their padded sign pairs. -/
theorem line_count {L q : ℕ} (record : Fin L → Fin q → Fin 3 × Fin 3)
    (sep : Function.Injective record) : L ≤ 9^q := by
  simpa using Fintype.card_le_of_injective record sep

/-- Inside an interval of the input line, every live output label
is forbidden on some promised input in each open subinterval. -/
theorem fixed_answer {E : Type} [TopologicalSpace E]
    {s : Set E} (conn : IsPreconnected s) {t : E → ℝ}
    (ct : ContinuousOn t s) {a b : ℝ} (allow : ℝ → Prop)
    (miss : ∀ l r : ℝ, a ≤ l → l < r → r ≤ b → ∃ x ∈ Set.Ioo l r, ¬ allow x)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc a b ∧ allow (t z))
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q := by
  have le {u v : E} (hu : u ∈ s) (hv : v ∈ s) : t u ≤ t v := by
    by_contra! h
    obtain ⟨x,hx,fail⟩ := miss _ _ (valid v hv).1.1 h (valid u hu).1.2
    obtain ⟨z,hz,rfl⟩ := conn.intermediate_value hv hu ct (Set.Ioo_subset_Icc_self hx)
    exact fail (valid z hz).2
  exact le_antisymm (le hp hq) (le hq hp)

/-- Charge one root polynomial per answer label and read history.
The index of the label need not be available to the running procedure. -/
theorem count_labels {L r k d h : ℕ} (t : Fin L → ℝ) (inj : Function.Injective t)
    (cert : (Fin r → Fin 3) → Fin h → Polynomial ℝ)
    (ne : ∀ i j, cert i j ≠ 0) (deg : ∀ i j, (cert i j).natDegree ≤ 5^(1+d*k))
    (hit : ∀ n, ∃ i j, (cert i j).IsRoot (t n)) :
    L ≤ 3^r * (h * 5^(1+d*k)) := by
  classical
  let all := ∏ i, ∏ j, cert i j
  have nz : all ≠ 0 := Finset.prod_ne_zero_iff.mpr fun i _ =>
    Finset.prod_ne_zero_iff.mpr fun j _ => ne i j
  have sub : (Finset.univ.image t).val ⊆ all.roots := by
    intro x hx
    obtain ⟨n,_,rfl⟩ := Finset.mem_image.mp (show x ∈ Finset.univ.image t from hx)
    obtain ⟨i,j,hij⟩ := hit n
    apply (Polynomial.mem_roots nz).mpr
    rw [Polynomial.IsRoot.def,show all = _ from rfl,Polynomial.eval_prod]
    apply Finset.prod_eq_zero (Finset.mem_univ i)
    rw [Polynomial.eval_prod]
    exact Finset.prod_eq_zero (Finset.mem_univ j) hij
  have card := Polynomial.card_le_degree_of_subset_roots sub
  rw [Finset.card_image_of_injective _ inj,Finset.card_univ,Fintype.card_fin] at card
  refine card.trans ((Polynomial.natDegree_prod_le _ _).trans ?_)
  have le (i) : (∏ j, cert i j).natDegree ≤ h * 5^(1+d*k) := by
    apply (Polynomial.natDegree_prod_le _ _).trans
    simpa using Finset.sum_le_sum (s := Finset.univ) (fun j _ => deg i j)
  simpa using Finset.sum_le_sum (s := Finset.univ) (fun i _ => le i)

/-- One nonzero univariate polynomial for each padded read record.
The input values may occur under multiple records. -/
theorem count_roots {L r k d : ℕ}
    (t : Fin L → ℝ) (inj : Function.Injective t)
    (cert : (Fin r → Fin 3) → Polynomial ℝ)
    (ne : ∀ i, cert i ≠ 0) (deg : ∀ i, (cert i).natDegree ≤ 5^(1+d*k))
    (hit : ∀ j, ∃ i, (cert i).IsRoot (t j)) : L ≤ 3^r * 5^(1+d*k) := by
  simpa using count_labels (k := k) (d := d) (h := 1) t inj
    (fun i _ => cert i) (fun i _ => ne i) (fun i _ => deg i)
    (fun j => by obtain ⟨i,h⟩ := hit j; exact ⟨i,0,h⟩)

/-- The read branch selects one of three winners. The other branch
creates a replacement with one imposed decision. -/
def tripleCosts (m c : ℕ) : ℕ × ℕ × ℕ := (m-c, min c m, min c m)

theorem triple_upper (m c : ℕ) :
    let (r,f,b) := tripleCosts m c
    b ≤ c ∧ r + b = m ∧ r + f + b = m + min c m := by
  simp only [tripleCosts]
  omega

/-- A padded history fixes the winners on the reported original triples.
Only the choices on the omitted triples remain to be encoded. -/
theorem triple_lower {m r c : ℕ}
    (hist : (Fin m → Fin 3) → Fin r → Fin 3)
    (missing : (Fin r → Fin 3) → Finset (Fin m))
    (small : ∀ h, (missing h).card ≤ c)
    (fixed : ∀ x y, hist x = hist y → ∀ i, i ∉ missing (hist x) → x i = y i) :
    m - c ≤ r := by
  classical
  let enc : (Fin m → Fin 3) → (Σ h : Fin r → Fin 3, ↥(missing h) → Fin 3) :=
    fun x => ⟨hist x, fun i => x i⟩
  have inj : Function.Injective enc := by
    intro x y e
    have eq := congrArg Sigma.fst e
    change hist x = hist y at eq
    funext i
    by_cases hi : i ∈ missing (hist x)
    · let get (v : Σ h : Fin r → Fin 3, ↥(missing h) → Fin 3) :=
        if h : i ∈ missing v.1 then v.2 ⟨i,h⟩ else 0
      have hy : i ∈ missing (hist y) := eq ▸ hi
      simpa [get,enc,hi,hy] using congrArg get e
    · exact fixed x y eq i hi
  have bound := Fintype.card_le_of_injective enc inj
  rw [Fintype.card_sigma] at bound
  have h : 3^m ≤ 3^(r+c) := by
    have le := Finset.sum_le_sum (s := Finset.univ)
      (fun h _ => Nat.pow_le_pow_right (show 0 < 3 by decide) (small h))
    simp only [Fintype.card_fun,Fintype.card_fin,Fintype.card_coe] at bound
    simpa [pow_add] using bound.trans le
  have := (Nat.pow_le_pow_iff_right (by decide : 1 < 3)).mp h
  omega

/-! Joint budgets. The finite report problem below allows any encoder into
r ternary answers. The sufficient encoder just reads an initial segment.
The paper proves that the geometric problem realizes these promises. -/
abbrev Budget := ℕ × ℕ × ℕ
abbrev Pattern (m : ℕ) := Fin m → Fin 3

/-- Each row demands a correct prefix, a number of switched helpers and
a stock increase. The acceptable row can depend on the input. -/
def Reports (rows : Set Budget) (m r f c : ℕ) : Prop :=
  ∃ (hist : Pattern m → Pattern r) (answer : Pattern r → Pattern m),
    ∀ x, ∃ row ∈ rows, row.2.1 ≤ f ∧ row.2.2 ≤ c ∧
      ∀ i : Fin m, i.val < row.1 → answer (hist x) i = x i

def resize {a : ℕ} (b : ℕ) (x : Pattern a) : Pattern b :=
  fun i => if h : i.val < a then x ⟨i.val,h⟩ else 0

theorem report_iff {rows : Set Budget} {m r f c : ℕ}
    (fit : ∀ row ∈ rows, row.1 ≤ m) :
    Reports rows m r f c ↔ ∃ row ∈ rows, row ≤ (r,f,c) := by
  constructor
  · rintro ⟨hist,ans,ok⟩
    by_contra bad
    have long (x : Pattern m) : r < m ∧
        ∀ i : Fin m, i.val < r+1 → ans (hist x) i = x i := by
      obtain ⟨row,mem,hf,hc,h⟩ := ok x
      have lt : r < row.1 := lt_of_not_ge fun le => bad ⟨row,mem,le,hf,hc⟩
      exact ⟨lt.trans_le (fit _ mem),fun i hi => h i (hi.trans_le lt)⟩
    have len := (long (fun _ => 0)).1
    have inj : Function.Injective (fun x : Pattern (r+1) => hist (resize m x)) := by
      intro x y eq
      funext i
      let k : Fin m := i.castLE len
      have e := (long (resize m x)).2 k i.isLt
      change hist (resize m x) = hist (resize m y) at eq
      rw [eq,(long (resize m y)).2 k i.isLt] at e
      simpa [k,resize,i.isLt] using e.symm
    have bound : 3^(r+1) ≤ 3^r := by
      simpa [Pattern] using Fintype.card_le_of_injective _ inj
    exact (Nat.not_succ_le_self r) ((Nat.pow_le_pow_iff_right (by decide : 1 < 3)).mp bound)
  · rintro ⟨row,mem,hr,hf,hc⟩
    refine ⟨resize r, resize m,fun x => ⟨row,mem,hf,hc,?_⟩⟩
    intro i hi
    simp [resize,hi.trans_le hr,i.isLt]

/-- Every nonempty upward closed set of budgets has a finite set of minimal
rows, and the corresponding finite prefix task realizes precisely that set. -/
theorem realize_budgets (s : Set Budget) (up : IsUpperSet s) (ne : s.Nonempty) :
    ∃ (rows : Set Budget) (m : ℕ), rows.Finite ∧ rows.Nonempty ∧
      (∀ row ∈ rows, row.1 ≤ m) ∧ (∀ r f c, Reports rows m r f c ↔ (r,f,c) ∈ s) := by
  let rows := {x | Minimal (· ∈ s) x}
  have finite : rows.Finite := WellQuasiOrderedLE.finite_of_isAntichain
    (setOfPred_minimal_antichain _)
  obtain ⟨bound,hb⟩ := finite.bddAbove
  have fit : ∀ row ∈ rows, row.1 ≤ bound.1 := fun _ h => (hb h).1
  obtain ⟨x,hx⟩ := ne
  obtain ⟨y,_,hy⟩ := exists_minimal_le_of_wellFoundedLT (· ∈ s) x hx
  refine ⟨rows,bound.1,finite,⟨y,hy⟩,fit,fun r f c => ?_⟩
  rw [report_iff fit]
  constructor
  · rintro ⟨row,mem,le⟩
    exact up le mem.1
  · intro h
    obtain ⟨row,le,mem⟩ := exists_minimal_le_of_wellFoundedLT (· ∈ s) _ h
    exact ⟨row,mem,le⟩

/-- One of the three minimal options is never cheapest under positive prices. -/
theorem price_misses (a c : ℝ) (ha : 0 < a) (hc : 0 < c) :
    min (3*a) (3*c) < 2*a + 2*c := by
  rcases le_total a c with h|h
  · exact lt_of_le_of_lt (min_le_left _ _) (by linarith)
  · exact lt_of_le_of_lt (min_le_right _ _) (by linarith)

/-- Allocation with s mutable spares. Missing winners must be covered by
changed spares or new individuals. -/
theorem allocation_lower {m s r f c : ℕ}
    (hist : Pattern m → Pattern r)
    (missing : Pattern r → Finset (Fin m))
    (small : ∀ h, (missing h).card ≤ min s f + c)
    (fixed : ∀ x y, hist x = hist y → ∀ i, i ∉ missing (hist x) → x i = y i) :
    m ≤ r + min s f + c := by
  have := triple_lower hist missing small fixed
  omega

theorem allocation_upper (m s r f c : ℕ) (h : m ≤ r + min s f + c) :
    ∃ a b d : ℕ, a ≤ r ∧ b ≤ f ∧ b ≤ s ∧ d ≤ c ∧ a+b+d = m := by
  exact ⟨min r m,min (min s f) (m-r),m-r-min s f,by omega⟩

/-- Use three children for a read, or four if the proof splits a tie.
Imposed decisions can have two children in the latter proof.
Unused branches can be given empty leaves. -/
inductive CountTree where
  | stop (cases : ℕ)
  | fork (b : ℕ) (children : Fin (b+1) → CountTree)

namespace CountTree

def total : CountTree → ℕ
  | stop n => n
  | fork _ children => ∑ i, (children i).total

/-- Product of branch counts along one path and number of cases at its leaf. -/
inductive Path : CountTree → ℕ → ℕ → Prop where
  | stop (n : ℕ) : Path (.stop n) 1 n
  | fork {b p n : ℕ} {children : Fin (b+1) → CountTree} (i : Fin (b+1)) :
      Path (children i) p n → Path (.fork b children) ((b+1)*p) n

/-- A single path witnesses the joint lower bound even with unequal
depths and different capacities at different leaves. -/
theorem heavy (t : CountTree) : ∃ p n, t.Path p n ∧ t.total ≤ p*n := by
  induction t with
  | stop n => exact ⟨1,n,.stop n,by simp [total]⟩
  | fork b children ih =>
    have large : ∃ i, (∑ j, (children j).total) ≤ (b+1)*(children i).total := by
      by_contra! small
      have h := Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty (fun i _ => small i)
      simp [← Finset.mul_sum] at h
    obtain ⟨i,hi⟩ := large
    obtain ⟨p,n,path,hn⟩ := ih i
    exact ⟨_,_,.fork i path,by rw [total,mul_assoc]; exact hi.trans (Nat.mul_le_mul_left _ hn)⟩

end CountTree

/-- An affine piece can branch in two only by consuming a dimension.
The arguments encode that geometric condition and separation of inputs. -/
theorem mixed_count {L r k : ℕ}
    (record : Fin L → (Fin r → Fin 3) × (Fin (k+1) → Fin 2))
    (sep : Function.Injective record) : L ≤ 3^r * 2^(k+1) := by
  simpa using Fintype.card_le_of_injective record sep

/-- A restricted coordinate difference has entries of magnitude at most
one. Any two distinct nonzero entries are opposite. -/
def Difference {j : ℕ} (v : Fin j → ℤ) : Prop :=
  (∀ i, |v i| ≤ 1) ∧ ∀ i k, i ≠ k → v i ≠ 0 → v k ≠ 0 → v i + v k = 0

theorem unit_minor {j : ℕ} (A : Matrix (Fin j) (Fin j) ℤ)
    (diff : ∀ i, Difference (A i)) : |A.det| ≤ 1 := by
  induction j with
  | zero => simp [Matrix.det_fin_zero]
  | succ n ih =>
    by_cases sparse : ∃ i k, ∀ l, l ≠ k → A i l = 0
    · obtain ⟨i,k,hk⟩ := sparse
      have sub : ∀ l, Difference ((A.submatrix i.succAbove k.succAbove) l) := by
        intro l
        exact ⟨fun s => (diff _).1 _,fun s t ne =>
          (diff _).2 _ _ (Fin.succAbove_right_injective.ne ne)⟩
      rw [Matrix.det_succ_row A i,Finset.sum_eq_single k]
      · rw [abs_mul,abs_mul,abs_neg_one_pow,one_mul]
        exact (mul_le_of_le_one_left (abs_nonneg _) ((diff i).1 k)).trans (ih _ sub)
      · intro l _ h
        simp [hk l h]
      · simp
    · push Not at sparse
      have kill : A.mulVec 1 = 0 := by
        funext i
        obtain ⟨k,_,hk⟩ := sparse i 0
        obtain ⟨l,ne,hl⟩ := sparse i k
        have pair := (diff i).2 l k ne hl hk
        have rest : ∀ x ∈ Finset.univ, x ∉ ({l,k} : Finset (Fin (n+1))) → A i x = 0 := by
          intro x _ out
          simp at out
          by_contra nz
          have := (diff i).2 x k out.2 nz hk
          have := (diff i).2 x l out.1 nz hl
          omega
        simp only [Matrix.mulVec,dotProduct,Pi.one_apply,mul_one,Pi.zero_apply]
        rw [← Finset.sum_subset (Finset.subset_univ _) rest]
        simpa [ne] using pair
      have e := congrArg (fun v => A.adjugate.mulVec v) kill
      simp only [Matrix.mulVec_mulVec,Matrix.adjugate_mul,Matrix.smul_mulVec,
        Matrix.one_mulVec,Matrix.mulVec_zero] at e
      have z : A.det = 0 := by simpa using congrFun e 0
      simp [z]

/-- Each row is the sum of at most width differences, padded with zeros. -/
theorem minor_bound {j width : ℕ} (A : Matrix (Fin j) (Fin j) ℤ)
    (v : Fin j → Fin width → Fin j → ℤ)
    (rows : ∀ i, A i = ∑ k, v i k) (diff : ∀ i k, Difference (v i k)) :
    A.det.natAbs ≤ width^j := by
  let f := (Matrix.detRowAlternating (n := Fin j) (R := ℤ)).toMultilinearMap
  have det : A.det = f (fun i => ∑ k, v i k) :=
    congrArg f (funext rows)
  have small (p : Fin j → Fin width) : |f (fun i => v i (p i))| ≤ 1 :=
    unit_minor (Matrix.of (fun i => v i (p i))) (fun i => diff i _)
  have h : |A.det| ≤ (width:ℤ)^j := by
    rw [det,MultilinearMap.map_sum f v]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    simpa using Finset.sum_le_sum (s := Finset.univ) (fun p _ => small p)
  rw [← Int.natCast_natAbs] at h
  exact_mod_cast h

/-- A pivot system fixes the reduced input coordinate on all its
real solutions. No realization or positivity condition is required of
the other coordinates of the algebraic solution. -/
theorem denominator {p n j width : ℕ} (cop : p.Coprime n) (pos : 0 < n)
    (A : Matrix (Fin j) (Fin j) ℤ) (nz : A.det ≠ 0)
    (v : Fin j → Fin width → Fin j → ℤ)
    (rows : ∀ i, A i = ∑ k, v i k) (diff : ∀ i k, Difference (v i k))
    (b : Fin j → ℤ) (col : Fin j)
    (fixed : ∀ x : Fin j → ℝ, (∀ i, ∑ k, (A i k : ℝ)*x k = b i) →
      x col = (p:ℝ)/n) : n ≤ width^j := by
  let y := A.cramer b
  have d : (A.det : ℝ) ≠ 0 := by exact_mod_cast nz
  have sol (i : Fin j) : ∑ k, (A i k : ℝ)*((y k:ℝ)/A.det) = b i := by
    have h : ∑ k, A i k*y k = A.det * b i := congrFun (Matrix.mulVec_cramer A b) i
    simp only [← mul_div_assoc,← Finset.sum_div]
    rw [div_eq_iff d,mul_comm (b i : ℝ)]
    exact_mod_cast h
  have eq := (div_eq_div_iff d (show (n:ℝ) ≠ 0 by positivity)).mp (fixed _ sol)
  have z : y col * (n:ℤ) = (p:ℤ) * A.det := by exact_mod_cast eq
  have nat : (y col).natAbs * n = p * A.det.natAbs := by
    simpa [Int.natAbs_mul] using congrArg Int.natAbs z
  have dvd : n ∣ A.det.natAbs := cop.symm.dvd_of_dvd_mul_left
    ⟨(y col).natAbs, nat.symm.trans (Nat.mul_comm _ _)⟩
  exact (Nat.le_of_dvd (Int.natAbs_pos.mpr nz) dvd).trans (minor_bound A v rows diff)

/-- For preparation from two fixed anchors, a designated target coordinate
uses a placement variable. There is no extra, freely supplied input variable.
Use base two for ordinary ties and three when half-distance ties are allowed. -/
theorem prepare_bound {p n j width r f c u : ℕ}
    (base : 0 < width) (cop : p.Coprime n) (pos : 0 < n)
    (A : Matrix (Fin j) (Fin j) ℤ) (nz : A.det ≠ 0)
    (v : Fin j → Fin width → Fin j → ℤ)
    (rows : ∀ i, A i = ∑ k, v i k) (diff : ∀ i k, Difference (v i k))
    (b : Fin j → ℤ) (col : Fin j)
    (fixed : ∀ x : Fin j → ℝ, (∀ i, ∑ k, (A i k : ℝ)*x k = b i) →
      x col = (p:ℝ)/n)
    (ties : j ≤ r + f) (places : j ≤ c + u) :
    n ≤ width^(r + f) ∧ n ≤ width^(c + u) := by
  have le := denominator cop pos A nz v rows diff b col fixed
  exact ⟨le.trans (Nat.pow_le_pow_right base ties), le.trans (Nat.pow_le_pow_right base places)⟩

/-- The auxiliary coordinates in §7.6 are indexed by the individuals
in a finite history. Every distinct pair gains the same squared distance. -/
def basis {I : Type} [DecidableEq I] (i j : I) : ℝ := if j = i then 1 else 0

theorem basis_gap {I : Type} [Fintype I] [DecidableEq I] {i j : I} (ne : i ≠ j) :
    ∑ a, (basis i a - basis j a)^2 = 2 := by
  have eq (a : I) : (basis i a - basis j a)^2 = basis i a + basis j a := by
    by_cases h : a = i
    · simp [basis,h,ne]
    · by_cases g : a = j <;> norm_num [basis,h,g,Ne.symm ne]
  simp_rw [eq]
  rw [Finset.sum_add_distrib]
  norm_num [basis]

theorem basis_off_line {I : Type} [DecidableEq I] {a x b : I}
    (xa : x ≠ a) (xb : x ≠ b) (t : ℝ) :
    ¬ ∀ i, basis x i = (1-t)*basis a i + t*basis b i := by
  intro h
  simpa [basis,xa,xb] using h x

end ReasonBounds
