import ReasonAlgorithm.Actions
import ReasonAlgorithm.Necessity
import ReasonSpace.Consequences.Decisions.Ratios

/-! The first creation splits every successful run into a read-only
prefix and, if needed, a continuation. We bound that prefix at the
configuration on which the goal permits no creations. -/
noncomputable section
namespace ReasonAlgorithm
open ReasonSpace ReasonSpace.Paper
variable {n : ℕ}

def count (u : Space n) : ℕ := by
  classical
  exact (Finset.univ.filter (favors u)).card

theorem count_none (u : Space n) : count u = 0 ↔ ∀ i, ¬ favors u i := by
  classical
  simp [count,Finset.card_eq_zero,Finset.ext_iff]

theorem none_base : count (base n) = 0 := by
  simp [count_none,favors_iff,base,coord]

def answer (q : Question n) (u : Space n) : Ordering :=
  if q.gap u < 0 then .lt else if 0 < q.gap u then .gt else .eq

theorem weak (q : Question n) (u : Space n) (v : Valid u) :
    (system u v.1).r q.a q.b q.c ↔ q.gap u ≤ 0 := by
  rw [(represented u v.1).weak q.legal,Question.gap,sub_nonpos,dist_sq_le]

inductive Prefix (n : ℕ) where
  | stop
  | create
  | ask (q : Question n) (branch : Ordering → Prefix n)

def Prefix.creates : Prefix n → Space n → Bool
  | .stop, _ => false
  | .create, _ => true
  | .ask q f, u => (f (answer q u)).creates u

def Prefix.path : Prefix n → Space n → List (Question n)
  | .stop, _ | .create, _ => []
  | .ask q f, u => q :: (f (answer q u)).path u

theorem Prefix.same (p : Prefix n) (u : Space n)
    (h : ∀ q ∈ p.path (base n), q.gap u = q.gap (base n)) :
    p.creates u = p.creates (base n) := by
  induction p with
  | stop | create => rfl
  | ask q f ih =>
    rw [path] at h
    have e : answer q u = answer q (base n) := by
      unfold answer; rw [h q List.mem_cons_self]
    rw [creates,creates,e]
    exact ih _ (fun r m => h r (List.mem_cons_of_mem _ m))

theorem prefix_lower (p : Prefix n)
    (ok : ∀ u, Valid u → (p.creates u = false ↔ count u = 0)) :
    n ≤ (p.path (base n)).length := by
  refine necessary _ (fun u v e => (count_none u).mp ((ok u v).mp ?_))
  rw [p.same u e]
  exact (ok _ (valid_base n)).mpr none_base

def individual (i : Fin n) : Question n :=
  ⟨atom (some (some i)),atom none,atom (some none),ask_atoms (by simp) (by simp) (by simp)⟩

theorem one_test (i : Fin n) (u : Space n) :
    answer (individual i) u = .lt ↔ favors u i := by
  simp only [answer]
  split
  next g =>
    simp only [Question.gap,individual,mark_atom,draw,sub_neg,dist_sq_lt] at g
    exact iff_of_true rfl g
  next g =>
    simp only [Question.gap,individual,mark_atom,draw,sub_neg,dist_sq_lt] at g
    split <;> simp [favors,g]

/-- The successful instances of the actual elementary tests on the input family. -/
def outcomes (u : Space n) : List Bool :=
  (Finset.univ : Finset (Fin n)).toList.map (fun i => decide (answer (individual i) u = .lt))

theorem outcome_count (u : Space n) : (outcomes u).count true = count u := by
  classical
  let xs := (Finset.univ : Finset (Fin n)).toList
  let p := fun i : Fin n => decide (answer (individual i) u = .lt)
  have h (ys : List (Fin n)) : (ys.map p).count true = (ys.filter p).length := by
    induction ys with
    | nil => rfl
    | cons i ys ih => cases e : p i <;> simp [e,ih]
  rw [show outcomes u = xs.map p from rfl,h]
  have f : (xs.filter p).toFinset = Finset.univ.filter (favors u) := by
    ext i
    simp [xs,p,one_test]
  exact (List.toFinset_card_of_nodup (Finset.nodup_toList _ |>.filter p)).symm.trans
    (congrArg Finset.card f)

theorem sufficient (u : Space n) :
    Run.count .read (Run.family (outcomes u)) = n ∧
    Run.count .create (Run.family (outcomes u)) = count u ∧
    Run.peak (n+2) (Run.family (outcomes u)) = n+2+count u := by
  have len : (outcomes u).length = n := by simp [outcomes]
  simp [Run.peak,Run.count,Run.family_cost,len,outcome_count]

end ReasonAlgorithm
