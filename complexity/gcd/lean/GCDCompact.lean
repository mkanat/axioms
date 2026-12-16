import ReasonGCD

/-! Arithmetic execution of the anchored four-helper construction, §6.6.
The proof indices count successful doublings. The physical tests use
distances to X and to the current scale. A zero remainder ends the run. -/
namespace ReasonGCD.Compact

structure Result where
  value : ℕ
  reads : ℕ
  places : ℕ
  deriving Repr

def Result.charge (a : Result) (r p : ℕ) : Result :=
  ⟨a.value, a.reads + r, a.places + p⟩

/-- Descend from scale 2^(k+1) s. The sign of twice b minus the
scale is already known. Never halve onto b or reflect onto s. -/
def down (s : ℕ) : ℕ → ℕ → Result
  | 0, b => if s < b then ⟨2*s-b, 1, 1⟩ else ⟨b, 1, 0⟩
  | k+1, b =>
    let z := 2^(k+1)*s
    if z < b then
      if 2*z-b = s then ⟨0, 2, 1⟩
      else if 2*(2*z-b) = z then ⟨0, 3, 2⟩
      else (down s k (2*z-b)).charge 3 2
    else if 2*b = z then ⟨0, 2, 1⟩
    else (down s k b).charge 2 1

theorem half_dvd (s k b : ℕ) (h : 2*b = 2^(k+1)*s) : s ∣ b := by
  have : 2^(k+1)*s = 2*(2^k*s) := by ring
  rw [show b = 2^k*s by omega]
  exact dvd_mul_left _ _

theorem down_ok (s k b : ℕ) (pos : 0 < s) (hb : 0 < b)
    (upper : b < 2^(k+1)*s) (free : b ≠ s) (vacant : 2*b ≠ 2^(k+1)*s) :
    let a := down s k b
    a.value < s ∧ Nat.gcd s a.value = Nat.gcd s b ∧
    a.reads ≤ 3*k+1 ∧ a.places ≤ 2*k+1 := by
  induction k generalizing b with
  | zero =>
    simp only [zero_add, pow_one] at upper
    rw [down]
    split
    · exact ⟨by dsimp; omega, reflection (dvd_refl _) upper, by simp, by simp⟩
    · exact ⟨by dsimp; omega, rfl, by simp, by simp⟩
  | succ k ih =>
    let z := 2^(k+1)*s
    rw [show 2^(k+1+1)*s = 2*z by unfold z; ring] at upper vacant
    rw [down]
    dsimp only
    split
    next hi =>
      have eq := reflection (s := s) (y := z) (dvd_mul_left _ _) upper
      obtain ⟨lo,lt⟩ := fold_inside hi upper
      split
      next tie =>
        rw [tie, Nat.gcd_self] at eq
        exact ⟨pos, by simpa using eq, by dsimp; omega, by dsimp; omega⟩
      next ne =>
        split
        next mid =>
          rw [Nat.gcd_eq_left (half_dvd s k _ mid)] at eq
          exact ⟨pos, by simpa using eq, by dsimp; omega, by dsimp; omega⟩
        next away =>
          obtain ⟨a,c,r,p⟩ := ih _ lo lt ne away
          exact ⟨a, c.trans eq, by dsimp [Result.charge]; omega,
            by dsimp [Result.charge]; omega⟩
    next low =>
      split
      next mid =>
        exact ⟨pos, by simp [Nat.gcd_eq_left (half_dvd s k _ mid)],
          by dsimp; omega, by dsimp; omega⟩
      next away =>
        obtain ⟨a,c,r,p⟩ := ih b hb (by change b < z; omega) free away
        exact ⟨a, c, by dsimp [Result.charge]; omega, by dsimp [Result.charge]; omega⟩

/-- k indexes the first trial at which the next doubling would reach or
pass b. The recursive search only compares twice the current scale to b. -/
def top (s b : ℕ) : ℕ :=
  if h : 0 < s then Nat.find (show ∃ k : ℕ, b ≤ 2*(2^(k+1)*s) from by
    refine ⟨b, ?_⟩
    have := Nat.lt_two_pow_self (n := b+1)
    have := Nat.mul_le_mul_left (2^(b+1)) h
    omega)
  else 0

