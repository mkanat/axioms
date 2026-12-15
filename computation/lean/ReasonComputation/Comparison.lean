import ReasonComputation.Window

/-! Comparison proof only. Compile a finite controller into literal
pairs of rows. No executable operation on rows imports this module. -/
noncomputable section
namespace ReasonComputation
open Turing Turing.PartrecToTM2
open scoped Classical

def glyph : Γ' → Letter
  | .consₗ => .A
  | .cons => .B
  | .bit0 => .C
  | .bit1 => .D

def raw : List Γ' → Word
  | [] => []
  | a :: s => .A :: glyph a :: raw s

def word (s : List Γ') := raw s ++ [Letter.B]

theorem begins {a s : List Γ'} (h : raw a <+: word s) : a <+: s := by
  induction a generalizing s with
  | nil => exact List.nil_prefix
  | cons x a ih =>
    cases s with
    | nil => simp [raw,word] at h
    | cons y s =>
      simp only [word,raw,List.cons_append,List.cons_prefix_cons] at h
      have eq : x = y := by
        have q := h.2.1
        cases x <;> cases y <;> simp_all [glyph]
      subst y
      exact List.cons_prefix_cons.mpr ⟨rfl,ih h.2.2⟩

theorem ends_word {a s : List Γ'} (h : word a <+: word s) : a = s := by
  induction a generalizing s with
  | nil =>
    cases s <;> simp [word,raw] at *
  | cons x a ih =>
    cases s with
    | nil => simp [word,raw] at h
    | cons y s =>
      simp only [word,raw,List.cons_append,List.cons_prefix_cons] at h
      have eq : x = y := by
        have q := h.2.1
        cases x <;> cases y <;> simp_all [glyph]
      exact congrArg₂ List.cons eq (ih h.2.2)

theorem word_append (a b : List Γ') : word (a ++ b) = raw a ++ word b := by
  induction a with
  | nil => rfl
  | cons x a ih => exact congrArg (fun u => Letter.A :: glyph x :: u) ih

def part (n : ℕ) (a u : List Γ') := if a.length < n then word u else raw u

theorem part_match {n : ℕ} {a s : List Γ'} (h : part n a a <+: word s) :
    ∃ b, s = a ++ b ∧ (b ≠ [] → n ≤ a.length) := by
  unfold part at h
  split at h
  ·
    exact ⟨[],by simp [ends_word h],by simp⟩
  · obtain ⟨b,eq⟩ := begins h
    exact ⟨b,eq.symm,fun _ => by omega⟩

theorem part_copy {a b : List Γ'} {n : ℕ} (h : b ≠ [] → n ≤ a.length) (u : List Γ') :
    part n a a <+: word (a ++ b) ∧
      part n a u ++ rest (part n a a) (word (a ++ b)) = word (u ++ b) := by
  by_cases g : a.length < n
  · have m : b = [] := by_contra fun k => g.not_ge (h k)
    subst b
    simp [part,g,show ∀ w : Word, rest w w = [] from fun w => by
      simpa using rest_append w []]
  · rw [word_append,word_append]
    simp [part,g]

def locs (c : Program) := (Finset.insertNone (table c)).toList
def Valid (c : Program) (x : Source) := x.l ∈ Finset.insertNone (table c)

def tag (c : Program) (l : Option Λ') :=
  word (List.replicate ((locs c).idxOf l) Γ'.consₗ)

theorem tag_eq {c : Program} {x y : Source} (hx : Valid c x)
    (h : tag c x.l <+: tag c y.l) : x.l = y.l := by
  have g := congrArg List.length (ends_word h)
  simp only [List.length_replicate] at g
  exact (List.idxOf_inj (show x.l ∈ locs c from Finset.mem_toList.mpr hx)).mp g

def slot : K' → Slot
  | .main => .third
  | .rev => .fourth
  | .aux => .fifth
  | .stack => .sixth

def row (c : Program) (x : Source) (w : K' → Word) : Row
  | .first => tag c x.l
  | .second => word x.var.toList
  | .third => w .main
  | .fourth => w .rev
  | .fifth => w .aux
  | .sixth => w .stack

def showRow (c : Program) (x : Source) := row c x (fun k => word (x.stk k))
def panel (c : Program) (n : ℕ) (a : Words) (x : Source) :=
  row c x (fun k => part n (a k) (x.stk k))

theorem stack_field (c : Program) (x : Source) (w : K' → Word) (k : K') :
    row c x w (slot k) = w k := by cases k <;> rfl

theorem match_panel {c : Program} {n : ℕ} {x z : Source} (hx : Valid c x)
    (h : ∀ i, panel c n x.stk x i <+: showRow c z i) :
    ∃ b : Words, z = restore x b ∧ ∀ k, b k ≠ [] → n ≤ (x.stk k).length := by
  have loc := tag_eq (y := z) hx (h .first)
  have localEq : x.var = z.var := by
    have m : x.var.toList = z.var.toList := ends_word (h .second)
    simpa using congrArg List.head? m
  have stack (k : K') : part n (x.stk k) (x.stk k) <+: word (z.stk k) := by
    simpa only [panel,showRow,stack_field] using h (slot k)
  choose b hb using fun k => part_match (stack k)
  refine ⟨b,?_,fun k => (hb k).2⟩
  have eq : z.stk = join x.stk b := funext fun k => (hb k).1
  cases x; cases z
  simp only at loc localEq eq
  subst_vars
  rfl

theorem restore_page (c : Program) (n : ℕ) (x y : Source) (b : Words)
    (h : ∀ k, b k ≠ [] → n ≤ (x.stk k).length) :
    let p := (panel c n x.stk x,panel c n x.stk y)
    Fits p (showRow c (restore x b)) ∧
      copy p (showRow c (restore x b)) = showRow c (restore y b) := by
  have t (k) := part_copy (h k) (y.stk k)
  have self (w : Word) : rest w w = [] := by simpa using rest_append w []
  constructor
  · rintro (_|_|_|_|_|_)
    · exact List.prefix_refl _
    · exact List.prefix_refl _
    · exact (t .main).1
    · exact (t .rev).1
    · exact (t .aux).1
    · exact (t .stack).1
  · funext i
    cases i
    · simp [copy,panel,showRow,row,restore,self]
    · simp [copy,panel,showRow,row,restore,self]
    · exact (t .main).2
    · exact (t .rev).2
    · exact (t .aux).2
    · exact (t .stack).2

instance : Fintype K' := ⟨{.main,.rev,.aux,.stack},by intro i; cases i <;> simp⟩

def Small (c : Program) (n : ℕ) :=
  { x : Source // Valid c x ∧ ∀ k, (x.stk k).length ≤ n }

instance (c : Program) (n : ℕ) : Finite (Small c n) := by
  let f : Small c n → ↥(Finset.insertNone (table c)) × Option Γ' × (K' → Fin n → Option Γ') :=
    fun x => (⟨x.val.l,x.property.1⟩,x.val.var,fun k i => (x.val.stk k)[i.val]?)
  apply Finite.of_injective f
  intro x y eq
  obtain ⟨hl,hv,hk⟩ := Prod.mk.inj eq |>.imp_right Prod.mk.inj
  have a : x.val.l = y.val.l := congrArg Subtype.val hl
  have b : x.val.stk = y.val.stk := by
    funext k
    apply List.ext_getElem?
    intro i
    by_cases h : i < n
    · exact congrFun (congrFun hk k) ⟨i,h⟩
    · rw [List.getElem?_eq_none ((x.property.2 k).trans (le_of_not_gt h)),
        List.getElem?_eq_none ((y.property.2 k).trans (le_of_not_gt h))]
  apply Subtype.ext
  rcases x with ⟨⟨_,_,_⟩,_⟩
  rcases y with ⟨⟨_,_,_⟩,_⟩
  simp only at a hv b
  subst_vars
  rfl

def pageFor (c : Program) (n : ℕ) (x : Source) : Option Page :=
  (TM2.step tr x).map fun y => (panel c n x.stk x,panel c n x.stk y)

def pages (c : Program) (n : ℕ) : Book :=
  let _ := Fintype.ofFinite (Small c n)
  (Finset.univ : Finset (Small c n)).toList.filterMap (fun x => pageFor c n x.val)

theorem page_mem {c : Program} {n : ℕ} {p : Page} :
    p ∈ pages c n ↔ ∃ x : Source, Valid c x ∧ (∀ k, (x.stk k).length ≤ n) ∧
      ∃ y ∈ TM2.step tr x, (panel c n x.stk x,panel c n x.stk y) = p := by
  simp only [pages,List.mem_filterMap,Finset.mem_toList,Finset.mem_univ,true_and,
    pageFor,Option.map_eq_some_iff,Option.mem_def]
  constructor
  · rintro ⟨x,h⟩
    exact ⟨x.val,x.property.1,x.property.2,h⟩
  · rintro ⟨x,h,k,g⟩
    exact ⟨⟨x,h,k⟩,g⟩

theorem valid_next {c : Program} {x y : Source} (h : Valid c x) (m : y ∈ TM2.step tr x) :
    Valid c y := by
  let : Inhabited Λ' := ⟨trNormal c Cont'.halt⟩
  exact TM2.step_supports tr (tr_supports c Cont'.halt) m h

def width (c : Program) := (table c).sup fun l => cost (tr l)
def compile (c : Program) := pages c (width c)

theorem extend_step {c : Program} {x y : Source} (v : Valid c x) (step : y ∈ TM2.step tr x)
    (b : Words) (h : ∀ k, b k ≠ [] → width c ≤ (x.stk k).length) :
    TM2.step tr (restore x b) = some (restore y b) := by
  rcases x with ⟨_|l,t,w⟩
  · cases step
  have m : l ∈ table c := Finset.some_mem_insertNone.mp v
  have g : cost (tr l) ≤ width c := Finset.le_sup (f := fun l => cost (tr l)) m
  have eq : TM2.stepAux (tr l) t w = y := Option.some.inj step
  subst y
  exact congrArg some (window (tr l) t w b (fun k a => g.trans (h k a)))

theorem sound {c : Program} {x : Source} {p : Page}
    (m : p ∈ compile c) (h : Fits p (showRow c x)) :
    ∃ y ∈ TM2.step tr x, copy p (showRow c x) = showRow c y := by
  obtain ⟨s,v,_,t,step,rfl⟩ := page_mem.mp m
  obtain ⟨b,rfl,g⟩ := match_panel v h
  exact ⟨_,extend_step v step b g,(restore_page c _ s t b g).2⟩

theorem complete {c : Program} {x y : Source} (v : Valid c x) (step : y ∈ TM2.step tr x) :
    ∃ p ∈ compile c, Fits p (showRow c x) := by
  let n := width c
  let s : Source := ⟨x.l,x.var,fun k => (x.stk k).take n⟩
  let b : Words := fun k => (x.stk k).drop n
  have eq : restore s b = x := by
    have e : join s.stk b = x.stk := by funext k; simp [s,b,join]
    unfold restore
    rw [e]
  have bound (k) : (s.stk k).length ≤ n := by simp [s]
  have enough (k) (ne : b k ≠ []) : n ≤ (s.stk k).length := by
    have g : n ≤ (x.stk k).length := le_of_not_ge fun u => ne (List.drop_eq_nil_of_le u)
    simp [s,g]
  have live : ∃ t ∈ TM2.step tr s, True := by
    rcases x with ⟨_|l,t,w⟩
    · cases step
    exact ⟨_,rfl,trivial⟩
  obtain ⟨t,k,_⟩ := live
  refine ⟨_,page_mem.mpr ⟨s,v,bound,t,k,rfl⟩,?_⟩
  exact eq ▸ (restore_page c n s t b enough).1

theorem compiled {c : Program} {x : Source} (v : Valid c x) :
    next (compile c) (showRow c x) = (TM2.step tr x).map (showRow c) := by
  cases e : next (compile c) (showRow c x) with
  | some r =>
    obtain ⟨p,m,h,rfl⟩ := next_some e
    obtain ⟨y,g,eq⟩ := sound m h
    rw [Option.mem_def.mp g,eq]; rfl
  | none =>
    cases h : TM2.step tr x with
    | none => rfl
    | some y =>
      obtain ⟨p,m,k⟩ := complete v h
      exact ((next_none ..).mp e p m k).elim

end ReasonComputation
