import ReasonRelationships

/-! A question may have arbitrary finite Collections as participants.
On the drawings from one_sign its answer is a function of one preference.
We analyze the resulting adaptive procedures, including conversion costs. -/

noncomputable section
namespace ReasonRepresentation

variable {I J Y Z : Type}
abbrev Signs (I : Type) := I → Bool

inductive Test (I Y : Type) where
  | stop (y : Y)
  | ask (i : I) (next : Bool → Test I Y)

namespace Test

def run (x : Signs I) : Test I Y → Y
  | .stop y => y
  | .ask i k => run x (k (x i))

def path (x : Signs I) : Test I Y → List I
  | .stop _ => []
  | .ask i k => i :: path x (k (x i))

theorem agrees (t : Test I Y) (x z : Signs I)
    (h : ∀ i ∈ path x t, x i = z i) : run x t = run z t := by
  induction t with
  | stop => rfl
  | ask i k ih =>
    rw [path] at h
    rw [run,run,← h i List.mem_cons_self]
    exact ih _ (fun j hj => h j (List.mem_cons_of_mem _ hj))

def bind (k : Y → Test I Z) : Test I Y → Test I Z
  | .stop y => k y
  | .ask i f => .ask i fun b => bind k (f b)

theorem bind_laws (x : Signs I) (t : Test I Y) (k : Y → Test I Z) :
    run x (bind k t) = run x (k (run x t)) ∧
    path x (bind k t) = path x t ++ path x (k (run x t)) := by
  induction t with
  | stop => simp [bind,run,path]
  | ask i f ih => simp [bind,run,path,(ih (x i)).1,(ih (x i)).2]

/-- Replace each read in the second representation by a test on the first. -/
def translate (read : J → Test I Bool) : Test J Y → Test I Y
  | .stop y => .stop y
  | .ask j f => bind (fun b => translate read (f b)) (read j)

theorem simulate (read : J → Test I Bool) (t : Test J Y)
    (x : Signs I) (y : Signs J) (d : ℕ)
    (ok : ∀ j, run x (read j) = y j)
    (cost : ∀ j, (path x (read j)).length ≤ d) :
    run x (translate read t) = run y t ∧
    (path x (translate read t)).length ≤ d * (path y t).length := by
  induction t with
  | stop => simp [translate,run,path]
  | ask j f ih =>
    rw [translate,(bind_laws ..).1,(bind_laws ..).2,ok,run,path,
      List.length_append,List.length_cons,Nat.mul_succ]
    exact ⟨(ih _).1, by rw [Nat.add_comm]; exact Nat.add_le_add (ih _).2 (cost j)⟩

open ReasonRelationships ReasonAlgorithm

/-- The reduction to signs preserves both the report and the number of reads. -/
theorem restrict {n : ℕ} [NeZero n] {Q : Type} [Fintype Q]
    (qs : Q → Question n) (t : Tree Q Y) :
    ∃ (u : Signs (Fin n) → Space n) (p : Test (Fin n) Y),
      (∀ x, Valid (u x)) ∧
      (∀ x i, answer (individual i) (u x) = if x i then .lt else .gt) ∧
      ∀ x, run x p = Tree.run (fun q => answer (qs q) (u x)) t ∧
          (path x p).length = Tree.reads (fun q => answer (qs q) (u x)) t := by
  obtain ⟨u,valid,realize,h⟩ := one_sign qs
  choose i hi using h
  let a (x) (q) := answer (qs q) (u x)
  suffices ∃ p : Test (Fin n) Y, ∀ x, run x p = Tree.run (a x) t ∧
      (path x p).length = Tree.reads (a x) t by
    obtain ⟨p,hp⟩ := this
    exact ⟨u,p,valid,realize,hp⟩
  induction t with
  | stop y => exact ⟨.stop y,fun _ => ⟨rfl,rfl⟩⟩
  | ask q k ih =>
    choose p hp using ih
    refine ⟨.ask (i q) fun b => p (a (fun _ => b) q),fun x => ?_⟩
    have eq : a (fun _ => x (i q)) q = a x q := hi q _ _ rfl
    simp only [run,path,eq,Tree.run,Tree.reads,List.length_cons,
      (hp (a x q) x).1,(hp (a x q) x).2,and_self]

variable [Fintype I] [DecidableEq I]

/-- Changing any signs outside s does not affect membership in c. -/
def Depends (s : Finset I) (c : Finset (Signs I)) :=
  ∀ x ∈ c, ∀ z : Signs I, (∀ i ∈ s, z i = x i) → z ∈ c

