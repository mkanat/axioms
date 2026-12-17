import ReasonProblem.Continuum.Line
import ReasonProblem.Interpret.Ratio

/-! Rational notation in the proof. Equal ratios can have distinct
addresses. Agreement there follows from the rules on answers. -/
namespace ReasonProblem.Continuum
open Current Continuum.Order

def spelled (q : Request) : Numbers.Ratio :=
  ⟨⟨q.credit,q.debit⟩,q.den,Nat.succ_pos _⟩

def val (q : Request) := Numbers.value (spelled q)
def ask (r : ℚ) : Request :=
  ⟨(Numbers.record r.num).credit,(Numbers.record r.num).debit,standard.symm (r.den-1)⟩

@[simp] theorem read_back (r : ℚ) : val (ask r) = r := by
  have h := r.den_pos
  simp only [val,spelled,ask,Numbers.value,Request.den,standard_next,
    Equiv.apply_symm_apply]
  change (Numbers.net (Numbers.record r.num) : ℚ) / ((r.den-1).succ : ℚ) = r
  rw [Numbers.net_record,show (r.den-1).succ = r.den by omega,Rat.num_div_den]

theorem cross (p q : Request) : p.lt q ↔ val p < val q := by
  rw [val,val,Numbers.less,Request.lt,Interpret.lt_numbers]
  simp only [Numbers.net,Numbers.scale,spelled,Request.side,
    standard_plus,standard_times]
  omega

theorem weaken {p q : Request} {x : Number} (e : val p ≤ val q) (h : x.yes q) :
    x.yes p := by
  obtain ⟨r,k,m⟩ := x.ok.further q h
  exact x.ok.lower p r ((cross p r).mpr (lt_of_le_of_lt e ((cross q r).mp k))) m

def below (x : Number) (r : ℚ) := x.yes (ask r)

theorem spellings (x : Number) (q : Request) : below x (val q) ↔ x.yes q :=
  ⟨fun h => weaken (q := ask _) (read_back _).ge h,fun h => weaken (read_back _).le h⟩

theorem down {p q : ℚ} {x : Number} (e : p ≤ q) (h : below x q) : below x p :=
  weaken (by simpa using e) h

theorem further {p : ℚ} {x : Number} (e : below x p) :
    ∃ r : ℚ, p < r ∧ below x r := by
  obtain ⟨q,k,m⟩ := x.ok.further _ e
  exact ⟨_,by simpa using (cross _ _).mp k,(spellings _ _).mpr m⟩

theorem comparison {a b : ℚ} {x : Number} (u : below x a) (v : ¬below x b) :
    a < b := lt_of_not_ge fun k => v (down k u)

def rat (a : ℚ) : Number where
  yes q := val q < a
  ok := {
    accepts := ⟨ask (a-1),by rw [read_back]; linarith⟩
    rejects := ⟨ask a,by rw [read_back]; exact lt_irrefl _⟩
    lower := fun p q t h => lt_trans ((cross p q).mp t) h
    further := by
      intro p h
      obtain ⟨b,u,v⟩ := exists_between h
      exact ⟨ask b,(cross _ _).mpr (by rwa [read_back]),by rwa [read_back]⟩ }

@[simp] theorem rat_below (a b : ℚ) : below (rat a) b ↔ b < a := by
  change val (ask b) < a ↔ _
  rw [read_back]

end ReasonProblem.Continuum
