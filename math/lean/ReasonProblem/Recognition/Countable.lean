import ReasonProblem.Recognition.Lists
import Mathlib.Computability.PartrecCode

/-! Counting descriptions. There is no effective enumeration of
total programs asserted here. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions FiniteRecord Encodable
noncomputable section
open Classical
variable {J X Y : Type} [Fintype J] [Primcodable X] [Primcodable Y]

theorem functions : Countable {f : X → Y // Computable f} := by
  let code (f : {f : X → Y // Computable f}) : {f : ℕ → ℕ // Computable f} :=
    ⟨fun i => encode ((decode (α := X) i).map f.val),
      Computable.encode.comp
        (Computable.option_map Computable.decode (f.property.comp Computable.snd).to₂)⟩
  have inj : Function.Injective code := by
    intro f g e
    apply Subtype.ext
    funext x
    have h := congrFun (congrArg Subtype.val e) (encode x)
    simp [code] at h
    exact h
  exact inj.countable

theorem predicates : Countable {p : X → Prop // ComputablePred p} := by
  let _ := functions (X := X) (Y := Bool)
  let code (p : {p : X → Prop // ComputablePred p}) :
      {f : X → Bool // Computable f} :=
    ⟨fun x => decide (p.val x),p.property.decide⟩
  have inj : Function.Injective code := by
    intro p q e
    apply Subtype.ext
    funext x
    have h := Bool.eq_iff_iff.mp (congrFun (congrArg Subtype.val e) x)
    exact propext (by simpa [code] using h)
  exact inj.countable

theorem expressions : Countable {f : X → ℝ // Calc f} := by
  let N := {f : X → ℕ // Computable f}
  let _ : Countable N := functions
  let val (c : N × N × N) (x : X) := ((c.1.val x : ℝ) - c.2.1.val x) / c.2.2.val x
  have name (f : {f : X → ℝ // Calc f}) : ∃ c, val c = f.val := by
    obtain ⟨a,b,d,l,r,t,_,e⟩ := f.property
    exact ⟨(⟨a,l⟩,⟨b,r⟩,⟨d,t⟩),(funext e).symm⟩
  choose code h using name
  have inj : Function.Injective code :=
    fun a b e => Subtype.ext ((h a).symm.trans ((congrArg val e).trans (h b)))
  exact inj.countable

theorem fields : Countable {f : X → W J // Computed f} := by
  let _ := expressions (X := X)
  let code (f : {f : X → W J // Computed f}) (i : J) : {f : X → ℝ // Calc f} :=
    ⟨fun x => f.val x i,f.property i⟩
  have inj : Function.Injective code := by
    intro f g e
    exact Subtype.ext (funext fun x => funext fun i =>
      congrFun (congrArg Subtype.val (congrFun e i)) x)
  exact inj.countable

theorem questions : Countable {f : X → Question J // ListedQuestion f} := by
  let A := {f : X → W J // Computed f}
  let _ : Countable A := fields
  let code (f : {f : X → Question J // ListedQuestion f}) : A × A × A :=
    (⟨fun x => (f.val x).p,f.property.1⟩,⟨fun x => (f.val x).x,f.property.2.1⟩,
      ⟨fun x => (f.val x).y,f.property.2.2⟩)
  have inj : Function.Injective code := by
    intro f g e
    simp only [code,Prod.mk.injEq] at e
    have ext (q r : Question J) (p : q.p = r.p) (a : q.x = r.x) (b : q.y = r.y) :
        q = r := by
      cases q
      cases r
      simp only at p a b
      cases p
      cases a
      cases b
      rfl
    exact Subtype.ext (funext fun x => ext _ _ (congrFun (congrArg Subtype.val e.1) x)
      (congrFun (congrArg Subtype.val e.2.1) x) (congrFun (congrArg Subtype.val e.2.2) x))
  exact inj.countable

theorem books : Countable {p : Book J // Written p} := by
  let E := {p : Row → Prop // ComputablePred p}
  let B := {b : Row → ℕ // Computable b}
  let Q := {f : Cell → Question J // ListedQuestion f}
  let K := {p : Cell × Pair → Prop // ComputablePred p}
  let _ : Countable E := predicates
  let _ : Countable B := functions
  let _ : Countable Q := questions
  let _ : Countable K := predicates
  let code (p : {p : Book J // Written p}) : E × B × Q × K :=
    (⟨_,p.property.enabled⟩,⟨_,p.property.width⟩,⟨_,p.property.query⟩,⟨_,p.property.keep⟩)
  have inj : Function.Injective code := by
    rintro ⟨⟨a,b,c,d⟩,u⟩ ⟨⟨e,f,g,h⟩,v⟩ eq
    simp only [code,Prod.mk.injEq] at eq
    have r : a = e := congrArg Subtype.val eq.1
    have s : b = f := congrArg Subtype.val eq.2.1
    have t : c = g := congrArg Subtype.val eq.2.2.1
    have k := congrArg Subtype.val eq.2.2.2
    subst e f g
    have : d = h := funext fun x => funext fun y => congrFun k (x,y)
    cases this
    rfl
  exact inj.countable

end
end ReasonProblem.Recognition