theorem top_ok (s b : ℕ) (pos : 0 < s) (far : 2*s < b) :
    let y := 2^(top s b+1)*s
    y < b ∧ b ≤ 2*y ∧ ∀ i < top s b, 2*(2^(i+1)*s) < b := by
  unfold top
  rw [dite_eq_left pos]
  generalize_proofs h
  have earlier : ∀ i < Nat.find h, 2*(2^(i+1)*s) < b :=
    fun i hi => lt_of_not_ge (Nat.find_min h hi)
  refine ⟨?_, Nat.find_spec h, earlier⟩
  cases e : Nat.find h with
  | zero => simpa using far
  | succ i =>
    have := earlier i (by omega)
    rw [show 2^(i+1+1)*s = 2*(2^(i+1)*s) by ring]
    exact this

def climb (s b k : ℕ) : Result :=
  let y := 2^(k+1)*s
  let z := 2^k*s
  if 2*y = b then ⟨0, k+1, k+1⟩
  else if 2*y-b = z then ⟨0, k+2, k+1⟩
  else if 2*y-b = s then ⟨0, k+3, k+1⟩
  else (down s k (2*y-b)).charge (k+2+min k 1) (k+2)

/-- The optional midpoint is the one left by a short subtraction. -/
def phase (s b : ℕ) (middle : Bool) : Result :=
  if 2*s = b then ⟨0, 1, 0⟩
  else if b < 2*s then ⟨b-s, 1, 2⟩
  else if middle && b == 3*s then ⟨0, 2, 0⟩
  else (climb s b (top s b)).charge (if middle then 2 else 1) 0

def Progress (s b : ℕ) (a : Result) : Prop :=
  a.value < s ∧ Nat.gcd s a.value = Nat.gcd s b ∧
  ∃ i : ℕ, 0 < i ∧ 2^i * max 1 a.value ≤ b ∧ a.reads ≤ 6*i ∧ a.places ≤ 3*i ∧ (2*s ≤ b → 2^i*s ≤ b)

theorem phase_ok (s b : ℕ) (middle : Bool) (pos : 0 < s) (lt : s < b) :
    Progress s b (phase s b middle) := by
  unfold phase
  split
  next tie =>
    refine ⟨pos, ?_, 1, by decide, by simp; omega, by decide, by decide, by simp⟩
    simp [← tie, Nat.gcd_eq_left (dvd_mul_left s 2)]
  next ne =>
    split
    next near =>
      exact ⟨by dsimp; omega, Nat.gcd_sub_self_right lt.le, 1, by decide,
        by simp; omega, by simp, by simp, by omega⟩
    next far =>
      split
      next hit =>
        simp only [Bool.and_eq_true, beq_iff_eq] at hit
        refine ⟨pos, ?_, 1, by decide, by simp; omega, by decide, by decide, by simp⟩
        simp [hit.2, Nat.gcd_eq_left (dvd_mul_left s 3)]
      next =>
        obtain ⟨low,high,_⟩ := top_ok s b pos (by omega)
        generalize top s b = k at *
        let y := 2^(k+1)*s
        have bound : 2^(k+1) ≤ b := by
          have := Nat.mul_le_mul_left (2^(k+1)) pos
          omega
        have reads : (if middle then 2 else 1 : ℕ) ≤ 2 := by split <;> decide
        unfold climb
        dsimp only
        split
        next tie =>
          have dvd : s ∣ b := by
            rw [← tie]; exact dvd_mul_of_dvd_right (dvd_mul_left _ _) _
          exact ⟨pos, by simp [Result.charge, Nat.gcd_eq_left dvd], k+1, by omega,
            by simpa [Result.charge] using bound, by dsimp [Result.charge]; omega,
            by dsimp [Result.charge]; omega, fun _ => low.le⟩
        next miss =>
          have strict : b < 2*y := by unfold y; omega
          have eq := reflection (s := s) (y := y) (dvd_mul_left _ _) strict
          obtain ⟨lo,hi⟩ := fold_inside low strict
          split
          next tie =>
            rw [tie, Nat.gcd_eq_left (dvd_mul_left s (2^k))] at eq
            exact ⟨pos, by simpa [Result.charge] using eq, k+1, by omega,
              by simpa [Result.charge] using bound, by dsimp [Result.charge]; omega,
              by dsimp [Result.charge]; omega, fun _ => low.le⟩
          next notPrev =>
            split
            next tie =>
              rw [tie, Nat.gcd_self] at eq
              exact ⟨pos, by simpa [Result.charge] using eq, k+1, by omega,
                by simpa [Result.charge] using bound, by dsimp [Result.charge]; omega,
                by dsimp [Result.charge]; omega, fun _ => low.le⟩
            next notS =>
              have free : 2*(2*y-b) ≠ y := by
                have : y = 2*(2^k*s) := by unfold y; ring
                change 2*y-b ≠ 2^k*s at notPrev
                omega
              obtain ⟨a,g,r,p⟩ := down_ok s k _ pos lo hi notS free
              exact ⟨a, g.trans eq, k+1, by omega,
                (Nat.mul_le_mul_left _ (max_le pos a.le)).trans low.le,
                by dsimp [Result.charge]; omega, by dsimp [Result.charge]; omega, fun _ => low.le⟩

