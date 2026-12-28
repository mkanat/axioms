import Inference.Descriptions
import Mathlib.Algebra.Group.Fin.Basic

/-! Sharpness of the individual upper bound. Color ij by i+j modulo n.
Order the colors 0,2,1,4,3,6,5,..., leaving an unmatched last color in
place. No three consecutive colors are in arithmetic progression modulo n.
At each judge all colors occur except the color of its missing loop. -/

namespace Inference.Individual

open Finset

namespace Sharp

variable {n : ℕ} [NeZero n]

private def swap (n k : ℕ) :=
  if k = 0 then 0 else if k % 2 = 0 then k-1 else if k+1 < n then k+1 else k

omit [NeZero n] in
private theorem inv {k : ℕ} (h : k < n) : swap n (swap n k) = k := by
  by_cases zero : k = 0
  · simp [zero,swap]
  unfold swap
  split_ifs <;> first | contradiction | omega

private def color (a : Fin n) : Fin n := ⟨swap n a, by unfold swap; split_ifs <;> omega⟩

omit [NeZero n] in
private theorem undo (a : Fin n) : color (color a) = a := Fin.ext (inv a.isLt)

omit [NeZero n] in
private theorem no_progression (hn : 4 ≤ n) (a b c : Fin n)
    (h : a.val + 1 = b.val) (k : b.val + 1 = c.val) :
    color a + color c ≠ color b + color b := by
  intro eq
  have e := congrArg Fin.val eq
  rw [Fin.val_add_eq_ite,Fin.val_add_eq_ite] at e
  simp only [color,swap] at e
  split_ifs at e <;> omega

abbrev Edge (n : ℕ) := Finset (Fin n)

private def level (x : Edge n) := (color (∑ i ∈ x, i)).val

private theorem pair {i j : Fin n} (ne : j ≠ i) :
    level {i,j} = (color (i+j)).val := by simp [level,ne.symm]

omit [NeZero n] in
private theorem rep {i : Fin n} {x : Edge n} (hx : x ∈ starAt univ i) :
    ∃ j, j ≠ i ∧ x = {i,j} := by
  obtain ⟨h,hi⟩ := mem_filter.mp hx
  obtain ⟨a,b,ne,rfl⟩ := card_eq_two.mp (mem_powersetCard.mp h).2
  simp at hi
  rcases hi with rfl | rfl
  · exact ⟨_,ne.symm,rfl⟩
  · exact ⟨_,ne,pair_comm ..⟩

private theorem inject {i : Fin n} {x y : Edge n}
    (hx : x ∈ starAt univ i) (hy : y ∈ starAt univ i) (eq : level x = level y) : x = y := by
  obtain ⟨a,ha,rfl⟩ := rep hx
  obtain ⟨b,hb,rfl⟩ := rep hy
  rw [pair ha,pair hb] at eq
  have h := congrArg color (Fin.ext eq)
  rw [undo,undo] at h
  rw [add_left_cancel h]

private theorem missing {i : Fin n} (v : Fin n)
    (absent : ∀ x ∈ starAt univ i, level x ≠ v.val) : color v = i+i := by
  let j := color v - i
  have sum : i+j = color v := by rw [add_comm]; exact sub_add_cancel _ _
  by_cases eq : j = i
  · rw [← sum,eq]
  have mem : {i,j} ∈ starAt univ i := by
    simp [starAt,differences,Ne.symm eq]
  exact (absent _ mem (by rw [pair eq,sum,undo])).elim

omit [NeZero n] in
private theorem center {i j : Fin n} {x y : Edge n}
    (a : x ∈ starAt univ i) (b : y ∈ starAt univ i)
    (c : x ∈ starAt univ j) (d : y ∈ starAt univ j) (ne : x ≠ y) : i = j := by
  by_contra h
  have same (z : Edge n) (u : z ∈ starAt univ i) (v : z ∈ starAt univ j) :
      {i,j} = z :=
    eq_of_subset_of_card_le (insert_subset (mem_filter.mp u).2
      (singleton_subset_iff.mpr (mem_filter.mp v).2))
      (by rw [card_pair h, (mem_powersetCard.mp (mem_filter.mp u).1).2])
  exact ne ((same x a c).symm.trans (same y b d))

