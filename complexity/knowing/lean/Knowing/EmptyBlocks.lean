import Mathlib.Algebra.Group.Action.Defs
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Guessing which of many oracle blocks are empty

Each block has either no mark or one marked address. An empty block
still has a dummy address so that its two states have equal weight.
Every affirmative answer of the putative emptiness test has a certificate
fixing at most q probes across *all* blocks. No bound on the number of
different certificates is needed.
-/

noncomputable section
namespace Knowing.EmptyBlocks
open Finset
open scoped Classical

abbrev World (I J : Type) := I → Bool × J

variable {I J : Type} {q : ℕ}

def Hit (w : World I J) (p : I × J) := w p.1 = (true,p.2)

structure Test (I J : Type) (q : ℕ) where
  yes : World I J → I → Prop
  probes : World I J → I → Finset (I × J)
  cost : ∀ w i, (probes w i).card ≤ q
  cert : ∀ w i, yes w i → ∀ v, (∀ p ∈ probes w i, Hit v p ↔ Hit w p) → yes v i

variable (T : Test I J q)

def Correct (w : World I J) := ∀ i, T.yes w i ↔ (w i).1 = false

/-- Removing marks in s cannot invalidate a selected proof that an
element of s is empty. -/
def Stable (w : World I J) (s : Finset I) :=
  ∀ i ∈ s, (w i).1 = false → ∀ p ∈ T.probes w i, Hit w p → p.1 ∉ s

variable [DecidableEq I] [DecidableEq J]

def clear (s : Finset I) (w : World I J) : World I J :=
  fun i => if i ∈ s then (false,(w i).2) else w i

def Outside (s : Finset I) (w v : World I J) := ∀ i ∉ s, w i = v i

omit [DecidableEq J] in
theorem hidden {s : Finset I} {w v : World I J} (h : Outside s w v) (p : I × J) :
    Hit (clear s v) p ↔ Hit w p ∧ p.1 ∉ s := by
  by_cases m : p.1 ∈ s
  · simp [clear,Hit,m]
  simp [clear,Hit,m,h p.1 m]

omit [DecidableEq J] in
theorem survives {s : Finset I} {w v : World I J} (h : Outside s w v)
    (ok : Correct T w) (stable : Stable T w s) {i : I} (hi : i ∈ s)
    (empty : (w i).1 = false) : T.yes (clear s v) i := by
  apply T.cert _ _ ((ok i).mpr empty)
  intro p hp
  rw [hidden h]
  exact ⟨And.left,fun a => ⟨a, stable i hi empty p hp a⟩⟩

omit [DecidableEq J] in
theorem blocked {s : Finset I} {w v : World I J} (h : Outside s w v)
    (ok : Correct T w) {i : I} (yes : T.yes (clear s v) i)
    (wrong : (w i).1 ≠ false) :
    ∃ p ∈ T.probes (clear s v) i, p.1 ∈ s ∧ Hit w p := by
  by_contra! none
  apply wrong
  apply (ok i).mp
  apply T.cert _ _ yes
  intro p hp
  rw [hidden h]
  exact ⟨fun a => ⟨a,fun m => none p hp m a⟩,And.left⟩

variable [Fintype J]

omit [DecidableEq I] [DecidableEq J] in
theorem fixed_bits (s : Finset I) (v : World I J) (P : Finset (World I J))
    (outside : ∀ w ∈ P, Outside s w v) (a : I → Prop)
    (fixed : ∀ w ∈ P, ∀ i ∈ s, a i ↔ (w i).1 = false) :
    P.card ≤ Fintype.card J ^ s.card := by
  let g : ↥P → (↥s → J) := fun w i => (w.val i.val).2
  have inj : Function.Injective g := by
    intro w z eq
    apply Subtype.ext
    funext i
    by_cases hi : i ∈ s
    · refine Prod.ext ?_ (congrFun eq ⟨i,hi⟩)
      have e := (fixed _ w.property i hi).symm.trans (fixed _ z.property i hi)
      cases l : (w.val i).1 <;> cases r : (z.val i).1 <;> simp_all only [Bool.true_eq_false,
        false_iff,iff_false,not_true_eq_false]
    exact (outside _ w.property i hi).trans (outside _ z.property i hi).symm
  simpa only [Fintype.card_coe,Fintype.card_fun] using Fintype.card_le_of_injective g inj