/-- A recursive execution on ordered arms. The recursion is on the larger
length in proof units. No counter is part of the prescription. -/
def loop (s b : ℕ) (middle : Bool) : Result :=
  let a := phase s b middle
  if s < b ∧ a.value ≠ 0 then
    (loop a.value s (decide (b < 2*s))).charge a.reads a.places
  else ⟨s, a.reads, a.places⟩
termination_by b

theorem loop_ok (s b : ℕ) (middle : Bool) (pos : 0 < s) (lt : s < b)
    (n : ℕ) (budget : s*b ≤ 2^n) :
    let a := loop s b middle
    a.value = Nat.gcd s b ∧ a.reads ≤ 6*n ∧ a.places ≤ 3*n := by
  induction b using Nat.strong_induction_on generalizing s middle n with
  | ind b ih =>
    rw [loop]
    obtain ⟨small,g,i,_,drop,r,p,_⟩ := phase_ok s b middle pos lt
    have v : 2^i ≤ b :=
      (Nat.le_mul_of_pos_right _ (by omega : 0 < max 1 (phase s b middle).value)).trans drop
    have bound := v.trans ((Nat.le_mul_of_pos_left b pos).trans budget)
    have le := (Nat.pow_le_pow_iff_right (by decide : 1 < (2:ℕ))).mp bound
    dsimp only
    split
    next h =>
      have step : (phase s b middle).value * s ≤ 2^(n-i) := by
        apply Nat.le_of_mul_le_mul_left _ (show 0 < 2^i by positivity)
        rw [← pow_add, Nat.add_sub_of_le le]
        calc
          _ = (2^i * (phase s b middle).value) * s := by ring
          _ ≤ b*s := Nat.mul_le_mul_right _
            ((Nat.mul_le_mul_left _ (le_max_right _ _)).trans drop)
          _ ≤ _ := by rwa [Nat.mul_comm]
      obtain ⟨answer,reads,places⟩ :=
        ih s lt _ (decide (b < 2*s)) (Nat.pos_of_ne_zero h.2) small _ step
      exact ⟨answer.trans ((Nat.gcd_comm _ _).trans g),
        by dsimp [Result.charge]; omega, by dsimp [Result.charge]; omega⟩
    next h =>
      have z : (phase s b middle).value = 0 := by omega
      rw [z, Nat.gcd_zero_right] at g
      exact ⟨g, r.trans (by omega), p.trans (by omega)⟩

