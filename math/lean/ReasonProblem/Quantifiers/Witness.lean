import ReasonProblem.Quantifiers.Recoding
import ReasonProblem.Higher.Capacity

/-! One possible sequence can carry a witness for each of countably
many claims. All choices made here belong to the proof. -/
namespace ReasonProblem.Quantifiers
open Possibility

def Witness (P : Replies → Prop) :=
  ∃ O : ℕ → Replies → Prop, (∀ i, Open (O i)) ∧
    ∀ x, P x ↔ ∃ y, ∀ i, O i (Higher.join x y)

theorem Open.witness {P : Replies → Prop} (h : Open P) : Witness P :=
  ⟨fun _ p => P (left p),fun _ => h.pull fst,fun x =>
    ⟨fun t => ⟨x,fun _ => by simpa using t⟩,fun ⟨_,e⟩ => by simpa using e 0⟩⟩

def row (n : ℕ) (w : Replies) : Replies := fun i => w (Nat.pair n i)

theorem rows (n : ℕ) : Continuous (row n) := Continuous.copy _

@[simp] theorem unrow (f : ℕ → Replies) (n : ℕ) : row n (Higher.flatten f) = f n :=
  funext (Higher.unpack f n)

theorem Witness.every {P : ℕ → Replies → Prop} (h : ∀ i, Witness (P i)) :
    Witness (fun x => ∀ i, P i x) := by
  unfold Witness at h
  choose O e g using h
  let test (k : ℕ) (p : Replies) :=
    O (Nat.unpair k).1 (Nat.unpair k).2
      (Higher.join (left p) (row (Nat.unpair k).1 (right p)))
  refine ⟨test,fun _ => (e _ _).pull (fst.pair ((rows _).comp snd)),fun x => ?_⟩
  constructor
  · intro a
    choose y k using fun i => (g i x).mp (a i)
    exact ⟨Higher.flatten y,fun n => by simpa [test] using k (Nat.unpair n).1 (Nat.unpair n).2⟩
  rintro ⟨z,r⟩ i
  exact (g i x).mpr ⟨row i z,fun j => by simpa [test] using r (Nat.pair i j)⟩

def tag (n : ℕ) : Replies := fun i => decide (i = n)
def Mark (n : ℕ) (p : Replies) := Prefix p (tag n) (n+1)

theorem check_mark (n : ℕ) : Open (Mark n) :=
  fun _ h => ⟨n+1,fun _ e => link (reverse e) h⟩

theorem exclusive {n m : ℕ} {p : Replies} (h : Mark n p) (g : Mark m p) : n = m := by
  rcases lt_trichotomy n m with u|e|u
  · have k := (h n (by omega)).symm.trans (g n (by omega))
    simp [tag,u.ne] at k
  · exact e
  have k := (h m (by omega)).symm.trans (g m (by omega))
  simp [tag,u.ne] at k

theorem Witness.any {P : ℕ → Replies → Prop} (h : ∀ i, Witness (P i)) :
    Witness (fun x => ∃ i, P i x) := by
  unfold Witness at h
  choose O e g using h
  let test (k : ℕ) (p : Replies) :=
    ∃ n, Mark n (left (right p)) ∧ O n k (Higher.join (left p) (right (right p)))
  refine ⟨test,fun k => Open.any fun n => ((check_mark n).pull (fst.comp snd)).both
    ((e n k).pull (fst.pair (snd.comp snd))),fun x => ?_⟩
  constructor
  · rintro ⟨i,a⟩
    obtain ⟨w,t⟩ := (g i x).mp a
    refine ⟨Higher.join (tag i) w,fun j => ⟨i,?_,?_⟩⟩
    · simp only [take_right,take_left]
      exact fun _ _ => rfl
    simpa using t j
  rintro ⟨w,t⟩
  obtain ⟨i,k,_⟩ := t 0
  refine ⟨i,(g i x).mpr ⟨right w,fun j => ?_⟩⟩
  obtain ⟨n,l,r⟩ := t j
  cases exclusive k l
  simpa using r

end ReasonProblem.Quantifiers
