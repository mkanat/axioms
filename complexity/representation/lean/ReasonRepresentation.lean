import ReasonAlgorithm.Description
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

/-! Certificates for a supplied representation and lower bounds on the
work needed to prepare it from an existing input. -/

namespace ReasonRepresentation.Optimality

open ReasonRepresentation ReasonRepresentation.Test

variable {I : Type} [Fintype I] [DecidableEq I]

abbrev Family (I : Type) := Finset (Signs I)

def box (s : Finset I) (x : Signs I) : Family I :=
  Finset.univ.filter fun z => ∀ i ∈ s, z i = x i

@[simp] theorem in_box (s : Finset I) (x z : Signs I) :
    z ∈ box s x ↔ ∀ i ∈ s, z i = x i := by simp [box]

theorem box_size (s : Finset I) (x : Signs I) :
    (box s x).card = 2 ^ (Fintype.card I - s.card) := by
  let e : ↥(box s x) ≃ (↥(sᶜ) → Bool) := {
    toFun := fun z i => z.val i.val
    invFun := fun a => ⟨fun i => if m : i ∈ s then x i else a ⟨i,Finset.mem_compl.mpr m⟩,
      (in_box ..).mpr (fun i hi => by simp [hi])⟩
    left_inv := by
      intro z
      apply Subtype.ext
      funext i
      by_cases h : i ∈ s
      · simp [h,(in_box ..).mp z.property i h]
      · simp [h]
    right_inv := by
      intro a
      funext i
      simp [Finset.mem_compl.mp i.property] }
  simpa only [Fintype.card_coe,Fintype.card_bool,Fintype.card_fun,Finset.card_compl] using Fintype.card_congr e

def Optimal (Y : Family I) (g : ℕ) :=
  ∃ (s : Finset I) (x : Signs I), s.card = g ∧ Y = box s x

/-- Every accepting path fixes a set of signs sufficient for acceptance. -/
theorem accepts (Y : Family I) (q : Test I Bool)
    (correct : ∀ x, run x q = true ↔ x ∈ Y) {x : Signs I} (hx : x ∈ Y) :
    box (path x q).toFinset x ⊆ Y := by
  intro z hz
  apply (correct z).mp
  have e := agrees q x z (fun i hi => ((in_box ..).mp hz i (List.mem_toFinset.mpr hi)).symm)
  exact e.symm.trans ((correct x).mpr hx)

/-- A single short positive certificate forces the entire positive class. -/
theorem rigidity {Y : Family I} {g : ℕ} (hg : g ≤ Fintype.card I)
    (size : Y.card = 2 ^ (Fintype.card I - g))
    {s : Finset I} {x : Signs I} (sub : box s x ⊆ Y) :
    g ≤ s.card ∧ (s.card ≤ g → Y = box s x) := by
  have le := Finset.card_le_card sub
  rw [box_size,size] at le
  have h : Fintype.card I - s.card ≤ Fintype.card I - g := by
    by_contra! lt
    exact (not_lt_of_ge le) (pow_lt_pow_right₀ (by decide : (1:ℕ) < 2) lt)
  refine ⟨by omega,fun small => ?_⟩
  exact (Finset.eq_of_subset_of_card_le sub (by rw [size,box_size,show s.card = g by omega])).symm

theorem reader_bound {Y : Family I} {g : ℕ} (hg : g ≤ Fintype.card I)
    (size : Y.card = 2 ^ (Fintype.card I - g))
    (q : Test I Bool) (correct : ∀ x, run x q = true ↔ x ∈ Y)
    {x : Signs I} (hx : x ∈ Y) :
    g ≤ (path x q).length ∧ ((path x q).length ≤ g → Optimal Y g) := by
  have r := rigidity hg size (accepts Y q correct hx)
  have h := List.toFinset_card_le (path x q)
  exact ⟨r.1.trans h,fun le => ⟨_,x,le_antisymm (h.trans le) r.1,r.2 (h.trans le)⟩⟩

/-- The upper bound uses the same fixed questions on all paths. -/
def matchAll (x : Signs I) : List I → Test I Bool
  | [] => .stop true
  | i :: l => .ask i fun b => if b = x i then matchAll x l else .stop false

omit [Fintype I] [DecidableEq I] in
theorem match_spec (x z : Signs I) (l : List I) :
    (run z (matchAll x l) = true ↔ ∀ i ∈ l, z i = x i) ∧
      (path z (matchAll x l)).length ≤ l.length := by
  induction l with
  | nil => simp [matchAll,run,path]
  | cons i l ih =>
    by_cases h : z i = x i
    · simpa [matchAll,run,path,h] using ih
    · simp [matchAll,run,path,h]

theorem optimal_iff {Y : Family I} {g : ℕ} (hg : g ≤ Fintype.card I)
    (size : Y.card = 2 ^ (Fintype.card I - g)) :
    Optimal Y g ↔ ∃ q : Test I Bool, (∀ z, run z q = true ↔ z ∈ Y) ∧
      ∀ z, (path z q).length ≤ g := by
  constructor
  · rintro ⟨s,x,rfl,rfl⟩
    refine ⟨matchAll x s.toList,fun z => ?_,fun z => ?_⟩
    · simpa using (match_spec x z s.toList).1
    · simpa using (match_spec x z s.toList).2
  rintro ⟨q,ok,hq⟩
  obtain ⟨z,hz⟩ := Finset.card_pos.mp (by rw [size]; positivity : 0 < Y.card)
  exact (reader_bound hg size q ok hz).2 (hq z)


