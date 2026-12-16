import ReasonProblem.Rules.Limit
import ReasonProblem.Finite.Uniform

/-! Exact finite range and maximization for each written binary reader,
uniformly in an additional numeral parameter. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity CollectionOrderSyntax Selection Instructions Script Observe
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def row (a i : Count) := number (member i a)
def initialRow (n : Count) (f : Count → Count) := select n (fun i => agrees (f i) one)

theorem binary_row (a : Count) : Binary (row a) := fun _ => number_bit _

theorem initialRow_agrees (n : Count) {f : Count → Count} (h : Binary f) :
    Agree n f (row (initialRow n f)) := by
  intro i k
  unfold row initialRow
  rw [at_position _ k]
  rcases alternative (h i) with e|e
  · rw [e]
    cases w : agrees zero one
    · rfl
    exact (no_zero _ ((agrees_iff _ _).mp w).symm).elim
  exact e.trans ((number_eq _).mpr ((agrees_iff _ _).mpr e)).symm

theorem initialRow_le (n : Count) (f : Count → Count) : initialRow n f ≤ₙ indices n :=
  subset_le _ _ ((subset_iff _ _).mpr fun _ k =>
    (selected _ _ _).mpr ⟨((selected _ _ _).mp k).1,rfl⟩)

def rowWriting : Code .num Stream :=
  .keep (numeral (inspect (last .num .num) (previous .num .num))).code

theorem row_at (a i : Count) : eval rowWriting a i = row a i :=
  (numeral (inspect (last .num .num) (previous .num .num))).ok (a,i)

def rowCode (a : Count) : Code .num .num :=
  .fill (.thenDo (.atValue a) rowWriting) .use

theorem rowCode_at (a i : Count) : eval (rowCode a) i = row a i := by
  change eval rowWriting (eval (s := .num) (.atValue a) i) i = _
  erw [Code.literal]
  exact row_at a i

theorem rowCode_binary (a : Count) : Binary (eval (rowCode a)) := by
  intro i
  rw [rowCode_at]
  exact binary_row a i

theorem ext (p : Task) (n : Count) {f g : Count → Count}
    (h : ∀ i, f i = g i) : atInput p n f = atInput p n g :=
  depends p n f g (fun i _ => h i)

def lastRow (p : Task) (n : Count) := indices (eval (modulus p) n)
def sample (p : Task) (n a : Count) := atInput p n (row a)

theorem represents (p : Task) (n : Count) {f : Count → Count} (h : Binary f) :
    ∃ a, a ≤ₙ lastRow p n ∧ atInput p n f = sample p n a :=
  ⟨_,initialRow_le _ _,uniform p n h (initialRow_agrees _ h)⟩

def listEnd (p : Task) : Makes .num (lastRow p) :=
  allIndices (written (modulus p))

def evaluate (p : Task) : Supplied .num (sample p) := by
  refine ⟨.thenDo (.pair .left (.thenDo .right rowWriting)) p,?_⟩
  intro x
  exact ext p x.1 (f := eval rowWriting x.2) (g := row x.2) (row_at x.2)

def range (p : Task) (n : Count) :=
  image (indices (next (lastRow p n))) (sample p n)

def values (p : Task) : Makes .num (range p) :=
  mapValues (s := .num) (f := sample p) (allIndices (more (listEnd p))) (evaluate p)

theorem range_iff (p : Task) (n y : Count) :
    member y (range p n) = true ↔ ∃ f, Binary f ∧ y = atInput p n f := by
  apply (in_image _ _ _).trans
  constructor
  · exact fun ⟨a,_,h⟩ => ⟨_,binary_row a,h⟩
  rintro ⟨f,h,rfl⟩
  obtain ⟨a,k,e⟩ := represents p n h
  exact ⟨a,(selected _ _ _).mpr ⟨lt_next.mpr k,rfl⟩,e⟩

theorem written_range (p : Task) (n y : Count) :
    member y (content (run (values p).code (.num n)).1) = true ↔
      ∃ c : Code .num .num, Binary (eval c) ∧ y = atInput p n (eval c) := by
  rw [Script.answer,(values p).ok]
  apply (range_iff p n y).trans
  constructor
  · rintro ⟨f,h,rfl⟩
    obtain ⟨a,_,e⟩ := represents p n h
    exact ⟨rowCode a,rowCode_binary _,e.trans (ext p n (fun i => (rowCode_at _ i).symm))⟩
  exact fun ⟨_,h,e⟩ => ⟨_,h,e⟩

def better (f : Count → Count) (i j : Count) :=
  if below (f j) (f (next i)) then next i else j

def best (f : Count → Count) := Attach.recOn zero (better f)

theorem best_of (f : Count → Count) :
    ∀ n, best f n ≤ₙ n ∧ ∀ i, i ≤ₙ n → f i ≤ₙ f (best f n) := by
  apply Attach.every (fun n => best f n ≤ₙ n ∧ ∀ i, i ≤ₙ n → f i ≤ₙ f (best f n))
  · exact ⟨le_self _,fun i e => (zero_iff e).symm ▸ le_self _⟩
  intro n ih
  have eq : best f (next n) = better f n (best f n) :=
    Attach.continue_at (P := fun _ => Count) _ _ n
  rw [eq,better]
  cases e : below (f (best f n)) (f (next n)) with
  | true =>
    refine ⟨le_self _,?_⟩
    intro i h
    rcases h.cases with rfl|d
    · exact le_self _
    exact (ih.2 _ (lt_next.mp d)).chain ((below_iff _ _).mp e)
  | false =>
    refine ⟨ih.1.chain (le_next _),?_⟩
    intro i h
    rcases h.cases with rfl|d
    · exact (split_order _ _).resolve_left fun g =>
        Bool.false_ne_true (e.symm.trans ((below_iff _ _).mpr g.le))
    exact ih.2 _ (lt_next.mp d)

def winner (p : Task) (n : Count) := best (sample p n) (lastRow p n)

def maximize (p : Task) : Makes .num (winner p) :=
  let x := env .num .num
  let a := more (index .num .num)
  let b := result .num .num
  let f := evaluate p
  repeatFor (s := .num) (t := .num) (step := fun n => better (sample p n)) (listEnd p)
    (value _ zero) (conditional (le (f.after (x.withOther b)) (f.after (x.withOther a))) a b)

theorem maximum (p : Task) (n : Count) {f : Count → Count} (h : Binary f) :
    atInput p n f ≤ₙ atInput p n (row (winner p n)) := by
  obtain ⟨a,k,e⟩ := represents p n h
  rw [e]
  exact (best_of _ _).2 _ k

theorem achieved (p : Task) (n : Count) :
    let a := content (run (maximize p).code (.num n)).1
    Binary (eval (rowCode a)) ∧
      ∀ f, Binary f → atInput p n f ≤ₙ atInput p n (eval (rowCode a)) := by
  rw [Script.answer,(maximize p).ok]
  refine ⟨rowCode_binary _,?_⟩
  intro f h
  rw [ext p n (rowCode_at _)]
  exact maximum p n h

end ReasonProblem.BinaryRule
