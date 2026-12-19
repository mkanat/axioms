import ReasonProblem.Rules.Weave

/-! Arbitrary finite alternations of bounded number quantifiers and
unrestricted quantifiers over binary answers. All tests are written.
The interpretation may restrict the binary answers to any domain
containing the finite rows. The decision program has no domain input. -/
namespace ReasonProblem.Quantify
open Current Quantity CollectionOrderSyntax Selection Script Observe Instructions BinaryRule
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Question where
  | ask (p : Task)
  | deny (p : Question)
  | both (p q : Question)
  | either (p q : Question)
  | implies (p q : Question)
  | someNumber (bound : Task) (p : Question)
  | eachNumber (bound : Task) (p : Question)
  | someRule (p : Question)
  | eachRule (p : Question)

abbrev Domain := (Count → Count) → Prop
def IncludesRows (D : Domain) := ∀ a, D (row a)

def holds (D : Domain) : Question → Count → (Count → Count) → Prop
  | .ask p,n,f => atInput p n f = one
  | .deny p,n,f => ¬holds D p n f
  | .both p q,n,f => holds D p n f ∧ holds D q n f
  | .either p q,n,f => holds D p n f ∨ holds D q n f
  | .implies p q,n,f => holds D p n f → holds D q n f
  | .someNumber m p,n,f => ∃ i, i <ₙ atInput m n f ∧ holds D p (key n i) f
  | .eachNumber m p,n,f => ∀ i, i <ₙ atInput m n f → holds D p (key n i) f
  | .someRule p,n,f => ∃ g, Binary g ∧ D g ∧ holds D p n (weave f g)
  | .eachRule p,n,f => ∀ g, Binary g → D g → holds D p n (weave f g)

structure Decision where
  bit : Value Request → Bool
  test : Asks Request bit

def Decision.program (d : Decision) := (numeral d.test).code

theorem Decision.answered (d : Decision) (n : Count) (f : Count → Count) :
    atInput d.program n f = one ↔ d.bit (n,f) = true :=
  ⟨fun h => (number_eq _).mp (((numeral d.test).ok (n,f)).symm.trans h),
   fun h => ((numeral d.test).ok (n,f)).trans ((number_eq _).mpr h)⟩

def rowQuery (p : Task) (x : Value Request) (a : Count) :=
  agrees (atInput p x.1 (weave x.2 (row a))) one

def numberQuery (p : Task) (x : Value Request) (i : Count) :=
  agrees (atInput p (key x.1 i) x.2) one

def tryRows (p : Task) : CheckedAt Request (rowQuery p) :=
  eq (supplyRow p) (value _ one)

def tryNumbers (p : Task) : CheckedAt Request (numberQuery p) :=
  eq (supplyNumber p) (value _ one)

def countRows (p : Task) : Makes Request (fun x => next (lastRow p x.1)) :=
  more ((listEnd p).after (previous .num Stream))

def solve : Question → Decision
  | .ask p => ⟨_,eq (written p) (value _ one)⟩
  | .deny p => ⟨_,negate (solve p).test⟩
  | .both p q => ⟨_,and (solve p).test (solve q).test⟩
  | .either p q => ⟨_,or (solve p).test (solve q).test⟩
  | .implies p q => ⟨_,or (negate (solve p).test) (solve q).test⟩
  | .someNumber m p =>
      ⟨_,anyBefore (p := numberQuery (solve p).program) (written m) (tryNumbers _)⟩
  | .eachNumber m p =>
      ⟨_,everyBefore (p := numberQuery (solve p).program) (written m) (tryNumbers _)⟩
  | .someRule p =>
      ⟨_,anyBefore (p := rowQuery (solve p).program) (countRows (solve p).program) (tryRows _)⟩
  | .eachRule p =>
      ⟨_,everyBefore (p := rowQuery (solve p).program) (countRows (solve p).program) (tryRows _)⟩

variable {D : Domain} {f : Count → Count}

theorem solve_ok (rangeD : IncludesRows D) (p : Question) (n : Count) (f : Count → Count)
    (h : Binary f) : (solve p).bit (n,f) = true ↔ holds D p n f := by
  induction p generalizing n f with
  | ask p => exact agrees_iff _ _
  | deny p ih => exact (negate_iff _).trans (not_congr (ih n f h))
  | both p q a b => exact (both_iff _ _).trans (and_congr (a n f h) (b n f h))
  | either p q a b => exact (one_iff _ _).trans (or_congr (a n f h) (b n f h))
  | implies p q a b =>
    apply (one_iff _ _).trans
    constructor
    · intro d k
      exact (b n f h).mp (d.resolve_left fun w =>
        (negate_iff _).mp w ((a n f h).mpr k))
    intro d
    cases e : (solve p).bit (n,f)
    · exact .inl rfl
    exact .inr ((b n f h).mpr (d ((a n f h).mp e)))
  | someNumber m p ih =>
    rw [solve]
    dsimp only
    refine (some_iff (atInput m n f) (numberQuery (solve p).program (n,f))).trans ?_
    exact exists_congr fun i => and_congr Iff.rfl
      ((agrees_iff _ _).trans (((solve p).answered (key n i) f).trans (ih _ f h)))
  | eachNumber m p ih =>
    rw [solve]
    dsimp only
    refine (all_iff (atInput m n f) (numberQuery (solve p).program (n,f))).trans ?_
    exact forall_congr' fun i => imp_congr Iff.rfl
      ((agrees_iff _ _).trans (((solve p).answered (key n i) f).trans (ih _ f h)))
  | someRule p ih =>
    rw [solve]
    dsimp only
    let c := (solve p).program
    have step (g : Count → Count) (b : Binary g) :
        atInput c n (weave f g) = one ↔ holds D p n (weave f g) :=
      ((solve p).answered _ _).trans (ih n _ (woven h b))
    refine (some_iff (next (lastRow c n)) (rowQuery c (n,f))).trans ?_
    constructor
    · rintro ⟨a,_,t⟩
      exact ⟨_,binary_row a,rangeD a,(step _ (binary_row a)).mp ((agrees_iff _ _).mp t)⟩
    rintro ⟨g,b,_,v⟩
    obtain ⟨a,k,e⟩ := finite_witness c n h b
    exact ⟨a,k,(agrees_iff _ _).mpr (e.symm.trans ((step g b).mpr v))⟩
  | eachRule p ih =>
    rw [solve]
    dsimp only
    let c := (solve p).program
    have step (g : Count → Count) (b : Binary g) :
        atInput c n (weave f g) = one ↔ holds D p n (weave f g) :=
      ((solve p).answered _ _).trans (ih n _ (woven h b))
    refine (all_iff (next (lastRow c n)) (rowQuery c (n,f))).trans ?_
    constructor
    · intro v g b _
      obtain ⟨a,k,e⟩ := finite_witness c n h b
      exact (step g b).mp (e.trans ((agrees_iff _ _).mp (v a k)))
    exact fun v a _ => (agrees_iff _ _).mpr
      ((step _ (binary_row a)).mpr (v _ (binary_row a) (rangeD a)))

