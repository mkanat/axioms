import ReasonProblem.Diagrams.WhichQuestionComesNext

/-! A small execution of the actual reader. The first reply selects
the side, the second selects the quarter, and only the third reports the
requested bit. Short and overlong replies give different outcomes. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Second

variable {s : Sign} (F : Axis s)

def target := fork tip tip

theorem first : examine F target .done = .ask F.A F.C (Window.start F).mid := rfl

theorem second (b : Bool) :
    examine F target (.send b .done) = .ask F.A F.C ((Window.start F).select b).mid := rfl

theorem third (b k : Bool) :
    examine F target (.send b (.send k .done)) =
      .ask F.A F.C ((Window.start F).advance b k).mid := rfl

theorem answer (b k t : Bool) :
    examine F target (.send b (.send k (.send t .done))) = .finish t := rfl

theorem overlong (b k t u : Bool) :
    examine F target (.send b (.send k (.send t (.send u .done)))) = .extra := rfl

end Second

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