private theorem no_bridge (hn : 4 ≤ n) {i : Fin n} {x y z : Edge n}
    (hx : x ∈ starAt univ i) (hy : y ∈ starAt univ i)
    (gap : ∀ t ∈ starAt univ i, level x < level t → level y ≤ level t)
    (lo : level x < level z) (hi : level z < level y)
    (xz : (x,z) ∈ menu univ) (zy : (z,y) ∈ menu univ) : False := by
  have absent (v : Fin n) (a : level x < v.val) (b : v.val < level y) :
      color v = i+i :=
    missing v (fun t ht eq => by have := gap t ht (by omega); omega)
  have bound : level y < n := Fin.isLt _
  have unique (v : Fin n) (a : level x < v.val) (b : v.val < level y) :
      v.val = level z := by
    have e := (absent v a b).trans (absent ⟨level z,by omega⟩ lo hi).symm
    have := congrArg color e
    rw [undo,undo] at this
    exact congrArg Fin.val this
  have h1 := unique ⟨level x + 1,by omega⟩ (by simp) (by simp; omega)
  have h2 := unique ⟨level y - 1,by omega⟩ (by simp; omega) (by simp; omega)
  simp only at h1 h2
  obtain ⟨a,_,xa,za,_⟩ := (legal univ).mp xz
  obtain ⟨b,_,zb,yb,_⟩ := (legal univ).mp zy
  have out : z ∉ starAt univ i := fun hz => (gap z hz lo).not_gt hi
  have ai : a ≠ i := by rintro rfl; contradiction
  have bi : b ≠ i := by rintro rfl; contradiction
  have xe : x = {i,a} := by
    obtain ⟨j,_,rfl⟩ := rep hx
    have := (mem_filter.mp xa).2
    simp [ai] at this
    rw [this]
  have ye : y = {i,b} := by
    obtain ⟨j,_,rfl⟩ := rep hy
    have := (mem_filter.mp yb).2
    simp [bi] at this
    rw [this]
  have ba : b ≠ a := by rintro rfl; rw [xe] at lo; rw [ye] at hi; omega
  have ze : z = {a,b} := by
    obtain ⟨j,_,rfl⟩ := rep za
    have := (mem_filter.mp zb).2
    simp [ba] at this
    rw [this]
  have mid := absent ⟨level z,by omega⟩ lo hi
  rw [xe, pair ai] at h1
  rw [ye, pair bi] at h2
  have eq : a+b = i+i := by
    have zc : (⟨level z,by omega⟩ : Fin n) = color (a+b) := Fin.ext (by simp only [ze,pair ba])
    rw [zc] at mid
    exact (undo _).symm.trans mid
  apply no_progression hn (color (i+a)) ⟨level z,by omega⟩ (color (i+b)) h1
    (by change level z + 1 = _; rw [ye,pair bi] at hi; omega)
  rw [undo,undo,mid,← eq]
  rw [show i + a + (i + b) = (i+i)+(a+b) by rw [add_add_add_comm],eq]

private noncomputable def ranks (x : Edge n) : ℝ := level x

variable {K : Finset (Edge n × Edge n)} {x y : Edge n}

private theorem strict_step (sub : K ⊆ menu univ) {e} (he : e ∈ K)
    (j : Joins e x y) (le : ranks x ≤ ranks y) :
    (x,y) ∈ menu univ ∧ level x < level y := by
  have mem : (x,y) ∈ menu univ := by
    rcases j with rfl | rfl
    · exact sub he
    obtain ⟨i,hi,a,b,h⟩ := (legal univ).mp (sub he)
    exact (legal univ).mpr ⟨i,hi,b,a,h.symm⟩
  obtain ⟨i,_,a,b,h⟩ := (legal univ).mp mem
  have l : level x ≤ level y := by exact_mod_cast (show (level x : ℝ) ≤ level y from le)
  exact ⟨mem,lt_of_le_of_ne l fun e => h (inject a b e)⟩

private theorem steps (sub : K ⊆ menu univ) {m} (p : Chain ranks K x y m) :
    level x + m ≤ level y := by
  induction p with
  | start => exact le_rfl
  | step _ he j le ih => have := (strict_step sub he j le).2; omega

