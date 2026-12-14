import ReasonSpace.Kernel

namespace ReasonSpace

/-- An intermediate result on changes, to be instantiated by Stage.orderModel. -/
structure OrderModel (G R : Type*) [AddCommGroup G] [PartialOrder R] where
  L : G → R
  total : ∀ x y, L x ≤ L y ∨ L y ≤ L x
  least : ∀ x, L 0 ≤ L x
  even : ∀ x, L (-x) = L x
  grow : ∀ {x}, x ≠ 0 → L x < L (x+x)
  twice : ∀ x y, L (x+x) ≤ L (y+y) ↔ L x ≤ L y
  agree : ∀ {x y u}, u ≠ 0 → x ≠ u → x ≠ -u → y ≠ u → y ≠ -u →
    x+y ≠ u+u → x+y ≠ -(u+u) →
    L (x-u) ≤ L (x+u) → L (y-u) ≤ L (y+u) →
    L (x+y-(u+u)) ≤ L (x+y+(u+u)) ∧
    (L (x-u) < L (x+u) → L (x+y-(u+u)) < L (x+y+(u+u)))

noncomputable section
namespace Stage
variable {P E D : Type*} [LinearOrder D] [OrderBot D] [Nonempty P]
variable (s : Stage P E D)
variable {v w : Change P} {n : ℕ} {a b c : Term P}

theorem diff (h : At v n a c) (k : At w n b c) :
    s.image v = s.image w ↔ s.val a = s.val b := by
  rw [← sub_eq_zero,← map_sub,s.vanishes,s.check_diff h k]

theorem read_images {x y : Change P} {d e : Term P}
    (h : At v n a c) (k : At w n b c) (i : At x n d c) (j : At y n e c) :
    s.length (s.image v - s.image w) ≤ s.length (s.image x - s.image y) ↔
    s.size a b ≤ s.size d e := by
  rw [← map_sub, ← map_sub]
  exact s.L_le.trans (s.read (h.sub k) (i.sub j))

theorem align (h : At v n a c) (k : At w n b c) :
    At (v+w) (n+1) (.joint a b) c := by
  change _ = v.val + w.val
  unfold At Represents at *
  rw [← h,← k,fork,pow_succ]
  module

theorem increase {x : s.G} (hx : x ≠ 0) : s.length x < s.length (x+x) := by
  induction x using QuotientAddGroup.induction_on with
  | _ v =>
    change s.length (s.image v) < s.length (s.image v+s.image v)
    rw [← map_add]
    exact s.grow (mt (s.vanishes _).mpr hx)

theorem twice_ne {u : s.G} (hu : u ≠ 0) : u ≠ -u := by
  intro h
  have e : u+u = 0 := by nth_rw 1 [h]; exact neg_add_cancel _
  have k := s.increase hu
  rw [e] at k
  apply k.not_ge
  exact QuotientAddGroup.induction_on u (fun v => s.le_all v)

theorem agreement {x y u : s.G} (hu : u ≠ 0)
    (hx : x ≠ u) (hx' : x ≠ -u) (hy : y ≠ u) (hy' : y ≠ -u)
    (ha : x+y ≠ u+u) (hb : x+y ≠ -(u+u))
    (h : s.length (x-u) ≤ s.length (x+u)) (k : s.length (y-u) ≤ s.length (y+u)) :
    s.length (x+y-(u+u)) ≤ s.length (x+y+(u+u)) ∧
    (s.length (x-u) < s.length (x+u) →
      s.length (x+y-(u+u)) < s.length (x+y+(u+u))) := by
  have un := s.twice_ne hu
  clear hu
  rw [← sub_neg_eq_add x u] at h ⊢
  rw [← sub_neg_eq_add y u] at k
  rw [← sub_neg_eq_add (x+y) (u+u)]
  induction x using QuotientAddGroup.induction_on with
  | _ v =>
  induction y using QuotientAddGroup.induction_on with
  | _ w =>
  induction u using QuotientAddGroup.induction_on with
  | _ t =>
  obtain ⟨n,o,a,b,c,d,i,j,r,l⟩ := chart v w t
  have A := align i j
  have C := align r r
  have B := align l l
  have aa := s.read_images i r i l
  have bb := s.read_images j r j l
  have cc := s.read_images A C A B
  have rev := s.read_images i l i r
  have rev' := s.read_images A B A C
  have X := s.diff i r
  have Y := s.diff i l
  have Z := s.diff j r
  have W := s.diff j l
  have U := s.diff r l
  have M := s.diff A C
  have N := s.diff A B
  simp only [map_neg,map_add,← neg_add, size,val,Term.eval,s.idem] at aa bb cc rev rev' X Y Z W U M N
  have p := aa.mp h
  have q := bb.mp k
  rw [lt_iff_le_not_ge,lt_iff_le_not_ge]
  by_cases e : s.val a = s.val b
  · unfold val at e
    rw [e,s.idem] at cc rev'
    rw [e] at aa rev
    exact ⟨cc.mpr q,fun g => ⟨cc.mpr q,mt (rev.mpr ∘ rev'.mp) g.2⟩⟩
  have f := s.agree e (mt U.mpr un) (mt X.mpr hx) (mt Y.mpr hx')
    (mt Z.mpr hy) (mt W.mpr hy') (mt M.mpr ha) (mt N.mpr hb) p q
  exact ⟨cc.mpr f.1,fun g => ⟨cc.mpr f.1, mt rev'.mp
    (f.2 (.inl (lt_iff_le_not_ge.mpr ⟨p,mt rev.mpr g.2⟩))).not_ge⟩⟩

def orderModel : OrderModel s.G (Set (Change P)) where
  L := s.length
  total x y := QuotientAddGroup.induction_on x fun a => QuotientAddGroup.induction_on y fun b =>
    (s.total a b).imp s.L_le.mpr s.L_le.mpr
  least x := QuotientAddGroup.induction_on x fun a => s.le_all a
  even x := QuotientAddGroup.induction_on x fun a => s.even a
  grow := s.increase
  twice x y := QuotientAddGroup.induction_on x fun a => QuotientAddGroup.induction_on y fun b =>
    s.twice a b
  agree := s.agreement

end Stage
end
end ReasonSpace