theorem blocks (s : Finset I) (c : Finset (Signs I)) (h : Depends s c) :
    2 ^ (Fintype.card I - s.card) ∣ c.card := by
  let rest := ↥(sᶜ)
  let fixed := {x ∈ c | ∀ i ∉ s, x i = false}
  let clear (x : ↥c) : ↥fixed := ⟨fun i => if i ∈ s then x.val i else false,by
    apply Finset.mem_filter.mpr
    exact ⟨h _ x.property _ (fun i hi => by simp [hi]),
      fun i hi => by simp [hi]⟩⟩
  let join (a : rest → Bool) (x : ↥fixed) : ↥c :=
    ⟨fun i => if m : i ∈ s then x.val i else a ⟨i,Finset.mem_compl.mpr m⟩,by
      exact h _ (Finset.mem_filter.mp x.property).1 _ (fun i hi => by simp [hi])⟩
  let e : ↥c ≃ (rest → Bool) × ↥fixed := {
    toFun := fun x => (fun i => x.val i.val,clear x)
    invFun := fun p => join p.1 p.2
    left_inv := by
      intro x
      apply Subtype.ext
      funext i
      by_cases m : i ∈ s <;> simp [join,clear,m]
    right_inv := by
      rintro ⟨a,x⟩
      apply Prod.ext
      · funext i
        simp [join,Finset.mem_compl.mp i.property]
      apply Subtype.ext
      funext i
      by_cases m : i ∈ s
      · simp [join,clear,m]
      · simp [clear,m,(Finset.mem_filter.mp x.property).2 i m] }
  have eq := Fintype.card_congr e
  simp only [Fintype.card_coe,Fintype.card_prod,Fintype.card_fun,rest,
    Fintype.card_bool,Finset.card_compl] at eq
  exact ⟨fixed.card,eq⟩

variable [DecidableEq Y]