/-- On an accepted source input every single flip makes a negative case.
Further, any g prescribed coordinates can be assigned arbitrarily while
keeping the case positive. -/
structure Source (good : Signs I → Prop) (g : ℕ) : Prop where
  positive : ∃ x, good x
  fragile : ∀ x, good x → ∀ i, ¬ good (flip x i)
  flexible : ∀ s : Finset I, s.card = g → ∀ a : Signs I,
    ∃ x, good x ∧ ∀ i ∈ s, x i = a i

def changed (p : Test I (Writes I)) (x : Signs I) :=
  Finset.univ.filter fun i => after p x i ≠ x i

variable {good : Signs I → Prop} {g : ℕ} {p : Test I (Writes I)} {Y : Family I}

/-- Any original position missed in preparation must remain in place
and belong to every positive certificate on that converted input. -/
theorem missed (src : Source good g) (ok : ∀ x, after p x ∈ Y ↔ good x)
    {x : Signs I} (hx : good x) {s : Finset I} (cert : box s (after p x) ⊆ Y)
    (i : I) (miss : i ∉ path x p) :
    i ∈ s ∧ after p x i = x i := by
  have eq : run x p = run (flip x i) p := by
    apply agrees
    intro j hj
    have ne : j ≠ i := by rintro rfl; contradiction
    simp [ReasonRepresentation.flip,ne]
  have diff : ∃ j ∈ s, after p (flip x i) j ≠ after p x j := by
    by_contra! h
    exact src.fragile x hx i ((ok _).mp (cert ((in_box ..).mpr h)))
  obtain ⟨j,hj,h⟩ := diff
  unfold after at h
  rw [← eq] at h
  by_cases ne : j = i
  · subst j
    refine ⟨hj,?_⟩
    cases r : run x p i with
    | none => simp [after,r]
    | some b => simp [r] at h
  simp [ReasonRepresentation.flip,ne] at h

theorem coverage (src : Source good g) (ok : ∀ x, after p x ∈ Y ↔ good x)
    {x : Signs I} (hx : good x) (q : Test I Bool)
    (correct : ∀ z, run z q = true ↔ z ∈ Y) :
    Fintype.card I ≤ (path x p).length + (path (after p x) q).length := by
  have cert := accepts Y q correct ((ok x).mpr hx)
  have sub : Finset.univ ⊆ (path x p).toFinset ∪ (path (after p x) q).toFinset := by
    intro i _
    by_cases h : i ∈ path x p
    · exact Finset.mem_union_left _ (List.mem_toFinset.mpr h)
    exact Finset.mem_union_right _ (missed src ok hx cert i h).1
  exact (Finset.card_le_card sub).trans ((Finset.card_union_le ..).trans
    (Nat.add_le_add (List.toFinset_card_le _) (List.toFinset_card_le _)))

/-- An execution-optimal arrangement forces a single positive input
requiring a read at every position and at least g separate writes. -/
theorem preparation (src : Source good g) (ok : ∀ x, after p x ∈ Y ↔ good x)
    (opt : Optimal Y g) :
    ∃ x, good x ∧ Fintype.card I ≤ (path x p).length ∧ g ≤ (changed p x).card := by
  obtain ⟨s,a,hs,rfl⟩ := opt
  obtain ⟨x,hx,diff⟩ := src.flexible s hs (fun i => !a i)
  have same := (in_box ..).mp ((ok x).mpr hx)
  have writes : s ⊆ changed p x := by
    intro i hi
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,by simp [same i hi,diff i hi]⟩
  have cert : box s (after p x) ⊆ box s a := by
    intro z hz
    exact (in_box ..).mpr fun i hi => ((in_box ..).mp hz i hi).trans (same i hi)
  have sub : Finset.univ ⊆ (path x p).toFinset := by
    intro i _
    by_contra h
    obtain ⟨m,e⟩ := missed src ok hx cert i (by simpa using h)
    exact (Finset.mem_filter.mp (writes m)).2 e
  exact ⟨x,hx,(Finset.card_le_card sub).trans (List.toFinset_card_le _),
    hs ▸ Finset.card_le_card writes⟩

/-- Optimizing over *all* representations, including slower readers.
There is a common input for the converter and the whole list of readers. -/
theorem repeated_lower (src : Source good g) (ok : ∀ x, after p x ∈ Y ↔ good x)
    (hg : g ≤ Fintype.card I) (size : Y.card = 2 ^ (Fintype.card I - g))
    (m : ℕ) (many : 2*g+1 ≤ m) (qs : Fin m → Test I Bool)
    (correct : ∀ j z, run z (qs j) = true ↔ z ∈ Y) :
    ∃ x, good x ∧ Fintype.card I + g + m*g ≤
      (path x p).length + (changed p x).card +
      ∑ j, (path (after p x) (qs j)).length := by
  by_cases o : Optimal Y g
  · obtain ⟨x,hx,r,w⟩ := preparation src ok o
    refine ⟨x,hx,Nat.add_le_add (Nat.add_le_add r w) ?_⟩
    simpa using (Finset.sum_le_sum (s := Finset.univ) fun j _ =>
      (reader_bound hg size (qs j) (correct j) ((ok x).mpr hx)).1)
  obtain ⟨x,hx⟩ := src.positive
  refine ⟨x,hx,?_⟩
  let cost (j : Fin m) := (path (after p x) (qs j)).length
  let i : Fin m := ⟨0,by omega⟩
  have hard (j : Fin m) : g+1 ≤ cost j := Nat.lt_of_not_ge fun le =>
    o ((reader_bound hg size (qs j) (correct j) ((ok x).mpr hx)).2 le)
  have sum : (m-1)*(g+1) ≤ ∑ j ∈ Finset.univ.erase i, cost j := by
    simpa using (Finset.sum_le_sum (s := Finset.univ.erase i) fun j _ => hard j)
  have paid : Fintype.card I ≤ (path x p).length + cost i :=
    coverage src ok hx (qs i) (correct i)
  rw [Nat.mul_add,Nat.mul_one,Nat.sub_mul,one_mul] at sum
  have eq := Finset.sum_erase_add Finset.univ cost (Finset.mem_univ i)
  change _ ≤ _ + ∑ j, cost j
  omega


