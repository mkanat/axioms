import ReasonProblem.Approximation.Correct
import ReasonProblem.Derivation.Catalogue

/-! Every numeral identifies a name, and every name occurs with its
original replies. A single certificate check serves the whole list. -/
namespace ReasonProblem.Measure.Index
open Current Script Instructions Selection Simulate Arity Derivation.Catalogue
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def number (b : Band) :=
  key (key b.low.num b.low.tail) (key b.high.num b.high.tail)

def unpack (n : Count) : Band :=
  ⟨⟨firstPart (firstPart n),secondPart (firstPart n)⟩,
   ⟨firstPart (secondPart n),secondPart (secondPart n)⟩⟩

theorem recovered (b : Band) : unpack (number b) = b := by
  unfold unpack number
  rw [firstPart_key,secondPart_key,firstPart_key,secondPart_key,firstPart_key,secondPart_key]

def encode : Makes Report (fun v => number (band v)) :=
  let u := couple (previous .num .num) (last .num .num)
  couple (u.after (previous Two Two)) (u.after (last Two Two))

def exampleRaw : Raw := .pair (.pair .base .base) (.pair .base .base)

def resultCode (p : Raw) : Code .num .num :=
  .thenDo (Repair.program p).code encode.code

theorem encoded (x : Name) (i : Count) :
    eval (.thenDo x.program.code encode.code) i = number (x.reply i) :=
  (encode.after x.program).ok i

theorem result (p : Raw) (i : Count) :
    eval (resultCode p) i = number ((Repair.correct p).reply i) :=
  encoded (Repair.correct p) i

def wrap (u : Count) :=
  let body := triple Tag.thenDo (key Tag.right zero) u
  let request := triple Tag.pair (key Tag.keep body) (key Tag.take zero)
  let program := triple Tag.thenDo request (Simulate.write Repair.transform.code)
  triple Tag.thenDo program (Simulate.write encode.code)

theorem wraps (p : Raw) : wrap (Simulate.write p) = Simulate.write (resultCode p) := rfl

def wrapProgram : Makes .num wrap :=
  let t := Label.tag Tag.right (value .num zero)
  let body := Label.two Tag.thenDo t (use .num)
  let request := Label.two Tag.pair (Label.tag Tag.keep body)
    (Label.tag Tag.take (value .num zero))
  let program := Label.two Tag.thenDo request (Label.emit Repair.transform.code)
  Label.two Tag.thenDo program (Label.emit encode.code)

def fetch (i : Count) := key (wrap (entry exampleRaw (firstPart i))) (secondPart i)
def request : Makes .num fetch :=
  couple (wrapProgram.after ((program exampleRaw).after firstProgram)) secondProgram

def before {f : Count → Count} (g : Makes .num f) (d : Certificate) : Certificate :=
  ⟨fun i => d.tryAt (f i),d.program.after ((g.extend .num).withOther (last .num .num))⟩

theorem applied {f : Count → Count} (g : Makes .num f) (d : Certificate) (i y : Count) :
    (before g d).Reports i y ↔ d.Reports (f i) y := Iff.rfl

def list := before request interpreter

def Identifies (j : Count) (x : Name) :=
  ∀ i y, list.Reports (key j i) y ↔ y = number (x.reply i)

theorem identifies {j : Count} {p : Raw} (e : entry exampleRaw j = Simulate.write p) :
    Identifies j (Repair.correct p) := by
  intro i y
  apply (applied request interpreter (key j i) y).trans
  rw [fetch,firstPart_key,secondPart_key,e,wraps]
  apply (numerical (resultCode p) i y).trans
  rw [result]

theorem total (j : Count) : ∃ x, Identifies j x := by
  obtain ⟨p,e⟩ := typed exampleRaw j
  exact ⟨_,identifies e⟩

theorem every_name (x : Name) : ∃ j, Identifies j x := by
  obtain ⟨j,e⟩ := covers exampleRaw x.program.code
  refine ⟨j,fun i y => (identifies e i y).trans ?_⟩
  rw [← Name.delivered (Repair.correct x.program.code),Repair.agrees]

theorem unique {i j : Count} {x y : Name} (a : Identifies j x) (b : Identifies j y) :
    x.reply i = y.reply i := by
  have e := (b i _).mp ((a i _).mpr rfl)
  exact (recovered _).symm.trans ((congrArg unpack e).trans (recovered _))

theorem actual (j i : Count) : ∃! y, list.Reports (key j i) y := by
  obtain ⟨x,h⟩ := total j
  exact ⟨_,(h i _).mpr rfl,fun _ => (h i _).mp⟩

theorem single : list.Single := by
  intro i y z a b
  exact deterministic _ _ _ ((applied request interpreter _ _).mp a)
    ((applied request interpreter _ _).mp b)

end ReasonProblem.Measure.Index