/-- A bounded adaptive test partitions the cube into blocks. The
induction allows repeated questions and unreachable branches. -/
private theorem divisible_on (t : Test I Y) (y : Y) (d : ℕ)
    (s : Finset I) (c : Finset (Signs I)) (hc : Depends s c)
    (limit : ∀ x ∈ c, s.card + (path x t).length ≤ d) :
    2 ^ (Fintype.card I - d) ∣ (c.filter (fun x => run x t = y)).card := by
  induction t generalizing c s with
  | stop z =>
    by_cases same : z = y
    · simp [run,same]
      by_cases e : c.Nonempty
      · obtain ⟨x,hx⟩ := e
        have le := limit x hx
        exact dvd_trans (pow_dvd_pow 2 (by omega : Fintype.card I - d ≤
          Fintype.card I - s.card)) (blocks s c hc)
      simp [Finset.not_nonempty_iff_eq_empty.mp e]
    simp [run,same]
  | ask i f ih =>
    let accept := c.filter (fun x => run x (.ask i f) = y)
    have branch (b : Bool) :
        2 ^ (Fintype.card I - d) ∣ (accept.filter (fun x => x i = b)).card := by
      let sub := c.filter (fun x => x i = b)
      have eq : accept.filter (fun x => x i = b) =
          sub.filter (fun x => run x (f b) = y) := by
        ext x
        unfold accept sub
        rw [Finset.mem_filter,Finset.mem_filter,Finset.mem_filter,Finset.mem_filter,run]
        by_cases a : x i = b <;> simp [a]
      rw [eq]
      apply ih b (insert i s) sub
      · intro x hx z agree
        obtain ⟨m,rfl'⟩ := Finset.mem_filter.mp hx
        exact Finset.mem_filter.mpr ⟨hc x m z (fun j hj => agree j (Finset.mem_insert_of_mem hj)),
          (agree i (Finset.mem_insert_self ..)).trans rfl'⟩
      intro x hx
      obtain ⟨m,rfl'⟩ := Finset.mem_filter.mp hx
      have le := limit x m
      rw [path,rfl',List.length_cons] at le
      have := Finset.card_insert_le i s
      omega
    have sum := dvd_add (branch true) (branch false)
    have eq := Finset.card_filter_add_card_filter_not (s := accept) (fun x => x i = true)
    simp only [Bool.not_eq_true] at eq
    rwa [eq] at sum

theorem divisible (t : Test I Y) (y : Y) (d : ℕ)
    (limit : ∀ x, (path x t).length ≤ d) :
    2 ^ (Fintype.card I - d) ∣ (Finset.univ.filter (fun x => run x t = y)).card :=
  divisible_on t y d ∅ Finset.univ (by simp [Depends]) (by simpa using limit)

end Test

/-- A divisible report count allows all the cases for that report to be
packed into whole blocks. The first d preferences then suffice. -/
theorem pack {X : Type} [Fintype X] [Fintype Y] [DecidableEq Y] (f : X → Y)
    (n d : ℕ) (hd : d ≤ n) (size : Fintype.card X = 2^n)
    (h : ∀ y, 2^(n-d) ∣ Fintype.card {x // f x = y}) :
    ∃ (code : X ≃ Signs (Fin d) × Signs (Fin (n-d))) (label : Signs (Fin d) → Y),
      ∀ x, label (code x).1 = f x := by
  let tail := Signs (Fin (n-d))
  let groups (y : Y) := Fin (Fintype.card {x // f x = y} / 2^(n-d))
  let front := Σ y, groups y
  let block (y : Y) : {x // f x = y} ≃ groups y × tail :=
    Fintype.equivOfCardEq (by
      rw [Fintype.card_prod]
      simp only [groups,tail,Signs,Fintype.card_fun,Fintype.card_bool,Fintype.card_fin]
      exact (Nat.div_mul_cancel (h y)).symm)
  let e : X ≃ front × tail := (Equiv.sigmaFiberEquiv f).symm.trans
    ((Equiv.sigmaCongrRight block).trans (Equiv.sigmaProdDistrib groups tail).symm)
  have eq : Fintype.card front = Fintype.card (Signs (Fin d)) := by
    have total := Fintype.card_congr e
    rw [Fintype.card_prod,size] at total
    simp only [tail,Signs,Fintype.card_fun,Fintype.card_bool,Fintype.card_fin] at total ⊢
    apply Nat.eq_of_mul_eq_mul_right (by positivity : 0 < 2^(n-d))
    rw [← total,← pow_add,Nat.add_sub_of_le hd]
  let a := Fintype.equivOfCardEq eq
  refine ⟨e.trans (Equiv.prodCongr a (Equiv.refl tail)),fun b => (a.symm b).1,fun x => ?_⟩
  change (a.symm (a (e x).1)).1 = f x
  rw [a.symm_apply_apply]
  rfl

section Parity
variable [Fintype I] [DecidableEq I]

def flip (x : Signs I) (i : I) : Signs I := Function.update x i (!x i)

def parity (x : Signs I) : Bool :=
  decide ((∑ i, (x i).toNat) % 2 = 1)

theorem sensitive (x : Signs I) (i : I) : parity (flip x i) ≠ parity x := by
  unfold parity
  rw [← Finset.sum_erase_add _ _ (Finset.mem_univ i),
    ← Finset.sum_erase_add _ (fun j => (x j).toNat) (Finset.mem_univ i)]
  have eq : ∑ j ∈ Finset.univ.erase i, (flip x i j).toNat =
      ∑ j ∈ Finset.univ.erase i, (x j).toNat :=
    Finset.sum_congr rfl (fun j hj => by simp [flip,(Finset.mem_erase.mp hj).1])
  rw [eq]
  cases h : x i <;> simp [flip,h] <;> omega

/-- Replace one sign by the parity of all signs. -/
def replace (i : I) (x : Signs I) := Function.update x i (parity x)

theorem involution (i : I) : Function.Involutive (replace i) := by
  intro x
  by_cases h : parity x = x i
  · have e : replace i x = x := by simp [replace,h]
    exact (congrArg (replace i) e).trans e
  have e : parity x = !x i := by cases a : parity x <;> cases b : x i <;> simp_all
  have r : replace i x = flip x i := by simp [replace,e,flip]
  have a : parity (flip x i) = x i := by
    have ne := sensitive x i
    rw [e] at ne
    cases b : x i <;> simp_all
  rw [r]
  unfold replace
  rw [a]
  simp [flip]

end Parity

namespace Test

variable [Fintype I] [DecidableEq I]

omit [Fintype I] in
private theorem unchanged {x : Signs I} {i j : I} (ne : j ≠ i) :
    flip x i j = x j := by simp [flip,ne]

theorem all_reads (t : Test I Bool) (ok : ∀ x, run x t = parity x) (x : Signs I) :
    Fintype.card I ≤ (path x t).length := by
  have sub : Finset.univ ⊆ (path x t).toFinset := by
    intro i _
    by_contra h
    have eq : run x t = run (flip x i) t := by
      apply agrees
      intro j hj
      exact (unchanged (by rintro rfl; exact h (List.mem_toFinset.mpr hj))).symm
    rw [ok,ok] at eq
    exact sensitive x i eq.symm
  exact (Finset.card_le_card sub).trans (List.toFinset_card_le _)

/-- At a terminal branch the converter either leaves each position
alone or writes a specified sign there. -/
abbrev Writes (I : Type) := I → Option Bool

def after (p : Test I (Writes I)) (x : Signs I) : Signs I :=
  fun i => (run x p i).getD (x i)

theorem must_read (p : Test I (Writes I)) (q : Test I Bool)
    (ok : ∀ x, run (after p x) q = parity x) (x : Signs I) (i : I)
    (miss : i ∉ path x p) :
    run x p i = none ∧ i ∈ path (after p x) q := by
  have eq : run x p = run (flip x i) p := by
    apply agrees
    intro j hj
    exact (unchanged (by rintro rfl; contradiction)).symm
  have witness : ∃ j ∈ path (after p x) q, after p x j ≠ after p (flip x i) j := by
    by_contra! h
    have bad := agrees q _ _ h
    rw [ok,ok] at bad
    exact sensitive x i bad.symm
  obtain ⟨j,hj,diff⟩ := witness
  unfold after at diff
  rw [← eq] at diff
  by_cases h : j = i
  · subst j
    refine ⟨?_,hj⟩
    cases r : run x p i with
    | none => rfl
    | some b => simp [r] at diff
  exact (diff (by rw [unchanged h])).elim

/-- The extra read and the changed sign occur on the same input.
No assumption of injectivity is needed for this lower bound. -/
theorem overlap (p : Test I (Writes I)) (q : Test I Bool)
    (ok : ∀ x, run (after p x) q = parity x)
    (wrong : ∃ x, run x q ≠ parity x) :
    ∃ x, (∃ i, after p x i ≠ x i) ∧
      Fintype.card I + 1 ≤ (path x p).length + (path (after p x) q).length := by
  obtain ⟨x,hx⟩ := wrong
  have changed : ∃ i ∈ path (after p x) q, after p x i ≠ x i := by
    by_contra! h
    exact hx ((agrees q _ _ h).symm.trans (ok x))
  obtain ⟨i,hi,ne⟩ := changed
  have hit : i ∈ path x p := by
    by_contra miss
    exact ne (by simp [after,(must_read p q ok x i miss).1])
  let a := (path x p).toFinset
  let b := (path (after p x) q).toFinset
  have cover : Finset.univ ⊆ a ∪ b := by
    intro j _
    by_cases hj : j ∈ path x p
    · exact Finset.mem_union_left _ (List.mem_toFinset.mpr hj)
    exact Finset.mem_union_right _ (List.mem_toFinset.mpr (must_read p q ok x j hj).2)
  have overlap : 1 ≤ (a ∩ b).card := Finset.card_pos.mpr
    ⟨i,Finset.mem_inter.mpr ⟨List.mem_toFinset.mpr hit,List.mem_toFinset.mpr hi⟩⟩
  refine ⟨x,⟨i,ne⟩,?_⟩
  calc
    _ ≤ (a ∪ b).card + (a ∩ b).card := Nat.add_le_add (Finset.card_le_card cover) overlap
    _ = a.card + b.card := Finset.card_union_add_card_inter ..
    _ ≤ _ := Nat.add_le_add (List.toFinset_card_le _) (List.toFinset_card_le _)

theorem tradeoff (p : Test I (Writes I)) (q : Test I Bool)
    (ok : ∀ x, run (after p x) q = parity x)
    (faster : ∀ x, (path x q).length < Fintype.card I) :
    ∃ x, (∃ i, after p x i ≠ x i) ∧
      Fintype.card I + 1 ≤ (path x p).length + (path (after p x) q).length := by
  apply overlap p q ok
  by_contra! correct
  exact (faster (fun _ => false)).not_ge (all_reads q correct _)

/-- One conversion, then m independent uses of a fixed reader. The
indicator charges one imposed decision whenever the final pattern differs. -/
theorem repeated [Nonempty I] (p : Test I (Writes I)) (q : Test I Bool)
    (ok : ∀ x, run (after p x) q = parity x) (m : ℕ) (hm : 1 ≤ m) :
    ∃ x, min (m * Fintype.card I) (Fintype.card I + 1 + m) ≤
      (path x p).length + (if after p x = x then 0 else 1) +
        m * (path (after p x) q).length := by
  by_cases h : ∀ x, run x q = parity x
  · let x : Signs I := fun _ => false
    exact ⟨x,(min_le_left _ _).trans ((Nat.mul_le_mul_left m
      (all_reads q h (after p x))).trans (Nat.le_add_left ..))⟩
  obtain ⟨x,⟨i,ne⟩,le⟩ := overlap p q ok (not_forall.mp h)
  have changed : after p x ≠ x := fun eq => ne (congrFun eq i)
  have one : 1 ≤ (path (after p x) q).length := by
    cases q with
    | ask => simp [path]
    | stop b =>
      have bad := sensitive x i
      rw [← ok,← ok x] at bad
      exact (bad rfl).elim
  refine ⟨x,(min_le_right _ _).trans ?_⟩
  rw [ite_eq_right changed]
  obtain ⟨k,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : m ≠ 0)
  rw [Nat.succ_mul]
  have := Nat.mul_le_mul_left k one
  omega

end Test
end ReasonRepresentation