namespace Groups

abbrev Positions (g d : ℕ) := Fin g × Fin d
variable {d : ℕ}

def oddRows (x : Signs (Positions g d)) : Prop :=
  ∀ i, parity (fun j => x (i,j)) = true

private theorem choose_row (x : Signs (Fin d)) (i : Fin d) :
    ∃ z : Signs (Fin d), parity z = true ∧ ∀ j, j ≠ i → z j = x j := by
  by_cases h : parity x = true
  · exact ⟨x,h,fun _ _ => rfl⟩
  refine ⟨ReasonRepresentation.flip x i,?_,fun j ne => by simp [ReasonRepresentation.flip,ne]⟩
  have := sensitive x i
  cases a : parity x <;> cases b : parity (ReasonRepresentation.flip x i) <;> simp_all

private theorem fill (gt : g < d) (s : Finset (Positions g d)) (hs : s.card ≤ g)
    (a : Signs (Positions g d)) :
    ∃ x, oddRows x ∧ ∀ i ∈ s, x i = a i := by
  have hole (i : Fin g) : ∃ j, (i,j) ∉ s := by
    by_contra! h
    have sub : ({i} : Finset (Fin g)) ×ˢ (Finset.univ : Finset (Fin d)) ⊆ s := by
      rintro ⟨k,j⟩ m
      have e : k = i := Finset.mem_singleton.mp (Finset.mem_product.mp m).1
      exact e.symm ▸ h j
    exact gt.not_ge (by simpa using (Finset.card_le_card sub).trans hs)
  choose k hk using hole
  choose row hr keep using fun i => choose_row (fun j => a (i,j)) (k i)
  refine ⟨fun p => row p.1 p.2,hr,?_⟩
  rintro ⟨i,j⟩ h
  exact keep i j (by rintro rfl; exact hk i h)

theorem source (gt : g < d) : Source (oddRows (g := g) (d := d)) g := by
  refine ⟨?_,?_,fun s hs a => fill gt s hs.le a⟩
  · obtain ⟨x,hx,_⟩ := fill gt ∅ (by simp) (fun _ => false)
    exact ⟨x,hx⟩
  rintro x hx ⟨i,j⟩ bad
  have e : (fun k => ReasonRepresentation.flip x (i,j) (i,k)) =
      ReasonRepresentation.flip (fun k => x (i,k)) j := by
    funext k
    by_cases a : k = j <;> simp [ReasonRepresentation.flip,a]
  have changed := bad i
  rw [e] at changed
  exact sensitive (fun k => x (i,k)) j (changed.trans (hx i).symm)

/-- Replace a designated sign in each row by the row's parity. -/
def encode (j : Fin d) (x : Signs (Positions g d)) : Signs (Positions g d) :=
  fun p => replace j (fun l => x (p.1,l)) p.2

theorem undo (j : Fin d) : Function.Involutive (encode (g := g) j) := by
  intro x
  funext p
  exact congrFun (involution j (fun l => x (p.1,l))) p.2

def column (g : ℕ) (j : Fin d) : Finset (Positions g d) := Finset.univ ×ˢ {j}

theorem read_column (j : Fin d) (x : Signs (Positions g d)) :
    encode j x ∈ box (column g j) (fun _ => true) ↔ oddRows x := by
  simp [in_box,column,oddRows,encode,replace]

theorem class_size (j : Fin d) [DecidablePred (oddRows (g := g) (d := d))] :
    (Finset.univ.filter (oddRows (g := g) (d := d))).card = 2^(g*d-g) := by
  have same : (Finset.univ.filter (oddRows (g := g) (d := d))).card =
      (box (column g j) (fun _ => true)).card := by
    apply Finset.card_bij' (fun x _ => encode j x) (fun y _ => encode j y)
    · exact fun x hx => (read_column j x).mpr (Finset.mem_filter.mp hx).2
    · intro y hy
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _,(read_column j _).mp (by rw [undo j]; exact hy)⟩
    · exact fun x _ => undo j x
    · exact fun y _ => undo j y
  rw [same,box_size]
  simp [column,Positions]

end Groups
end ReasonRepresentation.Optimality

namespace ReasonRepresentation.Prescription
open ReasonAlgorithm ReasonAlgorithm.Description

variable {P Q T X : Type}

/-- Valid competitors solve the whole task. Each test specifies its own
execution requirement. The two sides can use different budgets for it. -/
def Offers (decode : List Bool → Option P) (l : ℕ) (pass : P → T → Prop) (ts : List T) :=
  ∃ p, Fits decode l p ∧ ∀ t ∈ ts, pass p t

def Matches (A : List Bool → Option P) (B : List Bool → Option Q)
    (l m : ℕ) (a : P → T → Prop) (b : Q → T → Prop) :=
  ∀ p, Fits A l p → ∃ q, Fits B m q ∧ ∀ t, a p t → b q t

