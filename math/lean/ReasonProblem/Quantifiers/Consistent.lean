import ReasonProblem.Quantifiers.Separate

/-! If two projections cannot be separated, choose longer and
longer initial parts for the input and each of the two witnesses.
The resulting sequences agree on their input. -/
namespace ReasonProblem.Quantifiers.Separation
open Possibility
variable {O V : ℕ → Replies → Prop} {a b : ℕ → Part}

def fill (p : Part) (i : ℕ) := if h : i < p.1 then p.2 ⟨i,h⟩ else false

theorem filled (p : Part) : fits p (fill p) := by
  intro i
  simp [fill]

theorem growth (h : ∀ n, Longer (a n) (a (n+1))) (i : ℕ) : i ≤ (a i).1 := by
  induction i with
  | zero => exact Nat.zero_le _
  | succ n ih => exact Nat.succ_le_of_lt (lt_of_le_of_lt ih (h n).1)

theorem prev (h : ∀ n, Longer (a n) (a (n+1))) {i j : ℕ} (e : i ≤ j) :
    ∀ x, fits (a j) x → fits (a i) x := by
  induction j,e using Nat.le_induction with
  | base => exact fun _ t => t
  | succ n _ ih => exact fun x t => ih x ((h n).2 x t)

theorem limit (h : ∀ n, Longer (a n) (a (n+1))) : ∃ x, ∀ n, fits (a n) x := by
  refine ⟨fun i => fill (a (i+1)) i,fun n j => ?_⟩
  let u := a (n+j.val+1)
  have p := prev h (show n ≤ n+j.val+1 by omega) _ (filled u)
  have q := prev h (show j.val+1 ≤ n+j.val+1 by omega) _ (filled u)
  exact (p j).trans (common q (filled _) j.val (growth h _))

theorem agree (ha : ∀ n, Longer (a n) (a (n+1))) (hb : ∀ n, Longer (b n) (b (n+1)))
    (t : ∀ n, ¬Apart (From O (a n)) (From V (b n))) {x y : Replies}
    (p : ∀ n, fits (a n) x) (q : ∀ n, fits (b n) y) : left x = left y := by
  funext j
  obtain ⟨m,k⟩ := fst x (j+1)
  obtain ⟨n,g⟩ := fst y (j+1)
  let i := max m n
  have u := (le_max_left m n).trans (growth ha i)
  have v := (le_max_right m n).trans (growth hb i)
  by_contra e
  apply t i
  refine ⟨_,seen (Open.bit j (left x j)),?_,?_⟩
  · rintro _ ⟨z,f,rfl,_⟩
    exact (k z (cut (common (p i) f) u) j (by omega)).symm
  rintro _ ⟨z,f,rfl,_⟩ eq
  exact e ((g z (cut (common (q i) f) v) j (by omega)).trans eq).symm

structure Pair (O V : ℕ → Replies → Prop) where
  a : Part
  b : Part
  close : ¬Apart (From O a) (From V b)

def Step (i : ℕ) (x y : Pair O V) :=
  Longer x.a y.a ∧ Longer x.b y.b ∧ Forces y.a (O i) ∧ Forces y.b (V i)

theorem continue_pair (o : ∀ i, Open (O i)) (v : ∀ i, Open (V i))
    (i : ℕ) (x : Pair O V) : ∃ y, Step i x y := by
  obtain ⟨a,h,g,u⟩ := next o i _ x.close
  obtain ⟨b,k,f,t⟩ := next v i _ (flip u)
  exact ⟨⟨a,b,flip t⟩,h,k,g,f⟩

theorem simultaneous (o : ∀ i, Open (O i)) (v : ∀ i, Open (V i)) (z : Pair O V) :
    ∃ x y, left x = left y ∧ (∀ i, O i x) ∧ (∀ i, V i y) := by
  choose follow e using continue_pair o v
  let p := Nat.rec (motive := fun _ => Pair O V) z follow
  have s (i : ℕ) : Step i (p i) (p (i+1)) := e i (p i)
  have ha (i : ℕ) := (s i).1
  have hb (i : ℕ) := (s i).2.1
  obtain ⟨x,h⟩ := limit ha
  obtain ⟨y,k⟩ := limit hb
  exact ⟨x,y,agree ha hb (fun n => (p n).close) h k,fun i => (s i).2.2.1 x (h (i+1)),
    fun i => (s i).2.2.2 y (k (i+1))⟩

end ReasonProblem.Quantifiers.Separation
