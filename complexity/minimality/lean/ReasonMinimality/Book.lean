import ReasonMinimality.Effective

/-! An effective budget test for the actual literal book. Count applications
of next, including the first unsuccessful scan. All data encodings are the
ones used by the universality theorem. -/
noncomputable section
namespace ReasonMinimality.Book
open ReasonComputation Turing.PartrecToTM2

local instance : Fintype Letter := ⟨{.A,.B,.C,.D},by intro a; cases a <;> simp⟩
local instance : Primcodable Letter := Primcodable.ofEquiv _ (Fintype.equivFin Letter)

def slots := Fintype.equivFin Slot
def rows : Row ≃ (Fin (Fintype.card Slot) → Word) :=
  ⟨fun w i => w (slots.symm i),fun f k => f (slots k),
    by intro w; funext i; simp,by intro w; funext i; simp⟩

local instance : Primcodable Row := Primcodable.ofEquiv _ rows

theorem field (i : Slot) : Primrec (fun w : Row => w i) := by
  have h : Primrec rows := Primrec.of_equiv
  exact (Primrec.fin_app.comp h (Primrec.const (slots i))).of_eq
    (fun w => by simp [rows])

theorem assemble {α : Type} [Primcodable α] {f : α → Row}
    (fields : ∀ k, Primrec (fun a => f a k)) : Primrec f := by
  have h : Primrec (fun a => rows (f a)) := by
    apply Primrec.fin_curry.mpr
    exact (Primrec.fin_curry₁ (f := fun i a => rows (f a) i)).mpr
      (fun i => fields (slots.symm i)) |>.swap
  exact ((Primrec.of_equiv_symm (e := rows)).comp h).of_eq (fun a => rows.symm_apply_apply _)

theorem fits (p : Page) : PrimrecPred (Fits p) := by
  have one (i : Slot) : PrimrecPred (fun x : Row => p.1 i <+: x i) :=
    (Primrec.eq.comp (Primrec.const (p.1 i))
      (Primrec.list_take.comp (Primrec.const (p.1 i).length) (field i))).of_eq
      (fun _ => List.prefix_iff_eq_take.symm)
  apply ((one .first).and ((one .second).and ((one .third).and ((one .fourth).and
    ((one .fifth).and (one .sixth)))))).of_eq
  intro x
  constructor
  · rintro ⟨a,b,c,d,e,f⟩ i
    cases i <;> assumption
  · intro h
    exact ⟨h _,h _,h _,h _,h _,h _⟩

theorem drop_rest (a x : Word) : x.drop a.length = rest a x := by
  induction a generalizing x with
  | nil => rfl
  | cons l a ih => cases x <;> simp [rest,← ih]

theorem scan (b : Book) : Primrec (ReasonComputation.next b) := by
  induction b with
  | nil => exact Primrec.const none
  | cons p ps ih =>
    have h : Primrec (copy p) := by
      apply assemble
      intro i
      exact (Primrec.list_append.comp (Primrec.const (p.2 i))
        (Primrec.list_drop.comp (Primrec.const (p.1 i).length) (field i))).of_eq
          (fun w => by simp [copy,drop_rest])
    exact (Primrec.ite (fits p) (Primrec.option_some.comp h) ih).of_eq
      (fun w => by simp only [ReasonComputation.next])

/-- Generate exactly the numeral used by the comparison proof. -/
def digit (n : ℕ) : Word :=
  if n = 0 then [] else if n%2 = 0 then [.A,.C] else [.A,.D]

