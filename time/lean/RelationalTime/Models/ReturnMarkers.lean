import RelationalTime.Models.Clock
import RelationalTime.Models.FiniteReadings

/-! The Observer can find the end of the ruler from any presentation of the
current labels. Neither their indices nor the order of presentation is used. -/

noncomputable section
namespace RelationalTime.Clock
open ReasonSpace.Paper
open scoped Classical

theorem scan_spec {I : Type} [Fintype I] {p : I → ℝ} {s : Laws I}
    (r : RepresentsAll p s) (c : I) (xs : List I) :
    (farthest s.answers c xs = c ∨ farthest s.answers c xs ∈ xs) ∧
    ∀ x ∈ xs, dist (p c) (p x) ≤ dist (p c) (p (farthest s.answers c xs)) := by
  induction xs with
  | nil => simp [farthest]
  | cons x xs ih =>
    let y := farthest s.answers c xs
    let z := farthest s.answers c (x :: xs)
    have choice : (z = y ∧ dist (p c) (p x) ≤ dist (p c) (p y)) ∨
        (z = x ∧ dist (p c) (p y) ≤ dist (p c) (p x)) := by
      dsimp only [z]
      rw [farthest]
      rw [show farthest s.answers c xs = y from rfl]
      by_cases e : x = c ∨ x = y
      · left
        rw [ite_eq_left e]
        rcases e with rfl|e <;> simp_all [dist_nonneg]
      rw [ite_eq_right e]
      obtain ⟨xc,xy⟩ := not_or.mp e
      by_cases yc : y = c
      · right
        simp [yc,dist_nonneg]
      have cmp := r.favors (ask_atoms (Ne.symm yc) (Ne.symm xc) (Ne.symm xy))
      simp only [Laws.favors,mark_atom] at cmp
      simp only [ite_eq_right yc,Laws.answers,weights_point,cmp]
      split
      · exact .inr ⟨rfl, by linarith⟩
      · exact .inl ⟨rfl, le_of_not_gt (by assumption)⟩
    change (z = c ∨ z ∈ x :: xs) ∧ ∀ t ∈ x :: xs, dist (p c) (p t) ≤ dist (p c) (p z)
    rcases choice with ⟨e,h⟩|⟨e,h⟩
    · rw [e]
      exact ⟨ih.1.imp_right (List.mem_cons_of_mem _),fun t ht =>
        (List.mem_cons.mp ht).elim (fun eq => eq.symm ▸ h) (ih.2 t)⟩
    rw [e]
    exact ⟨.inr (by simp),fun t ht =>
      (List.mem_cons.mp ht).elim (fun eq => by rw [eq]) (fun mem => (ih.2 t mem).trans h)⟩

namespace Stage
variable {n : ℕ} (s : Stage n)

theorem distance (f i) : dist (s.draw f s.c) (s.draw f (s.row i)) = 6 * (i.val : ℝ) := by
  rw [s.origin,s.atRow,Real.dist_eq,zero_sub,abs_neg,abs_of_nonneg (by positivity)]

theorem scan (f) (xs : List s.Label) (i : Fin (n+2)) (target : s.row i ∈ xs)
    (bound : ∀ x ∈ xs, ∃ j ≤ i, x = s.row j) :
    farthest (s.answers f) s.c xs = s.row i := by
  obtain ⟨mem,maximal⟩ := scan_spec (s.represents f) s.c xs
  obtain ⟨j,le,e⟩ : ∃ j ≤ i, farthest (s.answers f) s.c xs = s.row j :=
    mem.elim (fun h => ⟨0,Fin.zero_le _,h⟩) (bound _)
  have h := maximal _ target
  change _ ≤ dist _ (s.draw f (farthest (s.answers f) s.c xs)) at h
  rw [e,s.distance,s.distance] at h
  have ij : i.val ≤ j.val := by exact_mod_cast (le_of_mul_le_mul_left h (by norm_num : (0:ℝ) < 6))
  exact e.trans (congrArg s.row (le_antisymm le ij))

theorem reader (f) (xs : List s.Label) (all : ∀ x, x ∈ xs) :
    lastTwo (s.answers f) s.c s.hand xs = (s.prev,s.tip) := by
  let fixed := xs.filter (· ≠ s.hand)
  have mem (i) : s.row i ∈ fixed := by simp [fixed,all,(s.offRow i).symm]
  have row (x) (hx : x ∈ fixed) : ∃ i, x = s.row i :=
    (s.covers x).resolve_left (of_decide_eq_true (List.mem_filter.mp hx).2)
  have tip : farthest (s.answers f) s.c fixed = s.tip := by
    apply s.scan f fixed _ (mem _)
    intro x hx
    obtain ⟨i,e⟩ := row x hx
    exact ⟨i,Fin.le_last _,e⟩
  unfold lastTwo
  dsimp only
  rw [tip]
  congr 1
  apply s.scan
  · have ne : s.prev ≠ s.tip := s.row_inj.ne (by simp)
    exact List.mem_filter.mpr ⟨mem _,decide_eq_true ne⟩
  intro x hx
  obtain ⟨h,k⟩ := List.mem_filter.mp hx
  obtain ⟨i,rfl⟩ := row x h
  have ne : i ≠ Fin.last (n+1) := mt (congrArg s.row) (of_decide_eq_true k)
  have lt := (Fin.le_last i).lt_of_ne ne
  simp only [Fin.lt_def,Fin.val_last] at lt
  exact ⟨i,Nat.le_of_lt_succ lt,rfl⟩

