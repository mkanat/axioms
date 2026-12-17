import ReasonProblem.Diagrams.SymbolRules

/-! Short ways of writing a block of universal quantifiers. Each binder is a
distinct slot, even if the instantiations agree. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Rules

abbrev SlotsOne := (Option Empty)
def forOne (f : Pattern SlotsOne → Rules SlotsOne) : Book :=
  .every (f (.var none))

abbrev SlotsTwo := (Option (Option Empty))
def forTwo (f : Pattern SlotsTwo → Pattern SlotsTwo → Rules SlotsTwo) : Book :=
  .every (.every (f (.var (some none)) (.var none)))

abbrev SlotsThree := (Option (Option (Option Empty)))
def forThree (f : Pattern SlotsThree → Pattern SlotsThree → Pattern SlotsThree →
    Rules SlotsThree) : Book :=
  .every (.every (.every (f (.var (some (some none))) (.var (some none)) (.var none))))

abbrev SlotsFour := (Option (Option (Option (Option Empty))))
def forFour (f : Pattern SlotsFour → Pattern SlotsFour → Pattern SlotsFour →
    Pattern SlotsFour → Rules SlotsFour) : Book :=
  .every (.every (.every (.every (f (.var (some (some (some none))))
      (.var (some (some none))) (.var (some none)) (.var none)))))

abbrev SlotsFive := (Option (Option (Option (Option (Option Empty)))))
def forFive (f : Pattern SlotsFive → Pattern SlotsFive → Pattern SlotsFive →
    Pattern SlotsFive → Pattern SlotsFive → Rules SlotsFive) : Book :=
  .every (.every (.every (.every (.every (f (.var (some (some (some (some none)))))
      (.var (some (some (some none)))) (.var (some (some none))) (.var (some none))
      (.var none))))))

abbrev SlotsSix := (Option (Option (Option (Option (Option (Option Empty))))))
def forSix (f : Pattern SlotsSix → Pattern SlotsSix → Pattern SlotsSix → Pattern SlotsSix →
    Pattern SlotsSix → Pattern SlotsSix → Rules SlotsSix) : Book :=
  .every (.every (.every (.every (.every (.every (f
      (.var (some (some (some (some (some none))))))
      (.var (some (some (some (some none))))) (.var (some (some (some none))))
      (.var (some (some none))) (.var (some none)) (.var none)))))))

end Raw

end ReasonProblem.Diagrams.Reflection