/-- One failed requirement per remaining candidate suffices. -/
private theorem cover (qs : List Q) (ok : T → Prop) (pass : Q → T → Prop)
    (h : ∀ ts : List T, ts.length ≤ qs.length → (∀ t ∈ ts, ok t) →
      ∃ q ∈ qs, ∀ t ∈ ts, pass q t) :
    ∃ q ∈ qs, ∀ t, ok t → pass q t := by
  classical
  induction qs with
  | nil => simpa using h [] le_rfl (by simp)
  | cons q qs ih =>
    by_cases good : ∀ t, ok t → pass q t
    · exact ⟨q,List.mem_cons_self,good⟩
    simp only [not_forall] at good
    obtain ⟨u,hu,bad⟩ := good
    suffices ∃ v ∈ qs, ∀ t, ok t → pass v t by
      obtain ⟨v,hv,all⟩ := this
      exact ⟨v,List.mem_cons_of_mem _ hv,all⟩
    apply ih
    intro ts le all
    obtain ⟨v,mem,valid⟩ := h (u::ts) (by simpa using le) (by simpa [hu] using all)
    rcases List.mem_cons.mp mem with rfl|tail
    · exact (bad (valid u List.mem_cons_self)).elim
    · exact ⟨v,tail,fun t ht => valid t (List.mem_cons_of_mem _ ht)⟩

theorem transfer (A : List Bool → Option P) (B : List Bool → Option Q)
    (l m : ℕ) (a : P → T → Prop) (b : Q → T → Prop) :
    Matches A B l m a b ↔
    ∀ ts : List T, ts.length < 2^(m+1) → Offers A l a ts → Offers B m b ts := by
  constructor
  · rintro sim ts _ ⟨p,hp,all⟩
    obtain ⟨q,hq,ok⟩ := sim p hp
    exact ⟨q,hq,fun t ht => ok t (all t ht)⟩
  · intro h p hp
    let qs := (listings m).filterMap B
    have mem (q : Q) : q ∈ qs ↔ Fits B m q := by
      simp [qs,List.mem_filterMap,Fits,listing_length]
    have limit : qs.length ≤ (listings m).length := List.length_filterMap_le B _
    obtain ⟨q,hq,ok⟩ := cover qs (a p) b (fun ts le all => by
      obtain ⟨v,hv,pass⟩ := h ts (by have := listing_count m; omega) ⟨p,hp,all⟩
      exact ⟨v,(mem v).mpr hv,pass⟩)
    exact ⟨q,(mem q).mp hq,ok⟩

/-- Joint action limits apply to every permitted run on the given input. -/
def joint (runs : P → X → Run → Prop) (change : (Action → ℕ) → Action → ℕ)
    (p : P) (t : X × (Action → ℕ)) :=
  (∃ h, runs p t.1 h) ∧ ∀ h, runs p t.1 h → Run.within (change t.2) h

def work (runs : P → X → Run → Prop) (change : ℕ → ℕ) (p : P) (t : X × ℕ) :=
  (∃ h, runs p t.1 h) ∧ ∀ h, runs p t.1 h → h.work ≤ change t.2

def attainable (A : List Bool → Option P) (l : ℕ) (size : X → ℕ)
    (runs : P → X → Run → Prop) (n w : ℕ) :=
  ∃ p, Fits A l p ∧ WorkThrough size runs (fun _ => w) p n

theorem work_bound {A : List Bool → Option P} {B : List Bool → Option Q}
    {r : P → X → Run → Prop} {s : Q → X → Run → Prop} {l m n w : ℕ}
    {size : X → ℕ} {g : ℕ → ℕ}
    (sim : Matches A B l m (work r id) (work s g))
    (ok : attainable A l size r n w) : attainable B m size s n (g w) := by
  obtain ⟨p,hp,bound⟩ := ok
  obtain ⟨q,hq,all⟩ := sim p hp
  exact ⟨q,hq,fun x hx => all (x,w) (bound x hx)⟩

theorem minimum_bound {A : List Bool → Option P} {B : List Bool → Option Q}
    {r : P → X → Run → Prop} {s : Q → X → Run → Prop} {l m n u v : ℕ}
    {size : X → ℕ} {g : ℕ → ℕ}
    (sim : Matches A B l m (work r id) (work s g))
    (hu : IsLeast {w | attainable A l size r n w} u)
    (hv : IsLeast {w | attainable B m size s n w} v) : v ≤ g u :=
  hv.2 (work_bound sim hu.1)

theorem length_bound {A : List Bool → Option P} {B : List Bool → Option Q}
    {r : P → X → Run → Prop} {s : Q → X → Run → Prop} {l m n w : ℕ}
    {size : X → ℕ} {g f : ℕ → ℕ}
    (sim : ∀ i, Matches A B i (f i) (work r id) (work s g))
    (hl : IsLeast {i | attainable A i size r n w} l)
    (hm : IsLeast {i | attainable B i size s n (g w)} m) : m ≤ f l :=
  hm.2 (work_bound (sim l) hl.1)

/-- Restriction to correct competitors is mathematical, with no procedure
for deciding correctness assumed. -/
def eligible (write : P → List Bool) (correct : P → Prop) (s : List Bool) : Option P := by
  classical
  exact if h : ∃ p, write p = s ∧ correct p then some h.choose else none

theorem fits_eligible {write : P → List Bool} (inj : Function.Injective write)
    (correct : P → Prop) (l : ℕ) (p : P) :
    Fits (eligible write correct) l p ↔ (write p).length ≤ l ∧ correct p := by
  classical
  constructor
  · rintro ⟨s,le,eq⟩
    unfold eligible at eq
    split at eq
    · rename_i h
      have e := Option.some.inj eq
      rw [← e,h.choose_spec.1]
      exact ⟨le,h.choose_spec.2⟩
    · contradiction
  · rintro ⟨le,ok⟩
    refine ⟨write p,le,?_⟩
    unfold eligible
    split
    · rename_i h
      exact congrArg some (inj h.choose_spec.1)
    · rename_i h
      exact (h ⟨p,rfl,ok⟩).elim

