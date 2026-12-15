import ReasonComputer.Read

/-! The reader's only data are individuals and comparison answers.
The order below is tested, never supplied. -/
namespace ReasonComputer
open ReasonSpace.Paper.Display ReasonComputation

variable {I : Type} (q : I → I → I → Prop)

def Origin (o : I) :=
  (∃ r, ∀ z, q r z o) ∧
  ∃ j, j ≠ o ∧ (∀ z, z ≠ o → q o j z) ∧ (∀ z, z ≠ j → q j o z)

def Order (o : I) (xs : List I) :=
  Origin q o ∧ (∀ i, i ∈ xs) ∧ xs.Pairwise (fun i j => ¬ q o i j)

/-- The keys occur in the first six places. At every further place
the previous tip must tie the new individual with the selected key. -/
inductive Spell (k : Sign → I) : List I → Tape → Prop
  | header (t u : I) : Spell k [t,u,k none,k (some none),k (some (some .D)),
      k (some (some .C)),k (some (some .B)),k (some (some .A))] []
  | symbol {x y xs a w} : Spell k (y :: xs) w →
      q y (k a) x → q y x (k a) → Spell k (x :: y :: xs) (a :: w)

def Reading (k : Sign → I) (t : I) (w : Tape) :=
  ∃ xs, Order q (k (some (some .A))) (t :: xs) ∧ Spell q k (t :: xs) w

variable {d : Board} {w : Tape}
abbrev sees (d : Board) := comparePoints d.decisions

theorem origin_iff (h : Prints d w) (o : d.labels) :
    Origin (sees d) o ↔ d.drawing o = 0 := by
  have diff := d.verifies.1
  simp only [Origin,sees,compare_correct d.verifies]
  constructor
  · rintro ⟨⟨r,far⟩,j,ne,near,back⟩
    obtain ⟨a,ha⟩ := (h 0).mpr (base w).1
    obtain ⟨b,hb⟩ := (h _).mpr (last w)
    have endpt : d.drawing o = 0 ∨ d.drawing o = tip w := by
      have left := far a
      have right := far b
      rw [ha,Real.dist_eq,Real.dist_eq] at left
      rw [hb,Real.dist_eq,Real.dist_eq] at right
      have g := (h _).mp ⟨o,rfl⟩
      rcases le_total (d.drawing o) (d.drawing r) with t|t
      · rw [abs_of_nonneg (sub_nonneg.mpr t)] at left
        left; linarith [nonneg g,le_abs_self (d.drawing r-0)]
      · rw [abs_of_nonpos (sub_nonpos.mpr t)] at right
        right; linarith [(bounds g).2,neg_le_abs (d.drawing r-tip w)]
    refine endpt.resolve_right fun he => ?_
    obtain ⟨p,hp,lt,prev,u,hu,sm,g⟩ := isolated w
    obtain ⟨i,rfl⟩ := (h _).mpr hp
    obtain ⟨l,rfl⟩ := (h _).mpr hu
    have le := prev _ ((h _).mp ⟨j,rfl⟩) (by rw [← he]; exact diff.ne ne)
    have n := near i (by intro eq; rw [eq,he] at lt; exact lt.false)
    rw [he,Real.dist_eq,Real.dist_eq,abs_of_nonneg (sub_nonneg.mpr (le.trans lt.le)),
      abs_of_nonneg (sub_nonneg.mpr lt.le)] at n
    have eq : d.drawing j = d.drawing i := by linarith
    have m := back l (fun k => sm.ne ((congrArg _ k).trans eq))
    rw [he,eq,Real.dist_eq,Real.dist_eq,abs_of_nonpos (sub_nonpos.mpr lt.le),
      abs_of_nonneg (sub_nonneg.mpr sm.le)] at m
    linarith
  · intro zero
    obtain ⟨r,hr⟩ := (h _).mpr (last w)
    obtain ⟨j,hj⟩ := (h _).mpr (base w).2.1
    have mark (z) := (h _).mp ⟨z,rfl⟩
    refine ⟨⟨r,?_⟩,j,by intro e; rw [e,zero] at hj; norm_num at hj,?_,?_⟩
    · intro z
      rw [hr,zero,Real.dist_eq,Real.dist_eq,abs_of_nonneg (sub_nonneg.mpr (bounds (mark z)).2),
        sub_zero,abs_of_nonneg (nonneg (last w))]
      linarith [nonneg (mark z)]
    · intro z ne
      rw [zero,hj]
      rcases (bounds (mark z)).1 with g|g|g
      · exact (ne (diff (g.trans zero.symm))).elim
      · rw [g]
      · simp only [Real.dist_eq,zero_sub,abs_neg,abs_one]
        linarith [le_abs_self (d.drawing z)]
    · intro z ne
      rw [zero,hj]
      rcases (bounds (mark z)).1 with g|g|g
      · rw [g]
      · exact (ne (diff (g.trans hj.symm))).elim
      · simp only [Real.dist_eq,sub_zero,abs_one]
        linarith [neg_le_abs (1-d.drawing z)]