def run (p q : ℕ) : Result :=
  let s := min p q
  let b := max p q
  if s = b then ⟨s, 1, 0⟩
  else (loop s b false).charge 1 (if 2*s = b then 0 else 1)

theorem run_ok (p q : ℕ) (hp : 0 < p) (hq : 0 < q) :
    let n := Nat.log 2 (p*q) + 1
    let a := run p q
    a.value = Nat.gcd p q ∧ a.reads ≤ 6*n+1 ∧ a.places ≤ 3*n+1 ∧
    a.reads + 2*a.places + 4 ≤ 12*n+7 := by
  have lt := Nat.lt_pow_succ_log_self (by decide : 1 < (2:ℕ)) (p*q)
  have mul : min p q * max p q = p*q := by
    rcases le_total p q with h|h
    · rw [min_eq_left h, max_eq_right h]
    · rw [min_eq_right h, max_eq_left h, Nat.mul_comm]
  have eq : Nat.gcd (min p q) (max p q) = Nat.gcd p q := by
    rcases le_total p q with h|h
    · rw [min_eq_left h, max_eq_right h]
    · rw [min_eq_right h, max_eq_left h, Nat.gcd_comm]
  unfold run
  dsimp only
  split
  next same =>
    rw [same, Nat.gcd_self] at eq
    dsimp
    omega
  next diff =>
    obtain ⟨g,r,k⟩ := loop_ok (min p q) (max p q) false (by omega) (by omega)
      (Nat.log 2 (p*q) + 1) (by rw [mul]; exact lt.le)
    dsimp [Result.charge]
    exact ⟨g.trans eq, by omega, by split <;> omega, by split <;> omega⟩

/-- A target can always be assigned without moving any of the three
active helpers. A role held by a protected input can simply be omitted. -/
theorem spare (live : Finset (Fin 4)) (size : live.card ≤ 3) :
    ∃ i : Fin 4, i ∉ live := by
  obtain ⟨i,_,hi⟩ := Finset.exists_mem_notMem_of_card_lt_card
    (s := live) (t := Finset.univ) (by simp; omega)
  exact ⟨i,hi⟩

/-- Twice the coordinates of the near-step placements, so odd b is allowed. -/
theorem near_free (s b : ℕ) (lt : s < b) (near : b < 2*s) :
    0 < 2*(b-s) ∧ 2*(b-s) < b ∧ b < 2*s ∧ 2*s < 2*b ∧
    2*b - 2*s = 2*(b-s) ∧ b = s+(b-s) := by omega

/-- The only interior spare at phase entry can block doubling only
on the 1:3 input. It cannot block a near step. -/
theorem middle_free (s b : ℕ) (pos : 0 < s) (lt : s < b) :
    b < s+b ∧ s+b < 2*b ∧ (4*s = s+b ↔ b = 3*s) ∧
    (b = 3*s → Nat.gcd s b = s) := by
  refine ⟨by omega, by omega, by omega, ?_⟩
  intro h
  rw [h, Nat.gcd_eq_left (dvd_mul_left _ _)]

theorem top_sign (y b z : ℕ) (prev : 2*z = y) (lt : y < b) (hi : b < 2*y) :
    (y-z = b-y ↔ 2*y-b = z) ∧ (y-z > b-y ↔ 2*(2*y-b) > y) ∧
    0 < 2*y-b ∧ 2*y-b < y := by omega

/-- After a fold the available adjacent intervals have lengths r and
s-r. A near step leaves r and s. Include the first orientation read in
each call. The next orientation already pays for the near-step test. -/
def other (s b r : ℕ) : ℕ := if b < 2*s then s else s-r

theorem next_sum (s b r : ℕ) (lt : s < b) (hr : r < s) :
    0 < other s b r ∧ r + other s b r < s+b := by
  unfold other
  split <;> omega

def hybrid (s b : ℕ) : Result :=
  if s = b then ⟨s, 1, 0⟩ else
  let a := phase s b false
  let t := other s b a.value
  if h : a.value = 0 ∨ s ≥ b ∨ a.value ≥ s then
    ⟨s, a.reads+1, a.places+1⟩
  else
    let tail := hybrid (min a.value t) (max a.value t)
    if b < 2*s then tail.charge 1 1 else tail.charge (a.reads+1) (a.places+1)
