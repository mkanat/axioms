import Inference.Strategy

/-! Part II. Merge sort with a three-way test. Keep the real ties, so a
sorted output certifies every comparison, including equality. -/

namespace Inference.Strategy

variable {V W Q : Type} {ask : Q → W → Ordering} {K S : Set W}
  {r : W → V → ℝ} {x y z : V} {xs ys : List V}

def Before (r : W → V → ℝ) (K : Set W) (x y : V) :=
  (∀ w ∈ K, r w x < r w y) ∨ (∀ w ∈ K, r w x = r w y)

theorem Before.restrict (h : Before r K x y) (sub : S ⊆ K) : Before r S x y :=
  h.imp (fun a w hw => a w (sub hw)) (fun a w hw => a w (sub hw))

theorem Before.trans (a : Before r K x y) (b : Before r K y z) : Before r K x z := by
  rcases a with a | a <;> rcases b with b | b
  · exact .inl fun w hw => (a w hw).trans (b w hw)
  · exact .inl fun w hw => (a w hw).trans_eq (b w hw)
  · exact .inl fun w hw => (a w hw).trans_lt (b w hw)
  · exact .inr fun w hw => (a w hw).trans (b w hw)

def Sorted (r : W → V → ℝ) (xs : List V) (K : Set W) :=
  ∃ zs : List V, zs.Perm xs ∧ zs.Pairwise (Before r K)

def Available (ask : Q → W → Ordering) (r : W → V → ℝ) :=
  ∀ x y, x ≠ y → ∃ q, ∀ w, ask q w = cmp (r w x) (r w y)

theorem heads (avail : Available ask r) (K : Set W) (x y : V) :
    Can ask (fun T => Before r T x y ∨ Before r T y x) K 1 := by
  by_cases eq : x = y
  · subst y
    exact .done (.inl (.inr fun _ _ => rfl))
  obtain ⟨q,hq⟩ := avail x y eq
  apply Can.query q
  intro a
  apply Can.done
  have h : ∀ w ∈ branch ask K q a, cmp (r w x) (r w y) = a :=
    fun w hw => (hq w).symm.trans hw.2
  cases a with
  | lt => exact .inl (.inl (by intro w hw; specialize h w hw; unfold cmp at h; grind))
  | eq => exact .inl (.inr (by intro w hw; specialize h w hw; unfold cmp at h; grind))
  | gt => exact .inr (.inl (by intro w hw; specialize h w hw; unfold cmp at h; grind))

private theorem prepend (h : Sorted r (xs ++ ys) K)
    (hx : ∀ a ∈ xs, Before r K x a) (hy : ∀ a ∈ ys, Before r K x a) :
    Sorted r (x :: (xs ++ ys)) K := by
  obtain ⟨zs,p,ord⟩ := h
  refine ⟨x::zs, p.cons _, List.pairwise_cons.mpr ⟨?_,ord⟩⟩
  intro a ha
  exact (List.mem_append.mp (p.mem_iff.mp ha)).elim (hx a) (hy a)

