import ReasonProblem.Coding.Congruence

/-! Simultaneously assign a finite row of remainders. We construct
each correction by multiplication. There is no division instruction. -/
namespace ReasonProblem.Digits
open Current Arithmetic Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {a b c d x y z m k i j n : Count}

/-- Choose one scale larger than every requested digit and divisible
by all the positive gaps that can occur. -/
def Covers (b n : Count) := ∀ d, next d ≤ₙ n → ∃ r, next d *ₙ r = b

theorem cover (f : Count → Count) (n : Count) :
    ∃ b, Covers b n ∧ zero <ₙ b ∧ ∀ i, i <ₙ n → f i <ₙ b := by
  refine Attach.every (fun n => ∃ b, Covers b n ∧ zero <ₙ b ∧ ∀ i, i <ₙ n → f i <ₙ b)
    ⟨next zero,fun i h => (not_lt_zero _ h).elim,before _,fun i h => (not_lt_zero _ h).elim⟩ ?_ n
  rintro i ⟨b,w,pos,h⟩
  obtain ⟨y,rfl⟩ := pos
  let b := next y
  let c := next (f i) *ₙ next i
  have grow : b ≤ₙ b *ₙ c := Le.grow b (i +ₙ f i *ₙ next i)
  refine ⟨b *ₙ c,?_,((first _).raise.chain grow),?_⟩
  · intro j t
    rcases t.lower.cases with rfl|l
    · exact ⟨b *ₙ next (f j),by unfold c; rw [rotate,commute_times (next j)]⟩
    obtain ⟨r,e⟩ := w _ l
    exact ⟨r *ₙ c,by rw [← regroup_times,e]; rfl⟩
  intro j k
  rcases (lt_next.mp k).cases with rfl|l
  · exact (Le.grow (next (f j)) j).chain (Le.grow_left c y)
  exact (h _ l).then_le grow

def modulus (b i : Count) := next (next i *ₙ b)
def At (b x i v : Count) := v <ₙ b ∧ Matches (modulus b i) x v

theorem At.unique {u v : Count} (e : At b x i u) (k : At b x i v) : u = v :=
  (e.2.reverse.chain k.2).least (e.1.then_le ((Le.grow_left _ _).chain (le_next _)))
    (k.1.then_le ((Le.grow_left _ _).chain (le_next _)))

theorem gap {r : Count} (e : next j +ₙ r = i) :
    modulus b j +ₙ next r *ₙ b = modulus b i := by
  rw [← e]
  unfold modulus
  rw [step_plus,← distribute,move,step_plus]

theorem correction (h : Covers b n) (hi : i ≤ₙ n) (hj : j <ₙ i) :
    ∃ z, Matches (modulus b i) z (next zero) ∧ Matches (modulus b j) z zero := by
  obtain ⟨r,e⟩ := hj
  have small : next r ≤ₙ i := (le_sum_right j (next r)).chain (by rw [move,← step_plus,e]; exact le_self _)
  obtain ⟨s,t⟩ := h r (small.chain hi)
  let m := modulus b i
  let w := s *ₙ (next i *ₙ next i)
  have v : Matches m (modulus b j +ₙ next r *ₙ b) zero := by
    rw [gap e]
    exact Matches.full _
  have u : Matches m (next r *ₙ b *ₙ w) (next zero) := by
    unfold w
    rw [shuffle,t,← regroup_times b b,shuffle,commute_times b (next i)]
    exact Matches.square _
  refine ⟨modulus b j *ₙ modulus b j *ₙ (w *ₙ w),?_,?_⟩
  · apply (v.opposite.scale _).chain
    rw [shuffle]
    have g := u.mul u
    rw [times_one] at g
    exact g
  exact ((Matches.full _).scale _).scale _

end ReasonProblem.Digits

namespace ReasonProblem.Digits
open Current Arithmetic Quantity CollectionOrderSyntax
variable {b n i : Count}

theorem selector (h : Covers b n) (hi : i ≤ₙ n) :
    ∃ z, Matches (modulus b i) z (next zero) ∧
      ∀ j, j <ₙ i → Matches (modulus b j) z zero := by
  have part : ∀ t, t ≤ₙ i → ∃ z, Matches (modulus b i) z (next zero) ∧
      ∀ j, j <ₙ t → Matches (modulus b j) z zero := by
    refine Attach.every (fun t => t ≤ₙ i → ∃ z, Matches (modulus b i) z (next zero) ∧
      ∀ j, j <ₙ t → Matches (modulus b j) z zero)
      (fun _ => ⟨_,Matches.same _ _,fun j v => (not_lt_zero _ v).elim⟩) ?_
    intro t ih ht
    obtain ⟨x,f,g⟩ := ih ((le_next _).chain ht)
    obtain ⟨y,a,c⟩ := correction h hi ht
    refine ⟨x *ₙ y,?_,?_⟩
    · have p := f.mul a
      rw [times_one] at p
      exact p
    intro j v
    rcases (lt_next.mp v).cases with rfl|e
    · rw [commute_times]
      exact c.scale _
    exact (g _ e).scale _
  exact part i (le_self i)

theorem row (f : Count → Count) (n : Count) :
    ∃ b x, ∀ i, i <ₙ n → At b x i (f i) := by
  obtain ⟨b,w,_,fits⟩ := cover f n
  refine ⟨b,?_⟩
  have part : ∀ k, k ≤ₙ n → ∃ x, ∀ i, i <ₙ k → At b x i (f i) := by
    refine Attach.every (fun k => k ≤ₙ n → ∃ x, ∀ i, i <ₙ k → At b x i (f i))
      (fun _ => ⟨zero,fun j v => (not_lt_zero _ v).elim⟩) ?_
    intro i ih hi
    have bound := (le_next i).chain hi
    obtain ⟨x,t⟩ := ih bound
    obtain ⟨z,h,g⟩ := selector w bound
    let m := next i *ₙ b
    let a := m *ₙ x +ₙ f i
    refine ⟨x +ₙ z *ₙ a,?_⟩
    intro j v
    refine ⟨fits j (v.then_le hi),?_⟩
    rcases (lt_next.mp v).cases with rfl|l
    · have e := (Matches.same _ x).add (h.scale a)
      rw [one_times] at e
      apply e.chain
      unfold a
      rw [← regroup,← step_times]
      exact ((Matches.full _).scale x).plus_right _
    have e := (Matches.same _ x).add ((g j l).scale a)
    rw [begin_times,end_plus] at e
    exact e.chain (t j l).2
  exact part n (le_self _)

end ReasonProblem.Digits