termination_by s+b
decreasing_by
  rw [min_add_max]
  exact (next_sum s b a.value (by omega) (by omega)).2

theorem hybrid_ok (s b : ℕ) (pos : 0 < s) (ordered : s ≤ b) (n : ℕ)
    (budget : (s+b)^2 ≤ 2^n) :
    let a := hybrid s b
    a.value = Nat.gcd s b ∧ a.reads ≤ 7*n+1 ∧ a.places ≤ 4*n := by
  induction n using Nat.strong_induction_on generalizing s b with
  | ind n ih =>
    rw [hybrid]
    split
    next eq => simp [eq]
    next ne =>
      have lt : s < b := by omega
      obtain ⟨small,g,i,ip,drop,r,p,wide⟩ := phase_ok s b false pos lt
      have v : 2^i ≤ b :=
        (Nat.le_mul_of_pos_right _ (by omega : 0 < max 1 (phase s b false).value)).trans drop
      have le : i ≤ n := (Nat.pow_le_pow_iff_right (by decide : 1 < (2:ℕ))).mp
        (v.trans ((show b ≤ (s+b)^2 by nlinarith).trans budget))
      dsimp only
      split
      next h =>
        have z : (phase s b false).value = 0 := by omega
        rw [z,Nat.gcd_zero_right] at g
        exact ⟨g, by dsimp; omega, by dsimp; omega⟩
      next h =>
        let a := (phase s b false).value
        let t := other s b a
        have apos : 0 < a := by unfold a; omega
        have tpos : 0 < t := (next_sum s b a lt small).1
        have gcd : Nat.gcd (min a t) (max a t) = Nat.gcd s b := by
          have eq : Nat.gcd a t = Nat.gcd s b := by
            apply Eq.trans _ g
            unfold t other
            split
            · exact Nat.gcd_comm _ _
            · rw [Nat.gcd_sub_self_right small.le]; exact Nat.gcd_comm _ _
          rcases le_total a t with h|h
          · rwa [min_eq_left h, max_eq_right h]
          · rwa [min_eq_right h, max_eq_left h, Nat.gcd_comm]
        have recur (j : ℕ) (jp : 0 < j) (jn : j ≤ n) (shrink : 2^j * (a+t)^2 ≤ (s+b)^2) :=
          ih (n-j) (by omega) (min a t) (max a t) (by omega) (by omega) (by
            rw [min_add_max]
            apply Nat.le_of_mul_le_mul_left _ (show 0 < 2^j by positivity)
            rw [← pow_add, Nat.add_sub_of_le jn]
            exact shrink.trans budget)
        split
        next near =>
          have eq : a+t = b := by
            have e : 2*s ≠ b := by omega
            simp [t,other,a,phase,near,e]; omega
          obtain ⟨ans,reads,places⟩ := recur 1 (by decide) (by omega) (by rw [eq]; nlinarith)
          unfold t a at reads places
          exact ⟨ans.trans gcd, by dsimp [Result.charge]; omega, by dsimp [Result.charge]; omega⟩
        next far =>
          have eq : a+t = s := by unfold t other; rw [ite_eq_right far]; change a < s at small; omega
          obtain ⟨ans,reads,places⟩ := recur i ip le (by
            rw [eq]
            have scale := wide (by omega)
            nlinarith [Nat.mul_le_mul_right s scale])
          unfold t a at reads places
          exact ⟨ans.trans gcd, by dsimp [Result.charge]; omega,
            by dsimp [Result.charge]; omega⟩