theorem low (n : ℕ) : raw (trNat n) = digit n ++ raw (trNat (n/2)) := by
  suffices ∀ a : Num, raw (trNum a) = digit a ++ raw (trNat ((a:ℕ)/2)) by
    simpa only [trNat,Num.to_of_nat] using this n
  intro a
  cases a with
  | zero => rfl
  | pos p =>
    cases p with
    | one => rfl
    | bit0 p =>
      have h : 0 < (p:ℕ) := PosNum.to_nat_pos p
      have eq : ((Num.pos (PosNum.bit0 p)):ℕ) = (p:ℕ)+(p:ℕ) := PosNum.cast_bit0 _
      rw [eq,show ((p:ℕ)+p)/2 = p by omega]
      simp [digit,h.ne',show ((p:ℕ)+p)%2 = 0 by omega,
        trNat,trNum,trPosNum,raw,glyph]
    | bit1 p =>
      have eq : ((Num.pos (PosNum.bit1 p)):ℕ) = (p:ℕ)+p+1 := PosNum.cast_bit1 _
      rw [eq,show ((p:ℕ)+p+1)/2 = p by omega]
      simp [digit,show ((p:ℕ)+p+1)%2 ≠ 0 by omega,
        trNat,trNum,trPosNum,raw,glyph]

def emit (s : ℕ × Word) := (s.1/2,s.2 ++ digit s.1)