end ReasonProblem.Quantify

namespace ReasonProblem.Quantify
open Current Quantity CollectionOrderSyntax Script Observe BinaryRule Selection Instructions

def allPatterns : Domain := fun _ => True
def written : Domain := fun f => ∃ c : Code .num .num, ∀ i, f i = eval c i
def finite : Domain := fun f => ∃ a, ∀ i, f i = row a i
theorem all_include : IncludesRows allPatterns := fun _ => True.intro
theorem written_include : IncludesRows written :=
  fun a => ⟨rowCode a,fun i => (rowCode_at a i).symm⟩
theorem finite_include : IncludesRows finite := fun a => ⟨a,fun _ => rfl⟩

theorem agrees (p : Question) (n : Count) {f : Count → Count} (h : Binary f)
    {D E : Domain} (d : IncludesRows D) (e : IncludesRows E) :
    holds D p n f ↔ holds E p n f :=
  (solve_ok d p n f h).symm.trans (solve_ok e p n f h)

theorem same_truth (p : Question) (n : Count) {f : Count → Count} (h : Binary f) :
    (holds allPatterns p n f ↔ holds written p n f) ∧
    (holds written p n f ↔ holds finite p n f) :=
  ⟨agrees p n h all_include written_include,agrees p n h written_include finite_include⟩

def input (n : Count) (c : Code .num .num) : Data Request :=
  .both (.num n) (.kept (.thenDo .right c) .unit)

def execute (p : Question) (n : Count) (c : Code .num .num) : Count :=
  content (run (solve p).program (input n c)).1

theorem decides {D : Domain} (h : IncludesRows D) (p : Question) (n : Count)
    (c : Code .num .num) (b : Binary (eval c)) :
    execute p n c = one ↔ holds D p n (eval c) := by
  unfold execute
  rw [Script.answer]
  exact ((solve p).answered n (eval c)).trans (solve_ok h _ _ _ b)

def choose (p : Question) : Code Request .num :=
  (search (p := rowQuery (solve p).program) (countRows (solve p).program) (tryRows _)).code

theorem gives_row {D : Domain} (h : IncludesRows D) (p : Question) (n : Count)
    (f : Count → Count) (b : Binary f) (ex : holds D (.someRule p) n f) :
    let a := eval (choose p) (n,f)
    D (row a) ∧ holds D p n (weave f (row a)) := by
  have t := (solve_ok h _ _ _ b).mpr ex
  rw [solve] at t
  dsimp only at t
  let c := (solve p).program
  let size := next (lastRow c n)
  let q := rowQuery c (n,f)
  have k := found q size ((some_iff size q).mp t)
  let l := search (p := rowQuery c) (countRows c) (tryRows c)
  have e : eval (choose p) (n,f) = Selection.find size q := l.ok (n,f)
  intro a
  refine ⟨h a,?_⟩
  unfold a
  rw [e]
  exact (solve_ok h _ _ _ (woven b (binary_row _))).mp
    (((solve p).answered _ _).mp ((agrees_iff _ _).mp k.2))

/-- One unbounded number quantifier can distinguish the domains. -/
theorem missing :
    (∃ g, Binary g ∧ written g ∧ ∀ i, g i = one) ∧
    ¬∃ g, Binary g ∧ finite g ∧ ∀ i, g i = one := by
  refine ⟨⟨fun _ => one,fun _ => le_self _,⟨.step .base,fun _ => rfl⟩,fun _ => rfl⟩,?_⟩
  rintro ⟨g,_,⟨a,h⟩,yes⟩
  have e : row a a = one := (h a).symm.trans (yes a)
  exact no_loop a (smaller ((number_eq _).mp e))

theorem unbounded_exists (c : Code Request .num)
    (decidesAll : ∀ a : Code .num .num, Binary (eval a) →
      (atInput c zero (eval a) = one ↔ ∃ i, eval a i = one)) : False := by
  let p : Reader := .thenDo (.pair .base .use) c
  let n := own p (eval blank)
  have e : atInput c zero (eval blank) = atInput c zero (eval (jump n)) :=
    fixed p _ _ (jump_agrees n)
  obtain ⟨i,k⟩ := (decidesAll _ blank_binary).mp
    (e.trans ((decidesAll _ (jump_binary n)).mpr ⟨n,jump_one n⟩))
  exact Arithmetic.no_zero zero k.symm

end ReasonProblem.Quantify