theorem rule (f g) (xs : List s.Label) (all : ∀ x, x ∈ xs) :
    request (s.answers f) (s.answers g) s.c s.hand s.a xs =
      if f = .away ∧ g = .home then some (s.prev,s.tip) else none := by
  simp only [request,s.entry,s.reader g xs all]

/-- The request made at the actual return is satisfied by a one-label
extension with all old answers preserved. -/
theorem tick (xs : List s.Label) (all : ∀ x, x ∈ xs) :
    ∃ ends, request (s.answers .away) (s.answers .home) s.c s.hand s.a xs = some ends ∧
      Extends (s.laws .home) (s.extend.laws .home) ∧ place (s.extend.answers .home) ends :=
  ⟨_,by simp [s.rule _ _ xs all],s.preserves _,s.placed⟩

def markAt (i : Fin (n+1)) := s.row i.succ

theorem order (f) {i j : Fin (n+1)} (ne : i ≠ j) :
    (s.laws f).favors (atom s.c) (atom (s.markAt i)) (atom (s.markAt j)) ↔ i < j := by
  have e (k : Fin (n+1)) : s.c ≠ s.markAt k := s.row_inj.ne (Ne.symm (Fin.succ_ne_zero _))
  have ij : s.markAt i ≠ s.markAt j := s.row_inj.ne (by simpa using ne)
  rw [(s.represents f).favors (ask_atoms (e i) (e j) ij)]
  simp only [mark_atom,markAt,distance]
  simp

theorem gap (f) {i j : Fin (n+1)} (ij : i ≤ j) :
    dist (s.draw f (s.markAt i)) (s.draw f (s.markAt j)) = 6 * ((j.val - i.val : ℕ) : ℝ) := by
  have le : (i.val : ℝ) ≤ j.val := by exact_mod_cast ij
  simp only [markAt,atRow,Fin.val_succ,Real.dist_eq,Nat.cast_sub ij]
  push_cast
  rw [abs_of_nonpos (by linarith)]
  ring

theorem duration (f) {i j k l : Fin (n+1)} (ij : i ≤ j) (kl : k ≤ l) :
    dist (s.draw f (s.markAt i)) (s.draw f (s.markAt j)) ≤
      dist (s.draw f (s.markAt k)) (s.draw f (s.markAt l)) ↔
    j.val - i.val ≤ l.val - k.val := by
  rw [s.gap f ij, s.gap f kl, mul_le_mul_iff_right₀ (by norm_num : (0:ℝ) < 6)]
  exact Nat.cast_le

/-- The duration test expressed solely in the order derived from the answers.
This also covers shared endpoints and intervals of length zero. -/
theorem compare_intervals (f) {i j k l : Fin (n+1)} (ij : i ≤ j) (kl : k ≤ l) :
    gapLE (s.answers f) (s.markAt i) (s.markAt j) (s.markAt k) (s.markAt l) ↔
    j.val - i.val ≤ l.val - k.val :=
  (gapLE_iff (s.injective f) (s.represents f).answers ..).trans (s.duration f ij kl)

theorem disjoint_duration (f) {i j k l : Fin (n+1)} (ij : i < j) (kl : k < l)
    (ik : i ≠ k) (il : i ≠ l) (jl : j ≠ l) :
    (s.laws f).r (two (s.markAt i) (s.markAt k)) (two (s.markAt j) (s.markAt k))
      (two (s.markAt i) (s.markAt l)) ↔ j.val - i.val ≤ l.val - k.val := by
  have inj : Function.Injective s.markAt := s.row_inj.comp (Fin.succ_injective _)
  rw [(s.represents f).disjoint (inj.ne ij.ne) (inj.ne ik) (inj.ne il)
    (inj.ne jl) (inj.ne kl.ne),s.duration f ij.le kl.le]

/-- The selected tip becomes the predecessor and the new label becomes
the tip. The same two anchors still identify the hand's stops. -/
theorem next_ends :
    s.extend.prev = some s.tip ∧ s.extend.tip = none ∧
    s.extend.c = some s.c ∧ s.extend.a = some s.a :=
  ⟨s.retains _, s.added, s.retains 0, s.retains 1⟩

end Stage

/-- Each link in the family of finite histories is exactly the requested
creation. Arbitrarily many returns use the very same rule. -/
theorem cycle_spec (n : ℕ) (xs : List (after n).Label) (all : ∀ x, x ∈ xs) :
    let s := after n
    request (s.answers .home) (s.answers .away) s.c s.hand s.a xs = none ∧
    ∃ ends, request (s.answers .away) (s.answers .home) s.c s.hand s.a xs = some ends ∧
      Extends (s.laws .home) ((after (n+1)).laws .home) ∧
      place ((after (n+1)).answers .home) ends := by
  dsimp only
  exact ⟨by simp [(after n).rule _ _ xs all], (after n).tick xs all⟩

theorem present_iff (pick : ∀ n : ℕ, Fin (n+1)) :
    (∀ n, (pick n).val < (pick (n+1)).val) ↔ ∀ n, pick n = Fin.last n := by
  constructor
  · intro advance n
    induction n with
    | zero => apply Fin.ext; omega
    | succ n ih =>
      have h := advance n
      rw [ih] at h
      simp only [Fin.ext_iff,Fin.val_last] at h ⊢
      omega
  intro latest n
  simp [latest]

end RelationalTime.Clock
