import ReasonProblem.FiniteRecord.Preserve

/-! One finite format for the shares of an arbitrary participant.
The denominator is stored less one. A midpoint can be computed
without reducing any fraction. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace ReasonSpace.Paper Classical
noncomputable section
variable {n : ℕ} {J : Type} [Fintype J]

abbrev Shares (n : ℕ) := Fin n → ℕ × ℕ

def weight (q : ℕ × ℕ) : ℝ := (q.1:ℝ)/(q.2+1:ℝ)
def unpack (e : J → Fin n) (u : Shares n) (j : J) := weight (u (e j))

omit [Fintype J] in
theorem computed (e : J → Fin n) : Computed (unpack e) := by
  intro i
  have a : Computable fun u : Shares n => u (e i) :=
    Primrec.fin_app.to_comp.comp Computable.id (Computable.const _)
  apply ((Calc.nat (Computable.fst.comp a)).div_nat
    (Computable.succ.comp (Computable.snd.comp a)) (fun _ => Nat.succ_pos _)).change
  simp [unpack,weight]

theorem finite_shares (e : J ≃ Fin n) {u : W J} (h : Valid u) :
    ∃ v, unpack e v = u := by
  obtain ⟨k,g⟩ := h.count.exists
  choose m b using g
  refine ⟨fun i => ((m (e.symm i)).toNat,2^k-1),funext fun j => ?_⟩
  have t : (0:ℤ) ≤ m j := by
    have : (0:ℝ) ≤ (m j:ℝ) := (b _).symm ▸ mul_nonneg (by positivity) (h.nn _)
    exact_mod_cast this
  have eq : ((m j).toNat:ℝ) = (m j:ℝ) := by exact_mod_cast Int.toNat_of_nonneg t
  simp [unpack,weight,eq,b,mul_div_cancel_left₀]

def average (p q : ℕ × ℕ) :=
  (p.1*(q.2+1)+q.1*(p.2+1),2*(p.2+1)*(q.2+1)-1)

theorem average_ok (p q : ℕ × ℕ) :
    weight (average p q) = (weight p + weight q)/2 := by
  have d : ((2*(p.2+1)*(q.2+1)-1:ℕ):ℝ)+1 = 2*(p.2+1:ℝ)*(q.2+1:ℝ) := by
    exact_mod_cast Nat.sub_add_cancel (show 0 < 2*(p.2+1)*(q.2+1) by positivity)
  simp only [average,weight,d,Nat.cast_add,Nat.cast_mul,Nat.cast_one]
  field_simp

theorem average_computable : Primrec₂ average := by
  have a := Primrec.fst.comp (Primrec.fst (α := ℕ × ℕ) (β := ℕ × ℕ))
  have b := Primrec.succ.comp (Primrec.snd.comp (Primrec.fst (α := ℕ × ℕ) (β := ℕ × ℕ)))
  have c := Primrec.fst.comp (Primrec.snd (α := ℕ × ℕ) (β := ℕ × ℕ))
  have d := Primrec.succ.comp (Primrec.snd.comp (Primrec.snd (α := ℕ × ℕ) (β := ℕ × ℕ)))
  exact (Primrec.nat_add.comp (Primrec.nat_mul.comp a d)
    (Primrec.nat_mul.comp c b)).pair
      (Primrec.nat_sub.comp (Primrec.nat_mul.comp
        (Primrec.nat_mul.comp (Primrec.const 2) b) d) (Primrec.const 1))

def join (p q : Shares n) : Shares n := fun i => average (p i) (q i)

theorem join_computable : Primrec₂ (join (n := n)) := by
  apply Primrec.fin_curry.mpr
  exact average_computable.comp (Primrec.fin_app.comp (Primrec.fst.comp Primrec.fst) Primrec.snd)
    (Primrec.fin_app.comp (Primrec.snd.comp Primrec.fst) Primrec.snd)

def spell (t : Term (Fin n)) : Shares n :=
  t.eval join fun i j => if j = i then (1,0) else (0,0)

theorem spell_ok (t : Term (Fin n)) : unpack id (spell t) = weights t := by
  induction t with
  | point i =>
    change _ = atom i
    funext j
    by_cases h : j = i
    · subst j
      simp [unpack,spell,Term.eval,weight]
    simp [unpack,spell,Term.eval,weight,h,Ne.symm h]
  | joint u v l r =>
    change unpack id (join (spell u) (spell v)) = pair (weights u) (weights v)
    rw [← l,← r]
    funext i
    rw [pair_apply]
    exact average_ok _ _

end
end ReasonProblem.FiniteRecord
