import ReasonProblem.Continuum.Exact
import ReasonProblem.Continuum.Transform

/-! Exact rational questions about a nonconstant affine expression.
Two output thresholds suffice for the obstruction. -/
namespace ReasonProblem.Continuum
open Continuum.Order Request
noncomputable section

theorem diff_val (q b : Request) : val (diff q b) = val q - val b := by
  let r : Numbers.Ratio :=
    ⟨Numbers.opposite (spelled b).top,(spelled b).bottom,(spelled b).pos⟩
  have t : Numbers.value r = -val b := by simp [r,Numbers.value,val,neg_div]
  rw [sub_eq_add_neg,← t]
  have e : spelled (diff q b) = Numbers.add (spelled q) r := by
    unfold diff side
    rw [Arithmetic.commute (Current.times b.credit q.den)]
    rfl
  rw [val,e]
  exact Numbers.add_value (spelled q) r

theorem transform_val (r b q : Request) :
    val (transform r b q) = (val q - val b) * val r := by
  rw [← diff_val]
  exact Numbers.mul_value (spelled (diff q b)) (spelled r)

def Above (a b : Number) (q : ℚ) (x : Number) := (q : Number) < a*x+b

theorem affine_read {a : ℚ} (ha : 0 < a) (b : ℚ) (q : Request) (x : Number) :
    x.yes (transform (ask a⁻¹) (ask b) q) ↔ Above a b (val q) x := by
  have pos : 0 < (a : Number) := by exact_mod_cast ha
  rw [← spellings,reads_lt,transform_val,read_back,read_back,Above]
  push_cast
  rw [← div_eq_mul_inv,div_lt_iff₀ pos,mul_comm x]
  exact sub_lt_iff_lt_add

theorem reply {a : ℚ} (ha : 0 < a) (b : ℚ) (q : Request) (s : Line) :
    inspect s.val (transform (ask a⁻¹) (ask b) q) ↔ Above a b (val q) (number s) :=
  affine_read ha b q (number s)

theorem positive_slope {a b : Number} (nz : a ≠ 0)
    (h : EvidenceFor (Above a b 0)) : 0 < a := by
  apply lt_of_not_ge
  intro e
  have n := lt_of_le_of_ne e nz
  have eq : Above a b 0 = (fun x => x < -b/a) := by
    funext x
    apply propext
    rw [Above,Rat.cast_zero,lt_div_iff_of_neg n,mul_comm x]
    constructor <;> intro h' <;> linarith
  rw [eq] at h
  exact reversed _ h

theorem intercept {a : Number} (ha : 0 < a) (b : Number) (q : ℚ)
    (h : EvidenceFor (Above a b q)) : ∃ r : ℚ, (r : Number) = ((q:Number)-b)/a := by
  apply (threshold _).mp
  suffices Above a b q = (fun x => ((q:Number)-b)/a < x) by rwa [← this]
  funext x
  apply propext
  rw [Above,div_lt_iff₀ ha,mul_comm x]
  exact sub_lt_iff_lt_add.symm

theorem two {a b : Number} (nz : a ≠ 0)
    (h : EvidenceFor (Above a b 0)) (k : EvidenceFor (Above a b 1)) :
    ∃ r t : ℚ, 0 < r ∧ (r : Number) = a ∧ (t : Number) = b := by
  have ha := positive_slope nz h
  obtain ⟨u,i⟩ := intercept ha b 0 h
  obtain ⟨v,j⟩ := intercept ha b 1 k
  rw [Rat.cast_zero] at i
  rw [Rat.cast_one] at j
  have r : ((↑((v-u)⁻¹ : ℚ)) : Number) = a := by
    rw [Rat.cast_inv,Rat.cast_sub,i,j,← sub_div]
    ring_nf
    simp
  refine ⟨(v-u)⁻¹,-u*(v-u)⁻¹,by exact_mod_cast (show 0 < (↑((v-u)⁻¹ : ℚ) : Number)
    from r.symm ▸ ha),r,?_⟩
  rw [Rat.cast_mul,Rat.cast_neg,r,i]
  field_simp
  ring

theorem classification {a b : Number} (nz : a ≠ 0) :
    (∀ q, EvidenceFor (Above a b q)) ↔
      ∃ r t : ℚ, 0 < r ∧ (r : Number) = a ∧ (t : Number) = b := by
  refine ⟨fun h => two nz (h 0) (h 1),?_⟩
  rintro ⟨r,t,p,rfl,rfl⟩ q
  apply one_read (transform (ask r⁻¹) (ask t) (ask q))
  intro x
  simpa only [read_back] using affine_read p t (ask q) x

end
end ReasonProblem.Continuum
