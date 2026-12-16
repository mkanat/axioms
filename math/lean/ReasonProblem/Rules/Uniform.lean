import ReasonProblem.Rules.Bounds

/-! Uniform finite dependence on all rules with two numerical replies.
All parameters except the requested stream may be fixed at run time. -/
namespace ReasonProblem.BinaryRule
open Current Arithmetic Quantity CollectionOrderSyntax Script Observe Majorant Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def one := next zero
def Binary (f : Count → Count) := ∀ i, f i ≤ₙ one

theorem alternative {n : Count} (h : n ≤ₙ one) : n = zero ∨ n = one := by
  rcases h.cases with e|e
  · exact .inr e
  exact .inl (zero_iff (lt_next.mp e))

abbrev Request := Kind.both .num Stream
abbrev Task := Code Request .num

def ordinary (p : Reader) : Task := .thenDo .right p
def atInput (p : Task) (n : Count) (f : Count → Count) : Count := eval p (n,f)

def extentFor (p : Task) : Task :=
  .thenDo (.pair .left (.thenDo .right Observe.start)) (.thenDo (trace p) .right)

def cap (p : Task) : Code .num .num :=
  .thenDo (.pair .use (.keep (.step .base))) (expanded p)

def modulus (p : Task) : Code .num .num := cap (extentFor p)

theorem capped (p : Task) (n : Count) {f : Count → Count} (h : Binary f) :
    atInput p n f ≤ₙ eval (cap p) n :=
  works p (n,f) (n,fun _ => one) ⟨le_self _,fun i _ _ => h i⟩

theorem depends (p : Task) (n : Count) (f g : Count → Count)
    (e : Agree (atInput (extentFor p) n f) f g) :
    atInput p n f = atInput p n g := by
  let k := atInput (extentFor p) n f
  have via (u : Count → Count) (h : Agree k f u) :
      (eval (trace p) (n,eval Observe.start f)).1 = atInput p n u :=
    tracks p k (n,eval Observe.start f) (n,u) ⟨rfl,safe_start h⟩ (le_self _)
  exact (via f (fun _ _ => rfl)).symm.trans (via g e)

theorem uniform (p : Task) (n : Count) {f g : Count → Count} (h : Binary f)
    (e : Agree (eval (modulus p) n) f g) :
    atInput p n f = atInput p n g :=
  depends p n f g (fun i k => e i (k.then_le (capped _ _ h)))

def number (b : Bool) : Count := if b then one else zero

theorem number_bit (b : Bool) : number b ≤ₙ one := by
  cases b
  · exact first _
  exact le_self _

theorem number_eq (b : Bool) : number b = one ↔ b = true := by
  cases b
  · exact ⟨fun e => (no_zero _ e.symm).elim,fun e => (Bool.false_ne_true e).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

def numeral {s : Kind} {p : Value s → Bool} (h : Asks s p) :
    Makes s (fun x => number (p x)) :=
  conditional h (value s one) (value s zero)

def blank : Code .num .num := .base
def jump (n : Count) : Code .num .num :=
  (numeral (le (value .num n) (use .num))).code

theorem jump_eq (n i : Count) : eval (jump n) i = number (below n i) :=
  (numeral (le (value .num n) (use .num))).ok i

theorem jump_one (n : Count) : eval (jump n) n = one :=
  (jump_eq _ _).trans ((number_eq _).mpr ((below_iff _ _).mpr (le_self _)))

theorem jump_before (n i : Count) (e : i <ₙ n) : eval (jump n) i = zero := by
  rw [jump_eq]
  cases h : below n i
  · rfl
  exact (e.not_le ((below_iff _ _).mp h)).elim

theorem jump_binary (n : Count) : Binary (eval (jump n)) :=
  fun i => (jump_eq n i).symm ▸ number_bit (below n i)

theorem jump_agrees (n : Count) : Agree n (eval blank) (eval (jump n)) :=
  fun i h => (jump_before n i h).symm

theorem blank_binary : Binary (eval blank) := fun _ => first _

theorem jump_rises (n : Count) (i j : Count) (h : i ≤ₙ j) :
    eval (jump n) i ≤ₙ eval (jump n) j := by
  rcases split_order i n with e|e
  · rw [jump_before _ _ e]
    exact first _
  have same : eval (jump n) j = one :=
    (jump_eq _ _).trans ((number_eq _).mpr ((below_iff _ _).mpr (e.chain h)))
  rw [same]
  exact jump_binary n i

/-- The counterexample is an actual written program computed from the
reader, even when that reader's only promised inputs are of this form. -/
def missed (p : Reader) := jump (Observe.answer (extent p) blank)

theorem agrees_on_run (p : Reader) :
    Observe.answer p blank = Observe.answer p (missed p) :=
  fixed_run p _ _ (jump_agrees _)

theorem no_detector (p : Reader)
    (zero_case : Observe.answer p blank = zero)
    (eventual : ∀ n, Observe.answer p (jump n) ≠ zero) : False :=
  eventual _ ((agrees_on_run p).symm.trans zero_case)

end ReasonProblem.BinaryRule