/-- A change of notation preserves every test of the expanded prescription. -/
theorem expansion_matches {src : P → List Bool} {dest : Q → List Bool}
    (i : Function.Injective src) (j : Function.Injective dest)
    (f : P → Q) (correct : Q → Prop) (pass : Q → T → Prop) {l m : ℕ}
    (le : ∀ p, (src p).length ≤ l → (dest (f p)).length ≤ m) :
    Matches (eligible src (correct ∘ f)) (eligible dest correct) l m
      (pass ∘ f) pass := by
  intro p hp
  obtain ⟨len,ok⟩ := (fits_eligible i _ _ _).mp hp
  exact ⟨f p,(fits_eligible j _ _ _).mpr ⟨le p len,ok⟩,fun _ h => h⟩

/-- The fixed writing convention can add a checked prefix. -/
def wrap (extra : ℕ → ℕ) (s : List Bool) :=
  List.replicate (extra s.length) true ++ false :: s

def lengthMap (extra : ℕ → ℕ) (l : ℕ) := extra l + 1 + l

theorem wrap_length (extra : ℕ → ℕ) (s : List Bool) :
    (wrap extra s).length = lengthMap extra s.length := by
  simp [wrap,lengthMap]; omega

theorem increasing {extra : ℕ → ℕ} (mon : Monotone extra) : StrictMono (lengthMap extra) := by
  intro i j lt
  have := mon lt.le
  unfold lengthMap
  omega

def strip : List Bool → List Bool
  | true::s => strip s
  | false::s => s
  | [] => []

theorem strip_wrap (extra : ℕ → ℕ) (s : List Bool) : strip (wrap extra s) = s := by
  unfold wrap
  generalize extra s.length = k
  induction k with
  | zero => rfl
  | succ k ih => simpa [List.replicate_succ,strip] using ih

def recode (extra : ℕ → ℕ) (A : List Bool → Option P) (t : List Bool) :=
  if wrap extra (strip t) = t then A (strip t) else none

theorem recode_iff {extra : ℕ → ℕ} (mon : Monotone extra)
    (A : List Bool → Option P) (l : ℕ) (p : P) :
    Fits (recode extra A) (lengthMap extra l) p ↔ Fits A l p := by
  constructor
  · rintro ⟨t,le,eq⟩
    unfold recode at eq
    split at eq
    · rename_i canonical
      exact ⟨strip t,(increasing mon).le_iff_le.mp (by rwa [← wrap_length,canonical]),eq⟩
    · contradiction
  · rintro ⟨s,le,eq⟩
    exact ⟨wrap extra s,by rw [wrap_length]; exact (increasing mon).monotone le,
      by simp [recode,strip_wrap,eq]⟩

theorem unchanged {extra : ℕ → ℕ} (mon : Monotone extra)
    (A : List Bool → Option P) (l : ℕ) (pass : P → T → Prop) (ts : List T) :
    Offers (recode extra A) (lengthMap extra l) pass ts ↔ Offers A l pass ts := by
  simp only [Offers,recode_iff mon]

/-- The shortest length for any fixed execution requirement changes exactly. -/
theorem shortest {extra : ℕ → ℕ} (mon : Monotone extra)
    {A : List Bool → Option P} {l : ℕ} {ok : P → Prop}
    (best : IsLeast {i | ∃ p, Fits A i p ∧ ok p} l) :
    IsLeast {i | ∃ p, Fits (recode extra A) i p ∧ ok p} (lengthMap extra l) := by
  constructor
  · obtain ⟨p,hp,pass⟩ := best.1
    exact ⟨p,(recode_iff mon A l p).mpr hp,pass⟩
  · rintro i ⟨p,⟨s,le,eq⟩,pass⟩
    unfold recode at eq
    split at eq
    · rename_i canonical
      have min : l ≤ (strip s).length := best.2 ⟨p,⟨strip s,le_rfl,eq⟩,pass⟩
      exact ((increasing mon).monotone min).trans (by rwa [← wrap_length,canonical])
    · contradiction

theorem beyond_affine (a b : ℕ) : ∃ j : ℕ, a*j+b < lengthMap (fun i => 2^i) j := by
  let k := 2*a+b+1
  have h : k*k ≤ 2^k*2^k := Nat.mul_le_mul Nat.lt_two_pow_self.le Nat.lt_two_pow_self.le
  refine ⟨k+k,?_⟩
  simp only [lengthMap,pow_add]
  unfold k at *
  nlinarith

namespace Sharp
abbrev Role := List Bool
abbrev Reader := Test Role (Option Role)

/-- Ask all listed individuals in order. Report the first who favors A. -/
def scan : List Role → Reader
  | [] => .stop none
  | i::is => .ask i fun b => Test.bind (fun y => .stop (if b then some i else y)) (scan is)

theorem scanned (is : List Role) (x : Signs Role) :
    Test.run x (scan is) = is.find? x ∧ Test.path x (scan is) = is := by
  induction is with
  | nil => exact ⟨rfl,rfl⟩
  | cons i is ih =>
    rw [scan,Test.run,Test.path,(Test.bind_laws ..).1,(Test.bind_laws ..).2,ih.1,ih.2]
    cases e : x i <;> simp [Test.run,Test.path,e]

def repeatAt (m : ℕ) (s : Role) : Reader :=
  Test.bind (fun y => if y = some s then .ask s fun _ => .stop y else .stop y)
    (scan (listings m))

theorem repeated (m : ℕ) (s : Role) (x : Signs Role) :
    Test.run x (repeatAt m s) = (listings m).find? x ∧
    (Test.path x (repeatAt m s)).length =
      (listings m).length + if (listings m).find? x = some s then 1 else 0 := by
  unfold repeatAt
  rw [(Test.bind_laws ..).1,(Test.bind_laws ..).2,(scanned ..).1,(scanned ..).2]
  split <;> simp [Test.run,Test.path]