theorem iterate {α : Type} [Primcodable α] {f : α → α} (h : Primrec f) :
    Primrec₂ (fun x : α => fun n : ℕ => f^[n] x) := by
  have it := Primrec.nat_rec' (Primrec.snd (α := α) (β := ℕ)) Primrec.fst
    (h := fun _ p => f p.2) (h.comp (Primrec.snd.comp Primrec.snd))
  apply it.of_eq
  rintro ⟨x,n⟩
  induction n <;> simp_all [Function.iterate_succ_apply']

theorem digits : Primrec (fun n => raw (trNat n)) := by
  have d : Primrec digit := Primrec.ite (Primrec.eq.comp Primrec.id (Primrec.const 0))
    (Primrec.const []) (Primrec.ite
      (Primrec.eq.comp (Primrec.nat_mod.comp Primrec.id (Primrec.const 2)) (Primrec.const 0))
      (Primrec.const _) (Primrec.const _))
  have e : Primrec emit := (Primrec.nat_div.comp Primrec.fst (Primrec.const 2)).pair
    (Primrec.list_append.comp Primrec.snd (d.comp Primrec.fst))
  apply (Primrec.snd.comp ((iterate e).comp (Primrec.id.pair (Primrec.const [])) Primrec.id)).of_eq
  intro n
  have enough (t : ℕ) (s : ℕ × Word) (bound : s.1 ≤ t) :
      (emit^[t] s).2 = s.2 ++ raw (trNat s.1) := by
    induction t generalizing s with
    | zero => simp [show s.1 = 0 by omega,raw]
    | succ t ih =>
      rw [Function.iterate_succ_apply,ih _ (show s.1/2 ≤ t by omega)]
      simp only [emit,List.append_assoc,← low]
  simpa using enough n (n,[]) (le_refl _)

theorem raw_append (s t : List Γ') : raw (s ++ t) = raw s ++ raw t := by
  induction s <;> simp_all [raw]

theorem input_prim (c : Program) : Primrec₂ (input c) := by
  apply assemble
  intro i
  cases i with
  | third =>
    have enc : Primrec (fun n => raw (trNat n) ++ [Letter.A,.B]) :=
      Primrec.list_append.comp digits (Primrec.const _)
    apply (Primrec.list_append.comp (enc.comp Primrec.fst)
      (Primrec.list_append.comp (enc.comp Primrec.snd) (Primrec.const [Letter.B]))).of_eq
    rintro ⟨p,n⟩
    change _ = word (trList [p,n])
    simp [word,raw_append,raw,glyph]
  | first => exact Primrec.const (input c 0 0 .first)
  | second | fourth | fifth | sixth => exact Primrec.const (word [])

def decode (w : Word) := w.foldr (fun l n =>
  if l = .A then n else if l = .B then 0 else if l = .C then n+n else n+n+1) (0 : ℕ)

theorem decode_correct (n : ℕ) : decode (word (trList [n])) = n := by
  have h (p : PosNum) : decode (word (trPosNum p ++ [.cons])) = (p : ℕ) := by
    unfold decode word
    induction p <;> simp_all [trPosNum,raw,glyph,PosNum.cast_bit0,PosNum.cast_bit1]
  have g (m : Num) : decode (word (trNum m ++ [.cons])) = (m : ℕ) := by
    cases m
    · rfl
    · exact h _
  exact (g n).trans (Num.to_of_nat n)

theorem decode_prim : Primrec decode := by
  have g : Primrec (fun z : Word × Letter × ℕ => z.2.1) := Primrec.fst.comp Primrec.snd
  have n : Primrec (fun z : Word × Letter × ℕ => z.2.2) := Primrec.snd.comp Primrec.snd
  have d := Primrec.nat_add.comp n n
  exact Primrec.list_foldr Primrec.id (Primrec.const 0)
    (h := fun (_ : Word) (p : Letter × ℕ) => if p.1 = .A then p.2 else if p.1 = .B then 0 else
      if p.1 = .C then p.2+p.2 else p.2+p.2+1)
    (Primrec.ite (Primrec.eq.comp g (Primrec.const Letter.A)) n
      (Primrec.ite (Primrec.eq.comp g (Primrec.const Letter.B)) (Primrec.const 0)
        (Primrec.ite (Primrec.eq.comp g (Primrec.const Letter.C)) d
          (Primrec.nat_add.comp d (Primrec.const 1)))))

def tick (b : Book) (s : Row × Bool) : Row × Bool :=
  (ReasonComputation.next b s.1).casesOn (s.1,true) (fun y => (y,false))

theorem tick_prim (b : Book) : Primrec (tick b) :=
  (Primrec.option_casesOn ((scan b).comp Primrec.fst)
    (Primrec.fst.pair (Primrec.const true))
    (g := fun _ y => (y,false)) (Primrec.snd.pair (Primrec.const false)))

def check (c : Program) (a : Request) : Option ℕ :=
  let s := (tick (compile c))^[a.2.2] (input c a.1 a.2.1,false)
  if s.2 then some (decode (s.1 .third)) else none

theorem effective (c : Program) : Primrec (check c) := by
  have r : Primrec (fun z : Request => (tick (compile c))^[z.2.2] (input c z.1 z.2.1,false)) :=
    (iterate (tick_prim (compile c))).comp
      (((input_prim c).comp Primrec.fst (Primrec.fst.comp Primrec.snd)).pair (Primrec.const false))
      (Primrec.snd.comp Primrec.snd)
  exact Primrec.ite (Primrec.eq.comp (Primrec.snd.comp r) (Primrec.const true))
    (Primrec.option_some.comp (decode_prim.comp ((field .third).comp (Primrec.fst.comp r))))
    (Primrec.const none)

def after (b : Book) (x : Row) (t : ℕ) := (tick b)^[t] (x,false)

theorem again (b : Book) (x : Row) (t : ℕ) : after b x (t+1) = tick b (after b x t) :=
  Function.iterate_succ_apply' _ _ _

theorem sound (b : Book) (x : Row) (t : ℕ) :
    Relation.ReflTransGen (fun u v => ReasonComputation.next b u = some v) x (after b x t).1 ∧
    ((after b x t).2 = true → ReasonComputation.next b (after b x t).1 = none) := by
  induction t with
  | zero => exact ⟨.refl,by simp [after]⟩
  | succ t ih =>
    rw [again,tick]
    cases e : ReasonComputation.next b (after b x t).1 with
    | none => exact ⟨ih.1,fun _ => e⟩
    | some y => exact ⟨ih.1.tail e,by simp⟩

theorem complete {b : Book} {x y : Row} (h : Result b x y) :
    ∃ t, after b x t = (y,true) := by
  obtain ⟨path,stop⟩ := h
  have reach : ∃ t, after b x t = (y,false) := by
    clear stop
    induction path with
    | refl => exact ⟨0,rfl⟩
    | tail _ e ih =>
      obtain ⟨t,eq⟩ := ih
      exact ⟨t+1,by rw [again,eq,tick]; simp [e]⟩
  obtain ⟨t,eq⟩ := reach
  exact ⟨t+1,by rw [again,eq,tick]; simp [stop]⟩

theorem frozen {b : Book} {x : Row} {t u : ℕ} (le : t ≤ u) (h : (after b x t).2 = true) :
    after b x u = after b x t := by
  induction le with
  | refl => rfl
  | step _ ih =>
    rw [again,ih,tick,(sound b x t).2 h]
    exact Prod.ext rfl h.symm

def scans (c : Program) : Model where
  observe := check c
  effective := (effective c).to_comp
  stable := by
    intro p n t u y le e
    unfold check at e ⊢
    change (if (after (compile c) (input c p n) t).2 then
      some (decode ((after (compile c) (input c p n) t).1 .third)) else none) = some y at e
    split at e
    · rename_i h
      exact (show (if (after (compile c) (input c p n) u).2 then
        some (decode ((after (compile c) (input c p n) u).1 .third)) else none) = some y by
          rw [frozen le h,ite_eq_left h]; exact e)
    · cases e

theorem observed (c : Program) (p n t : ℕ) :
    (scans c).observe (p,n,t) =
      if (after (compile c) (input c p n) t).2 then
        some (decode ((after (compile c) (input c p n) t).1 .third)) else none := rfl

theorem correct {c : Program} (hc : Interprets c) (p n : ℕ) :
    (scans c).run p n = interpret p n := by
  apply Part.ext
  intro y
  rw [result]
  constructor
  · rintro ⟨t,h⟩
    rw [observed] at h
    split at h
    · rename_i yes
      have ok := sound (compile c) (input c p n) t
      obtain ⟨m,hm,eq⟩ := (execute hc p n _).mp ⟨ok.1,ok.2 yes⟩
      rw [← eq] at h
      change some (decode (word (trList [m]))) = some y at h
      rw [decode_correct] at h
      exact Option.some.inj h ▸ hm
    · cases h
  · intro h
    obtain ⟨t,ht⟩ := complete ((execute hc p n (output c y)).mpr ⟨y,h,rfl⟩)
    refine ⟨t,?_⟩
    rw [observed,ht]
    exact congrArg some (decode_correct y)

theorem universal_scans {c : Program} (hc : Interprets c) : Universal (scans c) :=
  ⟨id,Computable.id,correct hc⟩

/-- The same universal book supports both sides of the comparison. -/
theorem book_bounds :
    ∃ c : Program, Interprets c ∧
      (∀ S : Model, ∃ tr g, Computable tr ∧ Computable g ∧ Implements S (scans c) tr ∧
        ∀ p n t y, S.observe (p,n,t) = some y →
          (scans c).observe (tr p,n,g (p,n,t)) = some y) ∧
      (∃ (f : ℕ → ℕ), Computable f ∧ (∀ n, f n = 0 ∨ f n = 1) ∧
        (∃ p, Computes (scans c) p f) ∧
        ∀ p, Computes (scans c) p f → ∀ k r, ∃ n ≥ r,
          (scans c).observe (p,n,(n+2)^k) = none) := by
  obtain ⟨c,h⟩ := fixed_table
  have u := universal_scans h
  refine ⟨c,h,fun S => ?_,?_⟩
  · obtain ⟨tr,ct,ok⟩ := translate S _ u
    obtain ⟨g,cg,e⟩ := overhead ct ok
    exact ⟨tr,g,ct,cg,ok,e⟩
  · have cf := escape_effective (scans c) polynomial_budgets
    exact ⟨_,cf,bit _ _,realized u cf,fun _ good => missed good⟩

end ReasonMinimality.Book
