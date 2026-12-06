# The tuning levers (src/core/Levers.hpp) belong to the measuring programs:
# the game is built from the core without them, so it holds no lever's name.
# GAME must not carry one; CONTROL, pinball_acceptance, which is built with
# them, must (so that a miss here means the names are gone, not unreadable).
#
#   cmake -DGAME=<game executable> -DCONTROL=<pinball_acceptance> -P CheckNoLevers.cmake
foreach(var IN ITEMS GAME CONTROL)
  if(NOT EXISTS "${${var}}")
    message(FATAL_ERROR "CheckNoLevers: ${var} '${${var}}' does not exist")
  endif()
endforeach()
set(names "prop_wash\\.grip|rules\\.banks_per_lock")
file(STRINGS "${CONTROL}" control REGEX "${names}")
if(NOT control)
  message(FATAL_ERROR "CheckNoLevers: the control ${CONTROL} carries no lever name; "
                      "the check cannot see them")
endif()
file(STRINGS "${GAME}" found REGEX "${names}")
if(found)
  message(FATAL_ERROR "CheckNoLevers: ${GAME} carries the tuning levers: ${found}")
endif()
message(STATUS "CheckNoLevers: ${GAME} has no tuning lever")