def target (m : ℕ) (s : List Bool) : Option Reader :=
  some (if s.length ≤ m then repeatAt m s else scan (listings m))

def source (m : ℕ) : List Bool → Option Reader
  | [] => some (scan (listings m))
  | _::s => target m s

def passes (p : Reader) (t : Signs Role × ℕ) := (Test.path t.1 p).length ≤ t.2

theorem enough (m : ℕ) (ts : List (Signs Role × ℕ)) (few : ts.length < (listings m).length)
    (ok : Offers (source m) 0 passes ts) : Offers (target m) m passes ts := by
  obtain ⟨p,⟨s,le,eq⟩,all⟩ := ok
  have : s = [] := by simpa using le
  subst s
  simp only [source,Option.some.injEq] at eq
  subst p
  let hits := ts.filterMap fun t => (listings m).find? t.1
  have missing : ¬ listings m ⊆ hits := by
    intro sub
    exact few.not_ge (((distinct m).length_le_of_subset sub).trans (List.length_filterMap_le _ _))
  simp only [List.subset_def,not_forall] at missing
  obtain ⟨u,hu,miss⟩ := missing
  have short := (listing_length u m).mp hu
  refine ⟨repeatAt m u,⟨u,short,by simp [target,short]⟩,?_⟩
  intro t ht
  have no : (listings m).find? t.1 ≠ some u :=
    fun h => miss (List.mem_filterMap.mpr ⟨t,ht,h⟩)
  simpa [passes,(repeated m u t.1).2,no,(scanned (listings m) t.1).2] using all t ht

theorem sharp (m : ℕ) : ¬ Matches (source m) (target m) 0 m passes passes := by
  intro sim
  obtain ⟨q,⟨s,le,eq⟩,all⟩ := sim (scan (listings m)) ⟨[],le_rfl,rfl⟩
  simp only [target,ite_eq_left le,Option.some.injEq] at eq
  subst q
  let x : Signs Role := fun i => decide (i = s)
  have hit : (listings m).find? x = some s := by
    have mem := (listing_length s m).mpr le
    generalize listings m = is at mem ⊢
    induction is with
    | nil => contradiction
    | cons i is ih =>
      by_cases e : i = s
      · simp [e,x]
      · have h := ih (by simpa [Ne.symm e] using mem)
        simpa [List.find?_cons,x,e] using h
  have fail := all (x,(listings m).length) (by simp [passes,(scanned ..).2])
  simp [passes,(repeated ..).2,hit] at fail

/-- Either one more binary position or one extra read suffices. -/
theorem relax (m : ℕ) :
    Matches (source m) (target m) 0 (m+1) passes passes ∧
    Matches (source m) (target m) 0 0 passes (fun q t => passes q (t.1,t.2+1)) := by
  have direct (p : Reader) (hp : Fits (source m) 0 p) : scan (listings m) = p := by
    obtain ⟨s,le,eq⟩ := hp
    have : s = [] := by simpa using le
    subst s
    exact Option.some.inj eq
  constructor
  · intro p hp
    rw [← direct p hp]
    exact ⟨scan (listings m),⟨List.replicate (m+1) false,by simp,by simp [target]⟩,fun _ h => h⟩
  · intro p hp
    rw [← direct p hp]
    refine ⟨repeatAt m [],⟨[],le_rfl,by simp [target]⟩,?_⟩
    intro t h
    simp only [passes,(scanned ..).2,(repeated ..).2] at h ⊢
    split <;> omega

end Sharp
end ReasonRepresentation.Prescription

namespace ReasonRepresentation.Frontier
open ReasonAlgorithm ReasonAlgorithm.Description
variable {P V : Type} [PartialOrder V]

/-- A profile can record costs on many inputs at once. Ordering is by
improvement, with the better profile smaller. -/
def feasible (A : List Bool → Option P) (cost : P → V) : Set V :=
  {b | ∃ s p, A s = some p ∧ cost p ≤ b}

def best (S : Set V) := {b | Minimal (· ∈ S) b}

def generates (S U : Set V) := ∀ b, b ∈ S ↔ ∃ v ∈ U, v ≤ b

theorem unavoidable {S U : Set V} (gen : generates S U) : best S ⊆ U := by
  intro b hb
  obtain ⟨v,hv,le⟩ := (gen b).mp hb.1
  have eq := le.antisymm (hb.2 ((gen v).mpr ⟨v,hv,le_rfl⟩) le)
  exact eq ▸ hv

