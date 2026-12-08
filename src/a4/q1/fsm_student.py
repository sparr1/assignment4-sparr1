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

from collections import deque
from enum import Enum, auto

from a4.core.fsm import FiniteStateController
from a4.core.household_env import CellCode, ControllerObservation
from a4.core.options import ChargeAt, GoToGoal, NavigateTo, OptionCall, PickupKey, UnlockDoor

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
        if self.state == FSMState.NAVIGATE_TO_CHARGER and observation.at(self.charge_target_id):
            self.state = FSMState.CHARGE
            return ChargeAt(self.charge_target_id)

        self.target_door_id = observation.current_door_target
        if observation.goal_reachable:
            self.state = FSMState.GO_TO_GOAL
            target = "goal"
            position = observation.goal_position
            option = GoToGoal()
        else:
            door = observation.doors[self.target_door_id]
            self.target_key_id = door.matching_key_id
            if observation.can_unlock(self.target_door_id):
                target = self.target_door_id
                position = door.position
                if observation.at(target):
                    self.state = FSMState.UNLOCK_DOOR
                    option = UnlockDoor(target)
                else:
                    self.state = FSMState.NAVIGATE_TO_DOOR
                    option = NavigateTo(target)
            else:
                target = self.target_key_id
                position = observation.keys[target].position
                if observation.at(target):
                    self.state = FSMState.PICKUP_KEY
                    option = PickupKey(target)
                else:
                    self.state = FSMState.NAVIGATE_TO_KEY
                    option = NavigateTo(target)

        if target == "goal":
            safe = observation.primitive_distance_to(target) <= observation.battery_level
        else:
            safe = observation.can_safely_reach(target, extra_buffer=1)
        if safe:
            return option

        distances = self._distances_from_target(observation, position)
        pads = observation.reachable_charger_distances()
        candidates = [pad for pad, cost in pads.items() if cost < observation.battery_level]
        if candidates:
            pad = min(candidates, key=lambda p: (distances[observation.chargers[p].position],
                                                  pads[p], p))
            self.charge_target_id = pad
            if not observation.at(pad):
                self.state = FSMState.NAVIGATE_TO_CHARGER
                return NavigateTo(pad)
            if observation.battery_level < observation.battery_capacity:
                self.state = FSMState.CHARGE
                return ChargeAt(pad)
        return option

    @staticmethod
    def _distances_from_target(observation, position):
        """Walking distance to the target from each reachable pad.

        For a locked door, seeding its cell counts the final adjacent step
        equally for every candidate pad.
        """
        grid = observation.raw_observation["grid"]
        height, width = grid.shape
        distance = {position: 0}
        frontier = deque([position])
        while frontier:
            x, y = frontier.popleft()
            for neighbor in ((x-1, y), (x+1, y), (x, y-1), (x, y+1)):
                nx, ny = neighbor
                if not (0 <= nx < width and 0 <= ny < height) or neighbor in distance:
                    continue
                if grid[ny, nx] in (-1, CellCode.WALL, CellCode.LOCKED_DOOR):
                    continue
                distance[neighbor] = distance[x, y] + 1
                frontier.append(neighbor)
        return distance
