import ReasonProblem.FiniteSets

/-! A representation theorem, without choosing an ordering of the children.
Finite branching is sufficient even when the diagram as a whole is infinite. -/
namespace ReasonProblem.HF
local infix:50 " ∈ₕ " => Mem
variable {V : Type*} (kids : V → Finset V)

def Represents (f : V → ℕ) := ∀ v a, a ∈ₕ f v ↔ ∃ u ∈ kids v, f u = a

theorem collapse (wf : WellFounded (fun u v => u ∈ kids v)) :
    ∃! f, Represents kids f := by
  let rule (v : V) (rec : ∀ u, u ∈ kids v → ℕ) :=
    pack ((kids v).attach.image fun u => rec u.val u.property)
  let f := wf.fix (C := fun _ => ℕ) rule
  have spec : Represents kids f := by
    intro v a
    have e : f v = rule v (fun u _ => f u) := WellFounded.fix_eq _ _ _
    rw [e]
    simp [rule]
  refine ⟨f, spec, ?_⟩
  intro g hg
  funext v
  induction v using wf.induction with | h x ih =>
  apply extensionality.mpr
  intro a
  rw [hg, spec]
  exact exists_congr fun y => and_congr_right fun m => by rw [ih y m]

/-- Equal member lists must denote the same vertex precisely when the
canonical interpretation loses no vertex distinctions. -/
theorem faithful (wf : WellFounded (fun u v => u ∈ kids v))
    {f : V → ℕ} (ok : Represents kids f) :
    Function.Injective f ↔ Function.Injective kids := by
  constructor
  · intro inj x y e
    apply inj
    exact extensionality.mpr fun a => by rw [ok, ok, e]
  intro inj x
  induction x using wf.induction with | h v ih =>
  intro w eq
  apply inj
  apply Finset.ext
  intro a
  constructor
  · intro ha
    have m := (ok v (f a)).mpr ⟨a,ha,rfl⟩
    rw [eq] at m
    obtain ⟨b, hb, e⟩ := (ok w _).mp m
    have ab := ih a ha e.symm
    exact ab.symm ▸ hb
  intro ha
  have m := (ok w (f a)).mpr ⟨a,ha,rfl⟩
  rw [← eq] at m
  obtain ⟨b, hb, e⟩ := (ok v _).mp m
  exact ih b hb e ▸ hb

theorem embeds {f : V → ℕ} (ok : Represents kids f) (inj : Function.Injective f)
    (x y : V) : f x ∈ₕ f y ↔ x ∈ kids y := by
  rw [ok]
  exact ⟨fun ⟨u,m,e⟩ => inj e ▸ m, fun m => ⟨_,m,rfl⟩⟩

/-- Every membership system satisfying the two displayed structural laws
below agrees up to a unique change of names with this coding. -/
theorem categorical (wf : WellFounded (fun u v => u ∈ kids v))
    (bij : Function.Bijective kids) :
    ∃! e : V ≃ ℕ, ∀ x y, e x ∈ₕ e y ↔ x ∈ kids y := by
  classical
  obtain ⟨f, ok, _⟩ := collapse kids wf
  have inj := (faithful kids wf ok).mpr bij.1
  have onto : Function.Surjective f := by
    apply set_induction (fun a => ∃ x, f x = a)
    intro a ih
    choose g hg using fun x : ↥(members a) => ih x.val x.property
    obtain ⟨v,hv⟩ := bij.2 ((members a).attach.image g)
    refine ⟨v, extensionality.mpr ?_⟩
    intro b
    rw [ok, hv]
    constructor
    · rintro ⟨y,hy,rfl⟩
      obtain ⟨x,_,rfl⟩ := Finset.mem_image.mp hy
      rw [hg]
      exact x.property
    intro hb
    exact ⟨_, Finset.mem_image.mpr ⟨⟨b,hb⟩, Finset.mem_attach _ _, rfl⟩, hg _⟩
  let e := Equiv.ofBijective f ⟨inj,onto⟩
  refine ⟨e, embeds kids ok inj, ?_⟩
  intro d hd
  have rep (g : V ≃ ℕ) (h : ∀ x y, g x ∈ₕ g y ↔ x ∈ kids y) :
      Represents kids g := by
    intro v a
    obtain ⟨u,rfl⟩ := g.surjective a
    rw [h]
    exact ⟨fun m => ⟨_,m,rfl⟩, fun ⟨_,m,eq⟩ => g.injective eq ▸ m⟩
  exact Equiv.ext (congrFun ((collapse kids wf).unique (rep d hd) ok))

theorem instance_laws : WellFounded (fun u v => u ∈ members v) ∧
    Function.Bijective members := by
  refine ⟨?_, (show Function.LeftInverse pack members from repack).injective,
    fun s => ⟨pack s, unpack s⟩⟩
  constructor
  exact set_induction _ (fun a ih => Acc.intro a ih)

/-- Finite von Neumann ordinals live inside the coding. -/
def numeral : ℕ → ℕ
  | 0 => 0
  | n+1 => succ (numeral n)

@[simp] theorem size_numeral (n : ℕ) : (members (numeral n)).card = n := by
  induction n with
  | zero => simp [numeral, members]
  | succ n ih =>
    rw [numeral, succ, unpack, Finset.card_insert_of_notMem, ih]
    exact fun h => (smaller h).false

theorem numeral_injective : Function.Injective numeral := by
  intro x y e
  simpa using congrArg (fun a => (members a).card) e

theorem ordinal_order (i j : ℕ) : numeral i ∈ₕ numeral j ↔ i < j := by
  induction j with
  | zero => simp [numeral]
  | succ j ih =>
    rw [numeral, in_succ, numeral_injective.eq_iff, ih]
    omega

theorem all_members (n x : ℕ) :
    x ∈ₕ numeral n ↔ ∃ i < n, numeral i = x := by
  induction n with
  | zero => simp [numeral]
  | succ n ih =>
    rw [numeral, in_succ, ih]
    constructor
    · rintro (rfl | ⟨i,hi,rfl⟩)
      · exact ⟨_, Nat.lt_succ_self _, rfl⟩
      · exact ⟨_, Nat.lt_succ_of_lt hi, rfl⟩
    rintro ⟨i,hi,rfl⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ hi) with lt | rfl
    · exact .inr ⟨_,lt,rfl⟩
    · exact .inl rfl

theorem example_table :
    members 0 = ∅ ∧ members 1 = {0} ∧ members 2 = {1} ∧ members 3 = {0,1} ∧
    numeral 3 = 11 ∧ pair 0 1 = 3 ∧ power 3 = 15 ∧ join 3 = 1 := by
  decide

end ReasonProblem.HF