/-- The query budget pays for revealing one actual marked address. Once
revealed, this block leaves the hidden set for every recursive count. -/
theorem residual (s : Finset I) (v : World I J) (P : Finset (World I J))
    (outside : ∀ w ∈ P, Outside s w v)
    (good : ∀ w ∈ P, Correct T w ∧ Stable T w s)
    (room : 2*(s.card*q) ≤ Fintype.card J) :
    P.card ≤ 2 * Fintype.card J ^ s.card := by
  induction s using Finset.strongInductionOn generalizing v P with
  | _ s ih =>
    let K := Fintype.card J
    let u := clear s v
    let A := P.filter fun w => ∀ i ∈ s, T.yes u i ↔ (w i).1 = false
    have base : A.card ≤ K ^ s.card :=
      fixed_bits s v A (fun w hw => outside w (mem_filter.mp hw).1) (T.yes u)
        (fun _ hw => (mem_filter.mp hw).2)
    let B := (s.biUnion (T.probes u)).filter fun p => p.1 ∈ s
    let part (p : I × J) := P.filter fun w => Hit w p
    have cover : P ⊆ A ∪ B.biUnion part := by
      intro w hw
      obtain ⟨ok,st⟩ := good w hw
      refine mem_union.mpr (or_iff_not_imp_left.mpr fun no => ?_)
      by_contra absent
      apply no
      refine mem_filter.mpr ⟨hw,fun i hi => ⟨fun yes => ?_,survives T (outside w hw) ok st hi⟩⟩
      by_contra wrong
      obtain ⟨p,hp,m,h⟩ := blocked T (outside w hw) ok yes wrong
      exact absent (mem_biUnion.mpr ⟨p,mem_filter.mpr ⟨mem_biUnion.mpr ⟨i,hi,hp⟩,m⟩,
        mem_filter.mpr ⟨hw,h⟩⟩)
    have small : B.card ≤ s.card*q :=
      (card_filter_le _ _).trans (card_biUnion_le_card_mul _ _ _ fun i _ => T.cost u i)
    have recur (p : I × J) (hp : p ∈ B) : (part p).card ≤ 2*K^(s.card-1) := by
      have hit := (mem_filter.mp hp).2
      have sub := erase_ssubset hit
      rw [← card_erase_of_mem hit]
      refine ih _ sub (Function.update v p.1 (true,p.2)) (part p) ?_ ?_ ?_
      · intro w hw i hi
        obtain ⟨m,h⟩ := mem_filter.mp hw
        by_cases e : i = p.1
        · subst i
          rw [Function.update_self]
          exact h
        rw [Function.update_of_ne e]
        exact outside w m i (fun a => hi (mem_erase.mpr ⟨e,a⟩))
      · intro w hw
        obtain ⟨ok,st⟩ := good w (mem_filter.mp hw).1
        exact ⟨ok,fun i hi no z hz yes a => st i (sub.1 hi) no z hz yes (sub.1 a)⟩
      exact le_trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ (card_le_card sub.1))) room
    have cap := (card_le_card cover).trans (card_union_le ..)
    by_cases e : s = ∅
    · simp [e,B] at cap
      exact cap.trans (base.trans (Nat.le_mul_of_pos_left _ (by decide : 0 < 2)))
    have pos := card_pos.mpr (ne_empty_iff_nonempty.mp e)
    have step := (card_biUnion_le_card_mul B part _ recur).trans
      (Nat.mul_le_mul_right _ small)
    have pow : K^(s.card-1)*K = K^s.card := by
      rw [← pow_succ,Nat.sub_add_cancel pos]
    have pay : s.card*q*(2*K^(s.card-1)) ≤ K^s.card := by
      rw [← pow,show s.card*q*(2*K^(s.card-1)) = K^(s.card-1)*(2*(s.card*q)) by ring]
      exact Nat.mul_le_mul_left _ room
    exact cap.trans ((Nat.add_le_add base (step.trans pay)).trans (by rw [two_mul]))


variable [Fintype I]