theorem order_iff (h : Prints d w) (o : d.labels) (xs : List d.labels) :
    Order (sees d) o xs ↔ d.drawing o = 0 ∧ xs.map d.drawing = marks w := by
  have mark (z) := (h _).mp ⟨z,rfl⟩
  rw [Order,origin_iff h]
  apply and_congr_right
  intro zero
  have ord (i j) : ¬ sees d o i j ↔ d.drawing i > d.drawing j := by
    simp only [sees,compare_correct d.verifies,zero,Real.dist_eq,zero_sub,abs_neg,
      abs_of_nonneg (nonneg (mark i)),abs_of_nonneg (nonneg (mark j)),not_le]
  constructor
  · rintro ⟨all,p⟩
    have g : (xs.map d.drawing).Pairwise (· > ·) :=
      List.pairwise_map.mpr (p.imp fun {i j} => (ord i j).mp)
    apply List.Perm.eq_of_pairwise (fun _ _ _ _ a b => (a.not_ge b.le).elim) g (sorted w)
    rw [List.perm_ext_iff_of_nodup g.nodup (sorted w).nodup]
    intro y
    rw [List.mem_map,← h]
    exact ⟨by rintro ⟨i,_,rfl⟩; exact ⟨_,rfl⟩,by rintro ⟨i,rfl⟩; exact ⟨_,all i,rfl⟩⟩
  · intro eq
    have g := sorted w
    rw [← eq,List.pairwise_map] at g
    refine ⟨fun i => ?_,g.imp fun {i j} => (ord i j).mpr⟩
    have m := mark i
    rw [← eq,List.mem_map] at m
    obtain ⟨j,hj,k⟩ := m
    exact d.verifies.1 k ▸ hj

theorem tie (k : Sign → d.labels) (keys : ∀ a, d.drawing (k a) = key a)
    {x y : d.labels} {a : Sign} (t : d.drawing y = tip w)
    (n : d.drawing x = tip (a :: w)) (b : Sign) :
    (sees d y (k b) x ∧ sees d y x (k b)) ↔ b = a := by
  rw [sees,compare_correct d.verifies,compare_correct d.verifies,t,n,keys,
    ← le_antisymm_iff,Real.dist_eq,Real.dist_eq,
    abs_of_nonneg (by linarith [big w,key_range b]),
    abs_of_nonpos (sub_nonpos.mpr (grows a w).le),tip]
  constructor
  · exact fun g => ReasonComputer.keys (by linarith)
  · intro eq; rw [eq]; ring

theorem spell_size {k : Sign → I} {xs : List I} {v : Tape} (g : Spell q k xs v) :
    xs.length = v.length + 8 := by
  induction g with
  | header => rfl
  | symbol _ _ _ ih => simp at ih ⊢; omega

theorem spell_sound {k : Sign → d.labels} {t : d.labels} {xs : List d.labels} {v : Tape}
    (g : Spell (sees d) k (t :: xs) v) (m : (t :: xs).map d.drawing = marks w) :
    v = w ∧ (∀ a, d.drawing (k a) = key a) ∧ d.drawing t = tip w := by
  have len : (t :: xs).length = w.length + 8 := by
    rw [← size,← m,List.length_map]
  induction w generalizing t xs v with
  | nil =>
    cases g with
    | header =>
      simp only [marks,List.map_cons,List.cons.injEq] at m
      refine ⟨rfl,?_,m.1⟩
      rcases m with ⟨_,_,a,b,c,f,l,j,_⟩
      rintro (_|(_|(_|_|_|_)))
      · exact a
      · exact b
      · exact j
      · exact l
      · exact f
      · exact c
    | symbol g => have a := spell_size _ g; simp at a len; omega
  | cons a w ih =>
    cases g with
    | header => simp at len
    | @symbol _ y ys b u g left right =>
      rw [marks,List.map_cons,List.cons.injEq] at m
      obtain ⟨rfl,h,r⟩ := ih g m.2 (by simpa using len)
      have eq := (tie k h r m.1 b).mp ⟨left,right⟩
      exact ⟨by rw [eq],h,m.1⟩

theorem reading_sound (h : Prints d w) {k : Sign → d.labels} {t : d.labels} {v : Tape}
    (g : Reading (sees d) k t v) :
    v = w ∧ (∀ a, d.drawing (k a) = key a) ∧ d.drawing t = tip w := by
  obtain ⟨xs,o,p⟩ := g
  exact spell_sound p ((order_iff h _ _).mp o).2

theorem reading_exists (h : Prints d w) :
    ∃ k t, Reading (sees d) k t w := by
  obtain ⟨i,_⟩ := (h _).mpr (base w).1
  let : Nonempty d.labels := ⟨i⟩
  let f := Function.invFun d.drawing
  have back (x) (hx : x ∈ marks w) : d.drawing (f x) = x := by
    obtain ⟨l,rfl⟩ := (h _).mpr hx
    rw [show f (d.drawing l) = l from Function.leftInverse_invFun d.verifies.1 l]
  let k := fun a => f (key a)
  have hk (a) : d.drawing (k a) = key a := back _ (present a w)
  have spell (v : Tape) (incl : ∀ x ∈ marks v, x ∈ marks w) :
      ∃ xs, (marks v).map f = f (tip v) :: xs ∧
        Spell (sees d) k (f (tip v) :: xs) v := by
    induction v with
    | nil => exact ⟨_,rfl,.header _ _⟩
    | cons a v ih =>
      have sub (x) (g : x ∈ marks v) := incl x (List.mem_cons_of_mem _ g)
      obtain ⟨xs,eq,g⟩ := ih sub
      have both := (tie k hk (back _ (sub _ (last v))) (back _ (incl _ (last (a::v)))) a).mpr rfl
      exact ⟨_,by rw [marks,List.map_cons,eq],.symbol g both.1 both.2⟩
  obtain ⟨xs,eq,g⟩ := spell w (fun _ m => m)
  refine ⟨k,_,xs,(order_iff h _ _).mpr ⟨hk _,?_⟩,g⟩
  rw [← eq,List.map_map]
  exact (List.map_congr_left (g := id) back).trans (List.map_id _)

end ReasonComputer