/-- If even one finite menu suffices, the minima themselves suffice,
including when profiles have infinitely many coordinates. -/
theorem reduce {S U : Set V} (fin : U.Finite) (gen : generates S U) :
    generates S (best S) := by
  intro b
  constructor
  · intro hb
    obtain ⟨v,hv,le⟩ := (gen b).mp hb
    obtain ⟨w,⟨hw,hb'⟩,min⟩ := (fin.inter_of_left (Set.Iic b)).exists_minimal ⟨v,hv,le⟩
    refine ⟨w,⟨(gen w).mpr ⟨w,hw,le_rfl⟩,?_⟩,hb'⟩
    intro x hx le
    obtain ⟨y,hy,yx⟩ := (gen x).mp hx
    exact (min ⟨hy,(yx.trans le).trans hb'⟩ (yx.trans le)).trans yx
  · rintro ⟨v,hv,le⟩
    obtain ⟨w,hw,wv⟩ := (gen v).mp hv.1
    exact (gen b).mpr ⟨w,hw,wv.trans le⟩

theorem finite_basis [WellQuasiOrderedLE V] (S : Set V) (up : IsUpperSet S) :
    (best S).Finite ∧ generates S (best S) := by
  refine ⟨WellQuasiOrderedLE.finite_of_isAntichain (setOfPred_minimal_antichain _),?_⟩
  intro b
  constructor
  · intro h
    obtain ⟨v,le,hv⟩ := exists_minimal_le_of_wellFoundedLT (· ∈ S) b h
    exact ⟨v,hv,le⟩
  · rintro ⟨v,hv,le⟩
    exact up le hv.1

def same (A B : List Bool → Option P) :=
  ∀ p, (∃ s, A s = some p) ↔ ∃ s, B s = some p

theorem invariant {A B : List Bool → Option P} (eq : same A B) (cost : P → V) :
    feasible A cost = feasible B cost := by
  ext b
  constructor
  · rintro ⟨s,p,h,le⟩
    obtain ⟨t,ht⟩ := (eq p).mp ⟨s,h⟩
    exact ⟨t,p,ht,le⟩
  · rintro ⟨s,p,h,le⟩
    obtain ⟨t,ht⟩ := (eq p).mpr ⟨s,h⟩
    exact ⟨t,p,ht,le⟩

def preserves (B : List Bool → Option P) (cost : P → V) (m : ℕ) :=
  ∀ b ∈ feasible B cost, ∃ p, Fits B m p ∧ cost p ≤ b

theorem required {B : List Bool → Option P} {cost : P → V} {m : ℕ}
    (ok : preserves B cost m) :
    (best (feasible B cost)).Finite ∧ generates (feasible B cost) (best (feasible B cost)) ∧
      (best (feasible B cost)).ncard < 2^(m+1) := by
  classical
  let l := ((listings m).filterMap B).map cost
  let U := (l.toFinset : Set V)
  have gen : generates (feasible B cost) U := by
    intro b
    constructor
    · intro h
      obtain ⟨p,⟨s,le,hs⟩,hb⟩ := ok b h
      exact ⟨cost p,List.mem_toFinset.mpr (List.mem_map.mpr
        ⟨p,List.mem_filterMap.mpr ⟨s,(listing_length _ _).mpr le,hs⟩,rfl⟩),hb⟩
    · rintro ⟨v,mem,le⟩
      obtain ⟨p,hp,rfl⟩ := List.mem_map.mp (List.mem_toFinset.mp mem)
      obtain ⟨s,_,eq⟩ := List.mem_filterMap.mp hp
      exact ⟨s,p,eq,le⟩
  have fin : U.Finite := Finset.finite_toSet _
  refine ⟨fin.subset (unavoidable gen),reduce fin gen,?_⟩
  have bound := Set.ncard_le_ncard (unavoidable gen) fin
  have cnt : U.ncard = l.toFinset.card := Set.ncard_coe_finset _
  have le : l.length ≤ (listings m).length := by
    unfold l
    rw [List.length_map]
    exact List.length_filterMap_le _ _
  have := l.toFinset_card_le
  have := listing_count m
  omega

/-- Give the short strings finite aliases for old prescriptions. All old
listings remain available after any prefix of exactly m+1 positions. -/
def abbreviate (A : List Bool → Option P) (m : ℕ) (table : List Bool → Option (List Bool))
    (s : List Bool) : Option P :=
  if s.length ≤ m then (table s).bind A else A (s.drop (m+1))

theorem same_alias (A : List Bool → Option P) (m : ℕ) (table : List Bool → Option (List Bool)) :
    same A (abbreviate A m table) := by
  intro p
  constructor
  · rintro ⟨s,h⟩
    refine ⟨List.replicate (m+1) false ++ s,?_⟩
    unfold abbreviate
    rw [List.drop_left' (by simp)]
    simp [h]; omega
  · rintro ⟨s,h⟩
    unfold abbreviate at h
    split at h
    · cases eq : table s with
      | none => simp [eq] at h
      | some t => exact ⟨t,by simpa [eq] using h⟩
    · exact ⟨_,h⟩

/-- One requirement on its own can be given any shortest length without
changing which procedures are available. -/
theorem one_budget {A : List Bool → Option P} {cost : P → V} {b : V}
    (ok : b ∈ feasible A cost) (j : ℕ) :
    ∃ B, same A B ∧ IsLeast {i | ∃ p, Fits B i p ∧ cost p ≤ b} j := by
  obtain ⟨s,p,hs,le⟩ := ok
  let table (u : List Bool) := if u.length = j then some s else none
  refine ⟨_,same_alias A j table,⟨p,⟨List.replicate j false,by simp,
    by simp [abbreviate,table,hs]⟩,le⟩,?_⟩
  rintro i ⟨q,⟨t,len,h⟩,_⟩
  by_contra! lt
  simp [abbreviate,table,show t.length ≤ j by omega,show t.length ≠ j by omega] at h

theorem capacity (A : List Bool → Option P) (cost : P → V) (m : ℕ) :
    (∃ B, same A B ∧ preserves B cost m) ↔
    (best (feasible A cost)).Finite ∧ generates (feasible A cost) (best (feasible A cost)) ∧
      (best (feasible A cost)).ncard < 2^(m+1) := by
  classical
  constructor
  · rintro ⟨B,eq,h⟩
    rw [invariant eq]
    exact required h
  · rintro ⟨fin,gen,num⟩
    let F := best (feasible A cost)
    let : Fintype F := fin.fintype
    let L := (listings m).toFinset
    have room : Fintype.card F ≤ Fintype.card L := by
      rw [← Nat.card_eq_fintype_card,Nat.card_coe_set_eq,Fintype.card_coe,
        List.toFinset_card_of_nodup (distinct m)]
      have := listing_count m
      unfold F
      omega
    obtain ⟨code⟩ := Function.Embedding.nonempty_of_card_le room
    let key (v : F) := (code v).val
    have inj : Function.Injective key := fun _ _ e => code.injective (Subtype.ext e)
    choose old p valid le using fun v : F => (show v.val ∈ feasible A cost from v.property.1)
    let table (s) := if h : ∃ v, key v = s then some (old h.choose) else none
    have lookup (v : F) : table (key v) = some (old v) := by
      unfold table
      split
      · rename_i h
        rw [inj h.choose_spec]
      · rename_i h
        exact (h ⟨v,rfl⟩).elim
    refine ⟨_,same_alias A m table,?_⟩
    intro b hb
    rw [← invariant (same_alias A m table)] at hb
    obtain ⟨v,hv,vb⟩ := (gen b).mp hb
    let i : F := ⟨v,hv⟩
    have len : (key i).length ≤ m :=
      (listing_length _ _).mp (List.mem_toFinset.mp (code i).property)
    exact ⟨p i,⟨key i,len,by simp [abbreviate,len,lookup,valid]⟩,(le i).trans vb⟩

theorem finite_capacity [WellQuasiOrderedLE V] (A : List Bool → Option P) (cost : P → V) (m : ℕ) :
    (∃ B, same A B ∧ preserves B cost m) ↔
      (best (feasible A cost)).ncard < 2^(m+1) := by
  have up : IsUpperSet (feasible A cost) := by
    rintro _ _ le ⟨s,p,hs,hp⟩
    exact ⟨s,p,hs,hp.trans le⟩
  rw [capacity]
  simp only [(finite_basis _ up).1,(finite_basis _ up).2,true_and]

/-- For arbitrary tests, smaller sets of failures are better. Passing
an entire set can include infinitely many simultaneous requirements. -/
theorem tests {T : Type} (A : List Bool → Option P) (pass : P → T → Prop) (ts : Set T) :
    tsᶜ ∈ feasible A (fun p => {t | ¬pass p t}) ↔
      ∃ s p, A s = some p ∧ ∀ t ∈ ts, pass p t := by
  classical
  constructor
  · rintro ⟨s,p,h,le⟩
    exact ⟨s,p,h,fun t ht => Classical.byContradiction fun no => le no ht⟩
  · rintro ⟨s,p,h,ok⟩
    exact ⟨s,p,h,fun t no ht => no (ok t ht)⟩

theorem determined {S U : Set V} (s : generates S (best S)) (u : generates U (best U)) :
    S = U ↔ best S = best U := by
  refine ⟨fun h => by rw [h],fun h => ?_⟩
  ext b
  rw [s b,u b,h]

/-- Infinitely many tests can leave no minimal failure set even though
the task has competitors. This is an example of profiles alone. -/
def tails : Set (Set ℕ) := {b | ∃ j : ℕ, Set.Ici j ⊆ b}

theorem no_minimum : tails.Nonempty ∧ best tails = ∅ := by
  refine ⟨⟨Set.univ,0,Set.subset_univ _⟩,Set.eq_empty_of_forall_notMem ?_⟩
  intro b hb
  obtain ⟨j,h⟩ := hb.1
  have sub : Set.Ici (j+1) ⊆ b := (Set.Ici_subset_Ici.mpr (by omega : j ≤ j+1)).trans h
  have back := hb.2 (show Set.Ici (j+1) ∈ tails from ⟨_,Set.Subset.rfl⟩) sub
  exact (Nat.not_succ_le_self j) (back (h (Set.self_mem_Ici)))

variable {X : Type}
abbrev Costs := WithTop ℕ × WithTop ℕ × WithTop ℕ

/-- Unbounded cost is allowed. A missing run cannot witness a finite budget. -/
def worst (runs : P → X → Run → Prop) (p : P) (a : Action) : WithTop ℕ := by
  classical
  exact if ∀ x, ∃ h, runs p x h then
    ⨆ x, ⨆ h, ⨆ (_ : runs p x h), (Run.count a h : WithTop ℕ)
  else ⊤

def actions (runs : P → X → Run → Prop) (p : P) : Costs :=
  (worst runs p .read, worst runs p .impose, worst runs p .create)

theorem action_limits (runs : P → X → Run → Prop) (p : P) (r f c : ℕ) :
    actions runs p ≤ (↑r,↑f,↑c) ↔
    (∀ x, ∃ h, runs p x h) ∧ ∀ x h, runs p x h →
      Run.count .read h ≤ r ∧ Run.count .impose h ≤ f ∧ Run.count .create h ≤ c := by
  classical
  by_cases all : ∀ x, ∃ h, runs p x h
  · have spec (a : Action) (b : ℕ) : worst runs p a ≤ ↑b ↔
        ∀ x h, runs p x h → Run.count a h ≤ b := by
      unfold worst
      rw [ite_eq_left all,iSup_le_iff]
      exact forall_congr' fun _ => iSup_le_iff.trans (forall_congr' fun _ =>
        iSup_le_iff.trans (forall_congr' fun _ => WithTop.coe_le_coe))
    rw [and_iff_right all]
    simp only [actions,Prod.mk_le_mk,spec,forall_and]
  · simp [actions,worst,all]

theorem action_capacity (A : List Bool → Option P) (runs : P → X → Run → Prop) (m : ℕ) :
    (∃ B, same A B ∧ preserves B (actions runs) m) ↔
      (best (feasible A (actions runs))).ncard < 2^(m+1) :=
  finite_capacity _ _ _

end ReasonRepresentation.Frontier