/-- There is room for at most one intermediate level between neighbors. -/
private theorem short {i : Fin n} (gap : ∀ t ∈ starAt univ i,
    level x < level t → level y ≤ level t) : level y ≤ level x + 2 := by
  by_contra! large
  have bound : level y < n := Fin.isLt _
  have eq (v : Fin n) (a : level x < v.val) (b : v.val < level y) : color v = i+i :=
    missing v (fun t ht e => by have := gap t ht (by omega); omega)
  have p := eq ⟨level x+1,by omega⟩ (by simp) (by simp; omega)
  have q := eq ⟨level x+2,by omega⟩ (by simp) (by simp; omega)
  have h := congrArg color (p.trans q.symm)
  rw [undo,undo] at h
  simp at h

private theorem necessary (hn : 4 ≤ n) (sub : K ⊆ menu univ)
    (desc : Describes ranks K (menu univ)) {i : Fin n}
    (hx : x ∈ starAt univ i) (hy : y ∈ starAt univ i) (lt : level x < level y)
    (gap : ∀ t ∈ starAt univ i, level x < level t → level y ≤ level t) :
    ∃ e ∈ K, Joins e x y := by
  have le : ranks x ≤ ranks y := by unfold ranks; exact_mod_cast lt.le
  have f := desc (x,y) ((legal univ).mpr ⟨i,mem_univ _,hx,hy,fun e => lt.ne (e ▸ rfl)⟩)
  obtain ⟨m,_,path⟩ := (shortest_chain le K K.card).mp ⟨_,Subset.rfl,le_rfl,f⟩
  have bound : m ≤ 2 := by have := steps sub path; have := short gap; omega
  cases path with
  | start => omega
  | step p he j h =>
    cases p with
    | start => exact ⟨_,he,j⟩
    | step q he' j' h' =>
      cases q with
      | step => omega
      | start =>
        obtain ⟨xz,lo⟩ := strict_step sub he' j' h'
        obtain ⟨zy,hi⟩ := strict_step sub he j h
        exact (no_bridge hn hx hy gap lo hi xz zy).elim

/-- Every local list needs one distinct question for each nonmaximum entry. -/
theorem attained (hn : 4 ≤ n) :
    ∃ r : Edge n → ℝ, ∀ K ⊆ menu univ, Describes r K (menu univ) → n*(n-2) ≤ K.card := by
  refine ⟨ranks,?_⟩
  intro K sub desc
  have size (i : Fin n) : (starAt univ i).card = n-1 := by
    simpa using star_size univ i (mem_univ _)
  choose top mem high using fun i : Fin n => exists_max_image (starAt univ i) level
    (card_pos.mp (by rw [size]; omega))
  let J := (univ : Finset (Fin n)).sigma fun i => (starAt univ i).erase (top i)
  have count : J.card = n*(n-2) := by
    simp [J,card_sigma,card_erase_of_mem (mem _),size,Nat.sub_sub]
  have judge (e : Edge n × Edge n) (he : e ∈ K) :
      ∃ i, e.1 ∈ starAt univ i ∧ e.2 ∈ starAt univ i := by
    obtain ⟨i,_,a,b,_⟩ := (legal univ).mp (sub he)
    exact ⟨i,a,b⟩
  choose! judge valid using judge
  let label (e : Edge n × Edge n) : Σ _ : Fin n, Edge n :=
    ⟨judge e, if level e.1 < level e.2 then e.1 else e.2⟩
  rw [← count]
  apply card_le_card_of_surjOn label
  rintro ⟨i,x⟩ hx
  obtain ⟨ne,memx⟩ := mem_erase.mp (mem_sigma.mp hx).2
  have lt : level x < level (top i) :=
    lt_of_le_of_ne (high i x memx) fun e => ne (inject memx (mem i) e)
  obtain ⟨y,hy,low⟩ := exists_min_image ((starAt univ i).filter (level x < level ·)) level
    ⟨_,mem_filter.mpr ⟨mem i,lt⟩⟩
  obtain ⟨memy,xy⟩ := mem_filter.mp hy
  obtain ⟨e,he,j⟩ := necessary hn sub desc memx memy xy
    (fun t ht h => low t (mem_filter.mpr ⟨ht,h⟩))
  refine ⟨e,he,?_⟩
  have v := valid e he
  have diff : x ≠ y := fun e => xy.ne (congrArg level e)
  rcases j with rfl | rfl
  · have h := center v.1 v.2 memx memy diff
    simp [label,h,xy]
  · have h := center v.1 v.2 memy memx diff.symm
    simp [label,h,xy.not_gt]

end Sharp
end Inference.Individual