/-- For fixed s the proportion on which all answers are right and
the chosen certificates survive clearing s is at most 2 / 2^|s|. -/
theorem in_section (s : Finset I) (P : Finset (World I J))
    (good : ∀ w ∈ P, Correct T w ∧ Stable T w s)
    (room : 2*(s.card*q) ≤ Fintype.card J) :
    P.card * 2^s.card ≤ 2 * Fintype.card (World I J) := by
  let K := Fintype.card J
  let a := sᶜ
  let f : World I J → (↥a → Bool × J) := fun w i => w i.val
  have bound (x : ↥a → Bool × J) :
      (P.filter fun w => f w = x).card ≤ 2 * K^s.card := by
    rcases eq_empty_or_nonempty (P.filter fun w => f w = x) with e | ⟨v,hv⟩
    · simp [e]
    refine residual T s v _ ?_ (fun w hw => good w (mem_filter.mp hw).1) room
    intro w hw i hi
    exact congrFun ((mem_filter.mp hw).2.trans (mem_filter.mp hv).2.symm)
      (⟨i,mem_compl.mpr hi⟩ : ↥a)
  have lim := sum_le_sum (s:=univ) (fun x _ => bound x)
  rw [← card_eq_sum_card_fiberwise (f:=f) (s:=P) (t:=univ) (fun _ _ => mem_univ _),
    sum_const,smul_eq_mul,card_univ,Fintype.card_fun,Fintype.card_coe,Fintype.card_prod,
    Fintype.card_bool] at lim
  apply (Nat.mul_le_mul_right (2^s.card) lim).trans
  change _ ≤ 2 * Fintype.card (I → Bool × J)
  rw [Fintype.card_fun,Fintype.card_prod,Fintype.card_bool,
    ← show a.card + s.card = Fintype.card I from card_compl_add_card _,
    pow_add,mul_pow (2:ℕ) (Fintype.card J) s.card]
  unfold K
  exact le_of_eq (by ring)


/-- Any two points determine at most one line. -/
structure Lines (I L : Type) (k : ℕ) where
  row : L → Finset I
  size : ∀ l, (row l).card = k
  unique : ∀ {i j : I} {l r : L}, i ≠ j → i ∈ row l → j ∈ row l →
    i ∈ row r → j ∈ row r → l = r

variable {L : Type} [Fintype L] {k : ℕ} (lines : Lines I L k)

omit [Fintype J] [DecidableEq J] in
theorem many (w : World I J) (supply : 2*(Fintype.card I*q) ≤ Fintype.card L) :
    Fintype.card L ≤ 2*(univ.filter fun l => Stable T w (lines.row l)).card := by
  let harm (i : I) (p : I × J) :=
    univ.filter fun l => i ≠ p.1 ∧ i ∈ lines.row l ∧ p.1 ∈ lines.row l
  have small (i : I) (p : I × J) : (harm i p).card ≤ 1 := by
    apply card_le_one.mpr
    intro l hl r hr
    obtain ⟨e,h1,h2⟩ := (mem_filter.mp hl).2
    obtain ⟨_,h3,h4⟩ := (mem_filter.mp hr).2
    exact lines.unique e h1 h2 h3 h4
  let affected (i : I) := (T.probes w i).biUnion (harm i)
  have few (i : I) (_ : i ∈ (univ : Finset I)) : (affected i).card ≤ q := by
    exact (card_biUnion_le_card_mul _ _ _ (fun p _ => small i p)).trans
      (by simpa using T.cost w i)
  let safe := fun l => Stable T w (lines.row l)
  have cover : (univ.filter fun l => ¬safe l) ⊆ univ.biUnion affected := by
    intro l hl
    by_contra absent
    apply (mem_filter.mp hl).2
    intro i hi no p hp hit he
    have ne : i ≠ p.1 := by
      rintro rfl
      rw [hit] at no
      contradiction
    exact absent (mem_biUnion.mpr ⟨i,mem_univ _,mem_biUnion.mpr ⟨p,hp,
      mem_filter.mpr ⟨mem_univ _,ne,hi,he⟩⟩⟩)
  have b := (card_le_card cover).trans (card_biUnion_le_card_mul _ _ _ few)
  have part := card_filter_add_card_filter_not (s:=univ) safe
  rw [card_univ] at b part
  change Fintype.card L ≤ 2*(univ.filter safe).card
  omega

