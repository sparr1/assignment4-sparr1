"""Student-facing starter file for Q1.

Start here, then read these support files as needed:

    - a4.core.fsm.FiniteStateController (fsm.py): Defines the controller implemented below.
    - a4.core.options (options.py): Constructs options such as NavigateTo, PickupKey,
        UnlockDoor, ChargeAt, and GoToGoal.
    - a4.core.household_env.ControllerObservation (household_env.py): A symbolic
        state data structure passed into the FSM's select_option() method, with
        helpers including goal_reachable, current_door_target, reachable_keys,
        nearest_charger_id, battery_low, and can_safely_reach(target_id).

Run with: python -m a4 eval q1 student
"""

from enum import Enum, auto

from a4.core.fsm import FiniteStateController
from a4.core.household_env import ControllerObservation
from a4.core.options import OptionCall


class FSMState(Enum):
    """Example finite-state modes.

    You may reuse these names, delete them, or add your own. The evaluator only cares
    that StudentFSMController.select_option returns an a4.core.options.OptionCall.
    """

    PLAN = auto()
    NAVIGATE_TO_KEY = auto()
    PICKUP_KEY = auto()
    NAVIGATE_TO_DOOR = auto()
    UNLOCK_DOOR = auto()
    NAVIGATE_TO_CHARGER = auto()
    CHARGE = auto()
    GO_TO_GOAL = auto()


class StudentFSMController(FiniteStateController):
    """Implement a run-to-completion finite-state controller.

    The evaluator calls select_option only after the previous option has terminated.
    Use the ControllerObservation snapshot to update any controller-internal state,
    then return one option call from among those defined in a4.core.options.
    """

    def __init__(self) -> None:
        """Initialize the student FSM controller state."""
        self.reset()

    def reset(self) -> None:
        """Reset all per-episode FSM memory.

        The evaluator calls this before each seed. Store target IDs, resume states, or
        other policy memory here rather than in module globals.
        """
        self.state = FSMState.PLAN
        self.target_door_id: str | None = None
        self.target_key_id: str | None = None
        self.charge_target_id: str | None = None

    def select_option(self, observation: ControllerObservation) -> OptionCall:
        """Choose the next option when the current option has terminated.

        This method is called only after the previous option terminates (run-to-completion).
        Inspect the ControllerObservation snapshot, optionally update any
        controller-internal memory, and return one OptionCall describing what to do next.

        There are five predefined options: navigate_to, pickup_key, unlock_door,
        charge_at, and go_to_goal. The robot's battery is finite; consult the
        environment snapshot (e.g., can_safely_reach or nearest_charger_id) when
        deciding whether to detour to a charger before committing to a long trip.

        See ControllerObservation for additional symbolic state helper methods,
        including: at, goal_reachable, current_door_target, carried_key_id,
        doors[id].matching_key_id, etc. See a4.core.options for option constructors.
        """
        raise NotImplementedError("Implement your FSM controller in src/a4/q1/fsm_student.py.")