/-- With two nonempty sorted runs, charge one comparison to the head
removed at this step. The last remaining item is free. -/
theorem merge (avail : Available ask r) (fuel : ℕ)
    (size : xs.length + ys.length ≤ fuel + 1)
    (left : xs.Pairwise (Before r K)) (right : ys.Pairwise (Before r K)) :
    Can ask (Sorted r (xs ++ ys)) K fuel := by
  induction fuel generalizing xs ys K
  all_goals
    cases xs
    · exact .done ⟨_,List.Perm.refl _,right⟩
    cases ys
    · rw [List.append_nil]; exact .done ⟨_,List.Perm.refl _,left⟩
    simp only [List.length_cons] at size
  · omega
  · rename_i fuel ih x xs y ys
    obtain ⟨hx,hxs⟩ := List.pairwise_cons.mp left
    obtain ⟨hy,hys⟩ := List.pairwise_cons.mp right
    rw [Nat.add_comm fuel 1]
    apply (heads avail K x y).bind
    intro T sub pick
    have weaken {l : List V} (h : l.Pairwise (Before r K)) : l.Pairwise (Before r T) :=
      h.imp fun a => a.restrict sub
    rcases pick with xy | yx
    · apply (ih (xs := xs) (ys := y::ys) (by simp; omega) (weaken hxs)
        (weaken right)).finish
      intro U su h
      apply prepend h (fun a ha => (hx a ha).restrict (su.trans sub))
      intro a ha
      rcases List.mem_cons.mp ha with rfl | ha'
      · exact xy.restrict su
      · exact (xy.trans ((hy a ha').restrict sub)).restrict su
    · apply (ih (xs := x::xs) (ys := ys) (by simp; omega) (weaken left)
        (weaken hys)).finish
      intro U su h
      have first : ∀ a ∈ x::xs, Before r U y a := by
        intro a ha
        rcases List.mem_cons.mp ha with rfl | ha'
        · exact yx.restrict su
        · exact (yx.trans ((hx a ha').restrict sub)).restrict su
      obtain ⟨zs,p,ord⟩ := prepend h first (fun a ha => (hy a ha).restrict (su.trans sub))
      exact ⟨zs,p.trans List.perm_middle.symm,ord⟩

theorem sort (avail : Available ask r) (d : ℕ) (size : xs.length ≤ 2^d) :
    Can ask (Sorted r xs) K (xs.length * d) := by
  induction d generalizing xs K with
  | zero =>
    apply Can.done
    refine ⟨xs,List.Perm.refl _,?_⟩
    cases xs with
    | nil => simp
    | cons a xs =>
      have : xs = [] := List.length_eq_zero_iff.mp (by simpa using size)
      simp [this]
  | succ d ih =>
    rw [pow_succ] at size
    let l := xs.take (2^d)
    let u := xs.drop (2^d)
    have eq : l ++ u = xs := List.take_append_drop ..
    have len : l.length + u.length = xs.length := by rw [← List.length_append,eq]
    have lc : l.length ≤ 2^d := by simp [l]
    have uc : u.length ≤ 2^d := by simp [u]; omega
    have cost : xs.length * (d+1) = l.length*d + (u.length*d + xs.length) := by
      rw [← add_assoc, ← Nat.add_mul,len,Nat.mul_succ]
    rw [cost]
    apply (ih (K := K) lc).bind
    rintro T _ ⟨ls,pl,sl⟩
    apply (ih (K := T) uc).bind
    rintro U sub ⟨us,pu,su⟩
    have budget : ls.length + us.length ≤ xs.length + 1 := by
      rw [pl.length_eq,pu.length_eq,len]; omega
    apply (merge avail xs.length budget (sl.imp fun a => a.restrict sub) su).finish
    rintro _ _ ⟨zs,p,ord⟩
    exact ⟨zs, p.trans (eq ▸ pl.append pu : (ls ++ us).Perm xs),ord⟩

theorem sorted_decides (h : Sorted r xs K) (a b : V) (ha : a ∈ xs) (hb : b ∈ xs)
    (u v : W) (hu : u ∈ K) (hv : v ∈ K) :
    cmp (r u a) (r u b) = cmp (r v a) (r v b) := by
  obtain ⟨zs,p,ord⟩ := h
  replace ha := p.mem_iff.mpr ha
  replace hb := p.mem_iff.mpr hb
  clear p
  have comparable : Before r K a b ∨ Before r K b a := by
    induction zs with
    | nil => simp at ha
    | cons z zs ih =>
      obtain ⟨first,tail⟩ := List.pairwise_cons.mp ord
      rcases List.mem_cons.mp ha with rfl | ha'
      · rcases List.mem_cons.mp hb with rfl | hb
        · exact .inl (.inr fun _ _ => rfl)
        · exact .inl (first _ hb)
      rcases List.mem_cons.mp hb with rfl | hb
      · exact .inr (first _ ha')
      exact ih tail ha' hb
  rcases comparable with (h | h) | (h | h) <;>
    have h1 := h u hu <;> have h2 := h v hv <;> unfold cmp <;> grind

/-- Sort the n-1 alternatives separately at each of the n judges. -/
theorem upper {E : Type} [Fintype E] (rank : W → E → E → ℝ)
    (legal : ∀ a b c, a ≠ b → a ≠ c → b ≠ c →
      ∃ q, ∀ w, ask q w = cmp (rank w a b) (rank w a c)) (K : Set W) :
    Can ask (fun T => ∀ u ∈ T, ∀ v ∈ T, ∀ a b c, a ≠ b → a ≠ c → b ≠ c →
      cmp (rank u a b) (rank u a c) = cmp (rank v a b) (rank v a c)) K
      (Fintype.card E * (Fintype.card E - 1) * Nat.clog 2 (Fintype.card E - 1)) := by
  classical
  let n := Fintype.card E
  let d := Nat.clog 2 (n - 1)
  let settled := fun (J : Finset E) (T : Set W) =>
    ∀ u ∈ T, ∀ v ∈ T, ∀ a ∈ J, ∀ b c, a ≠ b → a ≠ c → b ≠ c →
      cmp (rank u a b) (rank u a c) = cmp (rank v a b) (rank v a c)
  suffices all : ∀ J : Finset E, ∀ S, Can ask (settled J) S (J.card * ((n-1)*d)) by
    simpa [settled,n,d,Nat.mul_assoc] using all Finset.univ K
  intro J
  induction J using Finset.induction_on with
  | empty => intro S; exact .done (by simp [settled])
  | @insert a J ha ih =>
    intro S
    let A := Finset.univ.erase a
    let xs := (Finset.univ : Finset A).toList
    let r' (w : W) (b : A) := rank w a b
    have avail : Available ask r' := by
      intro b c ne
      exact legal a b c (Finset.mem_erase.mp b.property).1.symm
        (Finset.mem_erase.mp c.property).1.symm (fun eq => ne (Subtype.ext eq))
    have len : xs.length = n-1 := by simp [xs,A,n]
    have enough : xs.length ≤ 2^d := by rw [len]; exact Nat.le_pow_clog (by decide) _
    have plan := sort (K := S) avail d enough
    rw [len] at plan
    rw [Finset.card_insert_of_notMem ha,Nat.succ_mul,Nat.add_comm]
    apply plan.bind
    intro T _ sorted
    apply (ih T).finish
    intro U sub rest u hu v hv i hi b c ab ac bc
    rcases Finset.mem_insert.mp hi with rfl | hi
    · exact sorted_decides sorted ⟨b,by simp [A,ab.symm]⟩ ⟨c,by simp [A,ac.symm]⟩
        (by simp [xs]) (by simp [xs]) u v (sub hu) (sub hv)
    · exact rest _ hu _ hv i hi b c ab ac bc

end Inference.Strategy