include lines in
/-- Even a different nondeterministic test for each coordinate needs
many probes to get every emptiness bit correct on many worlds. -/
theorem success [Nonempty L] (supply : 2*(Fintype.card I*q) ≤ Fintype.card L)
    (room : 2*(k*q) ≤ Fintype.card J) :
    (univ.filter (Correct T)).card * 2^k ≤ 4 * Fintype.card (World I J) := by
  let P := univ.filter (Correct T)
  let safe := fun w l => Stable T w (lines.row l)
  have sections (l : L) : (P.filter fun w => safe w l).card * 2^k ≤
      2 * Fintype.card (World I J) := by
    rw [← lines.size l]
    apply in_section T
    · intro w hw
      obtain ⟨h,a⟩ := mem_filter.mp hw
      exact ⟨(mem_filter.mp h).2,a⟩
    rwa [lines.size]
  have totals := sum_le_sum (s:=P) (fun w _ => many T lines w supply)
  have flip : (∑ w ∈ P, (univ.filter fun l => safe w l).card) =
      ∑ l : L, (P.filter fun w => safe w l).card := by
    simp_rw [card_filter]
    exact sum_comm
  rw [sum_const,smul_eq_mul,← mul_sum,flip] at totals
  have counts := sum_le_sum (s:=univ) (fun l _ => sections l)
  rw [← sum_mul,sum_const,smul_eq_mul,card_univ] at counts
  apply Nat.le_of_mul_le_mul_left _ (Fintype.card_pos (α:=L))
  refine le_trans (le_of_eq ?_) ((Nat.mul_le_mul_right (2^k) totals).trans ?_)
  · change Fintype.card L * (P.card * 2^k) = _
    ring
  rw [mul_assoc]
  exact (Nat.mul_le_mul_left 2 counts).trans (le_of_eq (by ring))


namespace Grid

abbrev Cell (k b : ℕ) := Fin k × Fin (k*b)
abbrev Rule (b : ℕ) := Fin b × Fin b

variable {b : ℕ}

def point (l : Rule b) (i : Fin k) : Cell k b :=
  ⟨i,l.1.val*i.val+l.2.val,by
    calc
      _ < b*i.val+b := Nat.add_lt_add_of_le_of_lt (Nat.mul_le_mul_right _ l.1.isLt.le)
        l.2.isLt
      _ = (i.val+1)*b := by ring
      _ ≤ k*b := Nat.mul_le_mul_right _ i.isLt⟩

theorem unique {l r : Rule b} {x y : Fin k} (ne : x ≠ y)
    (a : point l x = point r x) (d : point l y = point r y) : l = r := by
  have p : l.1.val*x.val + l.2.val = r.1.val*x.val + r.2.val :=
    congrArg (fun z : Cell k b => z.2.val) a
  have t : l.1.val*y.val + l.2.val = r.1.val*y.val + r.2.val :=
    congrArg (fun z : Cell k b => z.2.val) d
  have z : ((l.1.val:ℤ)-r.1.val) * ((x.val:ℤ)-y.val) = 0 := by
    have p' := congrArg (Nat.cast : ℕ → ℤ) p
    have t' := congrArg (Nat.cast : ℕ → ℤ) t
    simp only [Nat.cast_add,Nat.cast_mul] at p' t'
    linarith
  have s : l.1.val = r.1.val := by
    have e := (mul_eq_zero.mp z).resolve_right (fun h =>
      ne (Fin.ext (by exact_mod_cast sub_eq_zero.mp h)))
    exact_mod_cast sub_eq_zero.mp e
  rw [s] at p
  exact Prod.ext (Fin.ext s) (Fin.ext (Nat.add_left_cancel p))

def grid (k b : ℕ) : Lines (Cell k b) (Rule b) k where
  row := fun l => univ.image (point (k:=k) l)
  size := by
    intro l
    rw [card_image_of_injective _ (fun x y e => congrArg Prod.fst e)]
    simp
  unique := by
    intro i j l r ne il jl ir jr
    obtain ⟨x,_,rfl⟩ := mem_image.mp il
    obtain ⟨y,_,rfl⟩ := mem_image.mp jl
    obtain ⟨x',_,hx⟩ := mem_image.mp ir
    obtain ⟨y',_,hy⟩ := mem_image.mp jr
    have ex : x' = x := congrArg Prod.fst hx
    have ey : y' = y := congrArg Prod.fst hy
    subst x' y'
    exact unique (fun eq => ne (by rw [eq])) hx.symm hy.symm

theorem count (test : Test (Cell k b) J q) (pos : 0 < b)
    (wide : 2*k^2*q ≤ b) (room : 2*(k*q) ≤ Fintype.card J) :
    (univ.filter (Correct test)).card * 2^k ≤ 4 * Fintype.card (World (Cell k b) J) := by
  have : Nonempty (Fin b) := ⟨⟨0,pos⟩⟩
  apply success test (grid k b) _ room
  rw [Fintype.card_prod,Fintype.card_prod,Fintype.card_fin,Fintype.card_fin,Fintype.card_fin]
  exact le_trans (le_of_eq (by ring : 2 * (k * (k*b) * q) = 2*k^2*q*b))
    (Nat.mul_le_mul_right _ wide)

end Grid

end Knowing.EmptyBlocks