/-- Exact counts on ratios 1 to 2^(k+2). -/
theorem power (s k : ℕ) (pos : 0 < s) :
    run s (2^(k+2)*s) = ⟨s,k+3,k+2⟩ ∧
    hybrid s (2^(k+2)*s) = ⟨s,k+3,k+2⟩ := by
  let b := 2^(k+2)*s
  have far : 2*s < b := by
    apply Nat.mul_lt_mul_of_pos_right _ pos
    exact (show 2^1 < 2^(k+2) from Nat.pow_lt_pow_right (by decide) (by omega))
  have lt : s < b := by omega
  have level : top s b = k := by
    obtain ⟨low,high,_⟩ := top_ok s b pos far
    rw [show 2*(2^(top s b+1)*s) = 2^(top s b+2)*s by ring] at high
    have one := (Nat.pow_le_pow_iff_right (by decide : 1 < (2:ℕ))).mp
      (Nat.le_of_mul_le_mul_right high pos)
    have two := (Nat.pow_lt_pow_iff_right (by decide : 1 < (2:ℕ))).mp
      (Nat.lt_of_mul_lt_mul_right low)
    omega
  have h : phase s b false = ⟨0,k+2,k+1⟩ := by
    simp [phase,far.ne,not_lt.mpr far.le,level,climb,Result.charge,
      show 2*(2^(k+1)*s) = b by unfold b; ring]
  change run s b = _ ∧ hybrid s b = _
  constructor
  · unfold run
    rw [min_eq_left lt.le,max_eq_right lt.le]
    simp only [lt.ne, far.ne, ↓reduceIte]
    rw [loop]
    simp [h,Result.charge]
  · rw [hybrid]
    simp [lt.ne,h]

/-- Consecutive Fibonacci arms, starting with (1,2). -/
def fibArms : ℕ → ℕ × ℕ
  | 0 => (1,2)
  | k+1 => let (s,b) := fibArms k; (b,s+b)

theorem alternating (k : ℕ) :
    let (s,b) := fibArms k
    0 < s ∧ s < b ∧ hybrid s b = ⟨1,k+2,k+1⟩ ∧
      ∀ m, loop s b m = ⟨1,k+1,2*k⟩ := by
  induction k with
  | zero =>
    simp only [fibArms]
    rw [hybrid]
    refine ⟨by decide, by decide, by simp [phase], fun m => ?_⟩
    rw [loop]; simp [phase]
  | succ k ih =>
    obtain ⟨s,b,e⟩ : ∃ s b, fibArms k = (s,b) := ⟨_,_,rfl⟩
    rw [e] at ih
    obtain ⟨pos,lt,h,g⟩ := ih
    have near : s+b < 2*b := by omega
    have less : b < s+b := by omega
    have step (m) : phase b (s+b) m = ⟨s, 1, 2⟩ := by
      simp [phase, near.ne', near]
    rw [fibArms,e]
    refine ⟨by omega, less, ?_, fun m => ?_⟩
    · rw [hybrid]
      simp [step,ne_of_gt pos,not_le.mpr lt,not_le.mpr less,near,other,
        min_eq_left lt.le,max_eq_right lt.le,h,Result.charge]
    · rw [loop]
      simp [step,less,ne_of_gt pos,g,Result.charge]
      omega

/-- Lower envelope for the six measured totals in §6.8. The input
distribution and the totals themselves come from the execution check. -/
def cheapest (c w : ℝ) : Prop :=
  w ≤ 976769+79716*c ∧ w ≤ 897491+95956*c ∧ w ≤ 897669+97812*c ∧
  w ≤ 906291+95618*c ∧ w ≤ 1344339+78640*c ∧ w ≤ 2125495+119682*c

theorem prices (c : ℝ) (hc : 0 ≤ c) :
    (c ≤ 79278/16240 → cheapest c (897491+95956*c)) ∧
    (79278/16240 ≤ c → c ≤ 367570/1076 → cheapest c (976769+79716*c)) ∧
    (367570/1076 ≤ c → cheapest c (1344339+78640*c)) := by
  unfold cheapest
  constructor
  · intro h; refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith
  constructor
  · intro h k; refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith
  · intro h; refine ⟨?_,?_,?_,?_,?_,?_⟩ <;> linarith

end ReasonGCD.Compact
