import ReasonProblem.Requirements
import ReasonSpace.Consequences.Decisions.Ratios
import ReasonSpace.Consequences.Constructions.Creation

/-! An endpoint problem on genuine legal stocks. The only counted facts
about old individuals are answers to the designated preference questions. -/
noncomputable section
namespace ReasonProblem.Stock
open ReasonSpace ReasonSpace.Paper Finset
open scoped Classical

abbrev Names (n m : ℕ) := Option (Option (Fin n)) ⊕ Fin m
variable {n m : ℕ}
def A : Names n m := .inl none
def B : Names n m := .inl (some none)
def old (i : Fin n) : Names n m := .inl (some (some i))
def fresh (j : Fin m) : Names n m := .inr j

structure EndState (n : ℕ) where
  extra : ℕ
  answers : Answers (Names n extra)
  rules : Rules answers

def Pref (s : EndState n) (i : Fin n) (a b : Names n s.extra) :=
  s.answers (.point (old i)) (.point a) (.point b) ∧
    ¬s.answers (.point (old i)) (.point b) (.point a)

def Mid (s : EndState n) (i : Fin n) (j : Fin s.extra) :=
  let tie (p x y) := s.answers p x y ∧ s.answers p y x
  tie (.point (fresh j)) (.point B) (.point (old i)) ∧
    tie (.point B) (.point (fresh j)) (.joint (.point B) (.point (old i)))

def changed (s : EndState n) := univ.filter fun i => ¬Pref s i B A

def goal (n d c : ℕ) : Problem (Fin n) Unit (EndState n) :=
  fun i _ s => (changed s).card ≤ d ∧ s.extra ≤ c ∧
    (Pref s i A B ∨ ∃ j, Mid s i j)

