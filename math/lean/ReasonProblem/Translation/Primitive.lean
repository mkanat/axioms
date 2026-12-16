import ReasonProblem.Translation.Pairing

/-! In the other direction, every primitive recursive numerical
function has a written program with exactly the specified action. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Instructions

def convert (f : ℕ → ℕ) (x : Count) := standard.symm (f (standard x))

theorem acts (f : ℕ → ℕ) (x : Count) : standard (convert f x) = f (standard x) :=
  standard.apply_symm_apply _

def Programs (f : ℕ → ℕ) := Nonempty (Makes .num (convert f))

theorem implemented {f : ℕ → ℕ} {g : Count → Count} (p : Makes .num g)
    (e : ∀ x, standard (g x) = f (standard x)) : Programs f :=
  ⟨p.also fun x => standard.injective ((e x).trans (acts f x).symm)⟩

def recur (f g : ℕ → ℕ) (a : Count) := Attach.recOn (convert f a)
  (fun i y => convert g (pack a (pack i y)))

theorem recur_eq (f g : ℕ → ℕ) (a : Count) : ∀ n, standard (recur f g a n) =
    Nat.rec (motive := fun _ => ℕ) (f (standard a))
      (fun i y => g (Nat.pair (standard a) (Nat.pair i y))) (standard n) := by
  apply Attach.every (fun n => standard (recur f g a n) =
    Nat.rec (motive := fun _ => ℕ) (f (standard a))
      (fun i y => g (Nat.pair (standard a) (Nat.pair i y))) (standard n))
  · exact acts _ _
  intro n ih
  have e : recur f g a (next n) = convert g (pack a (pack n (recur f g a n))) :=
    Attach.continue_at (P := fun _ => Count) _ _ _
  rw [e,acts,pack_eq,pack_eq,ih,standard_next]

def iterated {f g : ℕ → ℕ} (h : Makes .num (convert f)) (k : Makes .num (convert g)) :
    Makes .num (fun z => recur f g (firstPart z) (lastPart z)) :=
  repeatFor (s := .num) (t := .num)
    (step := fun z i a => convert g (pack (firstPart z) (pack i a)))
    sndCode (h.after fstCode)
    (k.after (packed (fstCode.after (env _ _)) (packed (Instructions.index _ _) (result _ _))))

theorem primitive {f : ℕ → ℕ} (p : Nat.Primrec f) : Programs f := by
  induction p with
  | zero => exact implemented (value .num zero) fun _ => rfl
  | succ => exact implemented (more (use .num)) fun _ => rfl
  | left => exact implemented fstCode fun x => (unpack x).1
  | right => exact implemented sndCode fun x => (unpack x).2
  | pair _ _ h k =>
    obtain ⟨a⟩ := h
    obtain ⟨b⟩ := k
    exact implemented (packed a b) fun x => by rw [pack_eq,acts,acts]
  | comp _ _ h k =>
    obtain ⟨a⟩ := h
    obtain ⟨b⟩ := k
    exact implemented (a.after b) fun x => by rw [acts,acts]
  | prec _ _ h k =>
    obtain ⟨a⟩ := h
    obtain ⟨b⟩ := k
    exact implemented (iterated a b) fun x => by
      rw [recur_eq,(unpack x).1,(unpack x).2]

theorem primitive₂ {f : ℕ → ℕ → ℕ} (p : Primrec₂ f) :
    Nonempty (Makes (.both .num .num) (fun x =>
      standard.symm (f (standard x.1) (standard x.2)))) := by
  obtain ⟨c⟩ := primitive (Primrec₂.unpaired'.mpr p)
  refine ⟨(c.after (packed (previous _ _) (last _ _))).also ?_⟩
  intro x
  unfold convert
  rw [pack_eq x.1 x.2,Nat.unpaired,Nat.unpair_pair]

end ReasonProblem.Interpret.Recursive
