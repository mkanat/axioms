import ReasonComplexity.Adversary
import ReasonSpace.Consequences.Constructions.Recipes

/-! Bounds allowing arbitrary subjects and both elementary questions. -/
noncomputable section
namespace ReasonComplexity
open Finset
variable {I : Type} [Fintype I] [DecidableEq I]
  {o : I} {x y : I → ℝ} {s u : Finset I}

def Same (s : Finset I) (x y : I → ℝ) := ∀ i ∉ s, x i = y i
def Nearest (o : I) (x : I → ℝ) (i : I) := i ≠ o ∧ ∀ j, j ≠ o → x i ≤ x j

/-- Move any selected candidates closer as a group while preserving
the other positions. This constructs alternative inputs in the proof. -/
theorem shrink (h : Spaced o x) (out : o ∉ s) (ne : s.Nonempty) :
    ∃ y, Low o s y ∧ Same s x y := by
  obtain ⟨u,mu,hu⟩ := s.exists_max_image x ne
  have pos : 0 < x u := h.pos u (fun e => out (e ▸ mu))
  have good : (univ.erase o).Nonempty :=
    ⟨u,mem_erase.mpr ⟨fun e => out (e ▸ mu),mem_univ _⟩⟩
  obtain ⟨v,mv,hv⟩ := (univ.erase o).exists_min_image x good
  let f := x v / (4 * x u)
  have fp : 0 < f := div_pos (h.pos _ (mem_erase.mp mv).1) (by positivity)
  let y := fun i => if i ∈ s then f * x i else x i
  have hit (i) (a : i ∈ s) : y i = f*x i := ite_eq_left a
  have fix : Same s x y := fun i a => (ite_eq_right a).symm
  have sep (i) (a : i ∈ s) (j) (b : j ∉ s) (k : j ≠ o) : 4*y i ≤ y j := by
    rw [hit _ a,← fix _ b]
    refine le_trans (b := 4*(f*x u)) (by gcongr; exact hu i a) ?_
    rw [show 4 * (f * x u) = x v by unfold f; field_simp]
    exact hv j (mem_erase.mpr ⟨k,mem_univ j⟩)
  have zero : y o = 0 := (fix _ out).symm.trans h.zero
  have yp (i) (a : i ≠ o) : 0 < y i := by
    by_cases b : i ∈ s
    · rw [hit i b]; exact mul_pos fp (h.pos _ a)
    · rw [← fix i b]; exact h.pos _ a
  have low (i) (a : i ∈ s) (j) (b : j ∉ s) (k : j ≠ o) : y i < y j := by
    linarith [sep i a j b k,yp j k]
  have inj : Function.Injective y := by
    intro i j eq
    by_cases a : i ∈ s <;> by_cases b : j ∈ s
    · rw [hit i a,hit j b] at eq
      exact h.inj (mul_left_cancel₀ fp.ne' eq)
    · by_cases k : j = o
      · subst j; exact (lt_irrefl _ ((yp i (fun e => out (e ▸ a))).trans_le (eq.trans zero).le)).elim
      exact ((low i a j b k).ne eq).elim
    · by_cases k : i = o
      · subst i; exact (lt_irrefl _ ((yp j (fun e => out (e ▸ b))).trans_le (eq.symm.trans zero).le)).elim
      exact ((low j b i a k).ne eq.symm).elim
    · exact h.inj ((fix _ a).trans (eq.trans (fix _ b).symm))
  refine ⟨y,⟨⟨zero,yp,inj,?_⟩,out,low⟩,fix⟩
  intro i j lt
  by_cases a : i ∈ s <;> by_cases b : j ∈ s
  · rw [hit i a,hit j b] at lt ⊢
    rw [mul_left_comm]
    exact mul_le_mul_of_nonneg_left (h.gap _ _ ((mul_lt_mul_iff_right₀ fp).mp lt)) fp.le
  · apply sep i a j b
    intro e
    subst j
    linarith [yp i (fun e => out (e ▸ a))]
  · by_cases k : i = o
    · subst i; linarith
    exact (lt.asymm (low _ b _ a k)).elim
  · rw [← fix _ a,← fix _ b] at lt ⊢
    exact h.gap _ _ lt

omit [Fintype I] in
theorem widen (h : Low o s x) (sub : u ⊆ s) (g : Low o u y) (fix : Same u x y) :
    Low o s y ∧ Same s x y := by
  have f : Same s x y := fun i a => fix i (fun k => a (sub k))
  refine ⟨⟨g.toSpaced,h.out,?_⟩,f⟩
  intro i mi j mj nj
  by_cases k : i ∈ u
  · exact g.below _ k _ (fun l => mj (sub l)) nj
  · rw [← fix _ k,← f _ mj]
    exact h.below _ mi _ mj nj

theorem can_win (h : Low o s x) {i} (m : i ∈ s) :
    ∃ y, Low o s y ∧ Same s x y ∧ ∀ j, Nearest o y j → j = i := by
  have a : i ≠ o := fun e => h.out (e ▸ m)
  obtain ⟨y,g,k⟩ := shrink h.toSpaced (s := {i}) (by simp [Ne.symm a]) (singleton_nonempty i)
  obtain ⟨l,f⟩ := widen h (singleton_subset_iff.mpr m) g k
  refine ⟨y,l,f,?_⟩
  intro j b
  by_contra ne
  exact (g.below i (mem_singleton_self _) j (by simpa) b.1).not_ge (b.2 _ a)

theorem at_most_one (h : Low o s x) (j : I)
    (win : ∀ y, Low o s y → Same s x y → Nearest o y j) : s.card ≤ 1 := by
  have all (i) (m : i ∈ s) : j = i := by
    obtain ⟨y,g,f,l⟩ := can_win h m
    exact l j (win _ g f)
  exact card_le_one.mpr (fun i mi k mk => (all i mi).symm.trans (all k mk))

inductive Strategy (I : Type) where
  | done (result : I)
  | ask (t : Test I) (branch : Ordering → Strategy I)

def run : Strategy I → (I → ℝ) → I
  | .done j, _ => j
  | .ask t f, x => run (f (answer t x)) x

def cost : Strategy I → (I → ℝ) → ℕ
  | .done _, _ => 0
  | .ask t f, x => cost (f (answer t x)) x + 1

/-- The long path is realized by a single admissible input. -/
theorem adaptive (h : Low o s x) (p : Strategy I)
    (ok : ∀ y, Low o s y → Same s x y → Nearest o y (run p y)) :
    ∃ y, Low o s y ∧ Same s x y ∧ s.card ≤ cost p y + 1 := by
  induction p generalizing s x with
  | done i => exact ⟨x,h,fun _ _ => rfl,at_most_one h i ok⟩
  | ask t f ih =>
    by_cases small : s.card ≤ 1
    · exact ⟨x,h,fun _ _ => rfl,small.trans (by omega)⟩
    let u := s.erase (edge o t).1
    have sub : u ⊆ s := erase_subset _ _
    have sz : s.card ≤ u.card + 1 := by
      unfold u; rw [card_erase_eq_ite]; split <;> omega
    obtain ⟨y,g,k⟩ := shrink h.toSpaced (s := u) (fun a => h.out (sub a))
      (card_pos.mp (by omega))
    have stay (z) (l : Low o u z) (b : Same u y z) :
        (Low o s z ∧ Same s x z) ∧ answer t y = answer t z := by
      exact ⟨widen h sub l (fun i a => (k i a).trans (b i a)),
        edge_invariance t g l b (by simp [u])⟩
    have tail (z) (l : Low o u z) (b : Same u y z) :
        Nearest o z (run (f (answer t y)) z) := by
      obtain ⟨⟨a,m⟩,e⟩ := stay z l b
      rw [e]
      exact ok z a m
    obtain ⟨z,l,b,w⟩ := ih (answer t y) g tail
    obtain ⟨⟨a,m⟩,e⟩ := stay z l b
    exact ⟨z,a,m,by rw [cost,← e]; omega⟩

def pairs (o : I) (ts : List (Test I)) : Finset (Finset I) :=
  (ts.map fun t => ({(edge o t).1,(edge o t).2} : Finset I)).toFinset

theorem fixed_batch (h : Low o s x) (ts : List (Test I)) (report : List Ordering → I)
    (ok : ∀ y, Low o s y → Same s x y →
      Nearest o y (report (ts.map fun t => answer t y))) :
    s.card.choose 2 ≤ ts.length := by
  have cover : s.powersetCard 2 ⊆ pairs o ts := by
    intro u hu
    obtain ⟨sub,n⟩ := mem_powersetCard.mp hu
    by_contra missing
    obtain ⟨y,g,k⟩ := shrink h.toSpaced (s := u) (fun a => h.out (sub a))
      (card_pos.mp (by omega))
    have small : u.card ≤ 1 := by
      refine at_most_one g (report (ts.map fun t => answer t y)) ?_
      intro z l b
      obtain ⟨a,m⟩ := widen h sub l (fun i t => (k i t).trans (b i t))
      have eq : ts.map (fun t => answer t y) = ts.map (fun t => answer t z) := by
        apply List.map_congr_left
        intro t mt
        apply edge_invariance t g l b
        rintro ⟨v,w⟩
        have diff : (edge o t).1 ≠ (edge o t).2 := by
          unfold edge; split_ifs <;> first | exact t.ac | exact t.ab | exact t.bc
        have same : ({(edge o t).1,(edge o t).2} : Finset I) = u :=
          eq_of_subset_of_card_le (insert_subset v (singleton_subset_iff.mpr w)) (by rw [n,card_pair diff])
        exact missing (List.mem_toFinset.mpr (List.mem_map.mpr ⟨t,mt,same⟩))
      rw [eq]
      exact ok z a m
    omega
  rw [← card_powersetCard]
  exact (card_le_card cover).trans (by
    unfold pairs
    exact (List.toFinset_card_le _).trans (by simp))


def sample (n : ℕ) (i : Fin (n+1)) : ℝ := if i = 0 then 0 else 4 ^ i.val

theorem instances (n : ℕ) :
    Low 0 (univ.erase 0) (sample n) ∧ (univ.erase (0 : Fin (n+1))).card = n := by
  have mono : StrictMono (sample n) := by
    intro i j lt
    have ne : j ≠ 0 := fun e => (Fin.not_lt_zero i) (e ▸ lt)
    simp only [sample,ne,↓reduceIte]
    split
    · positivity
    · exact pow_lt_pow_right₀ (by norm_num) lt
  have pos (i : Fin (n+1)) (ne : i ≠ 0) : 0 < sample n i := by
    simp only [sample,ne,↓reduceIte]; positivity
  refine ⟨⟨⟨by simp [sample],pos,mono.injective,?_⟩,by simp,?_⟩,by simp⟩
  · intro i j g
    have lt := mono.lt_iff_lt.mp g
    have ne : j ≠ 0 := fun e => (Fin.not_lt_zero i) (e ▸ lt)
    simp only [sample,ne,↓reduceIte]
    split
    · simp
    · rw [mul_comm,← pow_succ]
      exact pow_le_pow_right₀ (by norm_num) lt
  · intro i _ j k ne
    simp [ne] at k

/-- Every instance used in the lower bound is an admissible stage. -/
def board (h : Spaced o x) : ReasonSpace.Paper.Display.{0} ℝ :=
  ⟨I,inferInstance,ReasonSpace.Paper.ofDrawing x h.inj,x,ReasonSpace.Paper.converse x h.inj⟩

end ReasonComplexity