/-- A new individual cannot be a midpoint for two different roles.
The proof works in every dimension. -/
theorem unique {s : EndState n} {i i' : Fin n} {j : Fin s.extra}
    (h : Mid s i j) (g : Mid s i' j) : i = i' := by
  obtain ⟨V,_,_,_,_,p,inj,eq⟩ := s.rules.representation
  have hp := converse p inj
  have key (u : Fin n) (e : Mid s u j) :
      (AffineEquiv.pointReflection ℝ (p (fresh j))) (p B) = p (old u) := by
    unfold Mid at e
    rw [eq, ← hp.answers] at e
    exact midpoint_eq_iff.mp ((hp.midpoint_test (by simp [B,fresh])
      (by simp [B,old]) (by simp [fresh,old])).mp e).symm
  have same := hp.1 ((key i h).symm.trans (key i' g))
  simpa [old] using same

theorem capacity {d c : ℕ} {s : EndState n} {g : Finset (Fin n)}
    (ok : ∀ i ∈ g, goal n d c i () s) : g.card ≤ d+c := by
  by_cases ne : g.Nonempty
  · obtain ⟨i,hi⟩ := ne
    obtain ⟨chg,extra,_⟩ := ok i hi
    let t := g \ changed s
    have mid (u : t) : ∃ j, Mid s u.val j := by
      obtain ⟨inG,out⟩ := mem_sdiff.mp u.property
      rcases (ok u.val inG).2.2 with pref | hit
      · exact (out (mem_filter.mpr ⟨mem_univ _,fun h => pref.2 h.1⟩)).elim
      · exact hit
    choose f hf using mid
    have inj : Function.Injective f := by
      intro x y eq
      apply Subtype.ext
      apply unique (hf x)
      rw [eq]
      exact hf y
    have bound := Fintype.card_le_of_injective f inj
    rw [Fintype.card_fin, Fintype.card_coe] at bound
    have le : (changed s ∩ g).card ≤ (changed s).card := card_le_card inter_subset_left
    unfold t at bound
    rw [card_sdiff] at bound
    omega
  · simp [not_nonempty_iff_eq_empty.mp ne]

/-- The following coordinates belong only to the consistency proof. -/
def coordinate (D : Finset (Fin n)) (tag : Fin m → Fin n) : Names n m → ℤ
  | .inl none => -2
  | .inl (some none) => 0
  | .inl (some (some i)) =>
    if i ∈ D then -2*((n:ℤ)+2+i.val) else 2*((n:ℤ)+2+i.val)
  | .inr j => (n:ℤ)+2+(tag j).val

def draw (D : Finset (Fin n)) (tag : Fin m → Fin n) (i : Names n m) : ℝ :=
  (coordinate D tag i : ℝ)

theorem distinct (D : Finset (Fin n)) {tag : Fin m → Fin n}
    (inj : Function.Injective tag) : Function.Injective (draw D tag) := by
  intro i j eq
  have h : coordinate D tag i = coordinate D tag j := Int.cast_injective eq
  rcases i with (_|_|i) | i <;> rcases j with (_|_|j) | j <;>
    simp only [coordinate] at h <;> (try split_ifs at h) <;> (try omega)
  all_goals
    simp only [Sum.inl.injEq,Sum.inr.injEq,Option.some.injEq]
  all_goals first | apply inj; apply Fin.ext; omega | apply Fin.ext; omega

def layout (D : Finset (Fin n)) {tag : Fin m → Fin n}
    (inj : Function.Injective tag) : EndState n :=
  ⟨m,drawingAnswers (draw D tag),rules_of_drawing _ (distinct D inj)⟩

theorem preference (D : Finset (Fin n)) {tag : Fin m → Fin n}
    (inj : Function.Injective tag) (i : Fin n) :
    (i ∈ D → Pref (layout D inj) i A B) ∧ (i ∉ D → Pref (layout D inj) i B A) := by
  have rep := converse _ (distinct D inj)
  dsimp only [Pref,layout]
  rw [← rep.answers]
  have h := rep.weak (ask_atoms (i := old i) (j := A) (a := B)
    (by simp [old,A]) (by simp [old,B]) (by simp [A,B]))
  have g := rep.weak (ask_atoms (i := old i) (j := B) (a := A)
    (by simp [old,B]) (by simp [old,A]) (by simp [A,B]))
  simp only [mark_atom,Real.dist_eq,draw,old,A,B,coordinate] at h g
  constructor
  · intro e
    refine ⟨h.mpr ?_,fun f => ?_⟩
    · simp [e]
      grind
    · have t := g.mp f
      simp [e] at t
      grind
  · intro e
    refine ⟨g.mpr ?_,fun f => ?_⟩
    · simp [e]
      grind
    · have t := h.mp f
      simp [e] at t
      grind

theorem reversals (D : Finset (Fin n)) {tag : Fin m → Fin n}
    (inj : Function.Injective tag) : changed (layout D inj) = D := by
  ext i
  simp only [changed,mem_filter,mem_univ,true_and]
  exact ⟨fun h => by_contra fun e => h ((preference D inj i).2 e),
    fun hi h => h.2 ((preference D inj i).1 hi).1⟩

theorem placed (D : Finset (Fin n)) {tag : Fin m → Fin n}
    (inj : Function.Injective tag) (j : Fin m) (out : tag j ∉ D) :
    Mid (layout D inj) (tag j) j := by
  have rep := converse _ (distinct D inj)
  dsimp only [Mid,layout]
  rw [← rep.answers]
  apply (rep.midpoint_test (a := B) (b := old (tag j))
    (t := fresh j) (by simp [B,fresh]) (by simp [B,old]) (by simp [old,fresh])).mpr
  simp [draw,coordinate,B,old,fresh,out,midpoint_eq_smul_add,invOf_eq_inv]

theorem initial (n : ℕ) : ∃ s : EndState n, s.extra = 0 ∧ ∀ i, Pref s i B A := by
  have inj : Function.Injective (Fin.elim0 : Fin 0 → Fin n) := by
    intro a
    exact Fin.elim0 a
  exact ⟨layout ∅ inj,rfl,fun i => (preference ∅ inj i).2 (notMem_empty _)⟩

theorem feasible {d c : ℕ} (s : Finset (Fin n)) (le : s.card ≤ d+c) :
    ∃ y, ∀ i ∈ s, goal n d c i () y := by
  obtain ⟨D,sub,sz⟩ := le_card_iff_exists_subset_card.mp (min_le_right d s.card)
  let M := s \ D
  let e : M ≃ Fin M.card := Fintype.equivFinOfCardEq (Fintype.card_coe M)
  let tag (j : Fin M.card) : Fin n := (e.symm j).val
  have inj : Function.Injective tag := fun _ _ eq => e.symm.injective (Subtype.ext eq)
  have mc : M.card ≤ c := by
    unfold M
    rw [card_sdiff_of_subset sub]
    omega
  refine ⟨layout D inj,fun i hi => ⟨?_,mc,?_⟩⟩
  · rw [reversals,sz]
    exact min_le_left _ _
  · by_cases h : i ∈ D
    · exact .inl ((preference D inj i).1 h)
    · let u : M := ⟨i,mem_sdiff.mpr ⟨hi,h⟩⟩
      have eq : tag (e u) = i := by simp [tag,u]
      have hit := placed D inj (e u) (by rwa [eq])
      rw [eq] at hit
      exact .inr ⟨_,hit⟩

theorem group (d c : ℕ) (s : Finset (Fin n)) :
    Joint (goal n d c) ↑s ↔ s.card ≤ d+c := by
  constructor
  · intro h
    obtain ⟨y,ok⟩ := h ()
    exact capacity (s := y) ok
  · intro le q
    exact feasible s le

/-- Exact simultaneous feasibility. This counts possible endpoints and
available distinctions, with no particular procedure or encoding given. -/
theorem tradeoff (n k d c : ℕ) :
    Fits (goal n d c) k ↔ n ≤ k*(d+c) := by
  constructor
  · rintro ⟨keep,h⟩
    let parts (j : Fin k) := univ.filter (fun i => keep i = j)
    have bounded (j : Fin k) : (parts j).card ≤ d+c := by
      apply (group d c (parts j)).mp
      apply ((fibers _ keep).mp h j).subset
      exact fun _ e => (mem_filter.mp e).2
    have fill : univ.biUnion parts = univ := by
      ext i
      simp [parts]
    calc
      n = (univ.biUnion parts).card := by simp [fill]
      _ ≤ ∑ j : Fin k, (parts j).card := card_biUnion_le
      _ ≤ ∑ _j : Fin k, (d+c) := sum_le_sum fun j _ => bounded j
      _ = _ := by simp
  · intro le
    let width := d+c
    have bound (i : Fin n) : 0 < width := Nat.pos_of_ne_zero (by
      intro e
      change n ≤ k*width at le
      rw [e,mul_zero] at le
      exact Nat.not_lt_zero _ (i.isLt.trans_le le))
    let keep (i : Fin n) : Fin k :=
      ⟨i.val/width,(Nat.div_lt_iff_lt_mul (bound i)).mpr (i.isLt.trans_le le)⟩
    refine ⟨keep,(fibers _ _).mpr ?_⟩
    intro j
    let s := univ.filter fun i => keep i = j
    have eq : (s : Set (Fin n)) = {x | keep x = j} := by ext; simp [s]
    rw [← eq,group]
    let f (x : s) : Fin width := ⟨x.val.val%width,Nat.mod_lt _ (bound x.val)⟩
    have inj : Function.Injective f := by
      intro x y e
      have a : keep x.val = j := (mem_filter.mp x.property).2
      have b : keep y.val = j := (mem_filter.mp y.property).2
      have same : x.val.val/width = y.val.val/width := congrArg Fin.val (a.trans b.symm)
      have rem : x.val.val%width = y.val.val%width := congrArg Fin.val e
      apply Subtype.ext
      apply Fin.ext
      have h := Nat.div_add_mod x.val.val width
      rw [same,rem,Nat.div_add_mod] at h
      exact h.symm
    simpa [width] using Fintype.card_le_of_injective f inj

theorem recoded {U V W : Type} {i : U → Fin n} {j : V → Unit} {out : W → EndState n}
    (hi : Function.Surjective i) (hj : Function.Surjective j) (hw : Function.Surjective out)
    (k d c : ℕ) :
    Fits (present (goal n d c) i j out) k ↔ n ≤ k*(d+c) := by
  rw [recode _ hi hj hw,tradeoff]

theorem outcomes {M : Type} [Fintype M] {d c : ℕ} {reach : Fin n → M → Prop}
    {finish : M → Unit → EndState n → Prop} (ok : Solves (goal n d c) reach finish) :
    n ≤ Fintype.card M * (d+c) := by
  obtain ⟨y,_⟩ := initial n
  let _ : Nonempty (EndState n) := ⟨y⟩
  exact (tradeoff ..).mp ok.finite

/-- A conditional conversion to a count of ternary observations. -/
theorem transcript {d c r : ℕ} {reach : Fin n → (Fin r → Fin 3) → Prop}
    {finish : (Fin r → Fin 3) → Unit → EndState n → Prop}
    (ok : Solves (goal n d c) reach finish) : n ≤ 3^r*(d+c) := by
  simpa using outcomes ok

theorem pairs (i j : Fin n) : Joint (goal n 1 1) ↑({i,j} : Finset (Fin n)) := by
  apply (group ..).mpr
  exact (card_insert_le ..).trans (by simp)

theorem together : ¬Joint (goal 3 1 1) ↑(univ : Finset (Fin 3)) := by
  rw [group]
  simp

end ReasonProblem.Stock
