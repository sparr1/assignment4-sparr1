
    
  
"""Student-facing starter file for Q2.

Start here, then read these support files as needed:

    - a4.core.behavior_tree (behavior_tree.py): Defines a BehaviorTreeController interface,
        plus SequenceNode, FallbackNode, ConditionNode, and ActionNode classes.
    - a4.core.options (options.py): Constructs high-level options (same as those in Q1).
    - a4.core.household_env.ControllerObservation (household_env.py): A symbolic
        state data structure processed by behavior tree nodes, with helpers
        including goal_reachable, current_door_target, reachable_keys,
        nearest_charger_id, battery_low, and can_safely_reach(target_id).

Run with: python -m a4 eval q2 student
"""

from a4.core.behavior_tree import (
    ActionNode,
    BehaviorNode,
    BehaviorTreeController,
    ConditionNode,
    FallbackNode,
    SequenceNode,
)
from a4.core.household_env import ControllerObservation
from a4.core.options import ChargeAt, GoToGoal, NavigateTo, OptionCall, PickupKey, UnlockDoor


class StudentBehaviorTreeController(BehaviorTreeController):
    """Reactive behavior tree for the stochastic Q2 household task.

    Tick the tree once per primitive step. Compose a priority list with
    FallbackNode and gate each branch's action on a precondition with a
    SequenceNode(Condition, Action). Earlier children win.

    Your controller may keep a small amount of internal state across ticks
    (e.g., a latch that stores a recovery decision while in transit), but a
    purely stateless tree is also valid (you may just spend a few extra ticks
    flickering near a threshold between decision branches).

    See ControllerObservation for symbolic state helper methods, including: at,
    battery_low, nearest_charger_id, goal_reachable, current_door_target,
    is_reachable, carried_key_id, and doors[id].matching_key_id. See
    a4.core.options.OptionCall for the option constructors.
    """

    def __init__(self) -> None:
        """Initialize controller-internal state and build the tree."""
        self.charge_target: str | None = None
        super().__init__()

    def reset(self) -> None:
        super().reset()
        self.charge_target = None

    @staticmethod
    def _task_target(obs: ControllerObservation) -> str:
        if obs.goal_reachable:
            return "goal"
        door = obs.current_door_target
        return door if obs.can_unlock(door) else obs.doors[door].matching_key_id

    def _needs_charge(self, obs: ControllerObservation) -> bool:
        if obs.battery_level == obs.battery_capacity:
            self.charge_target = None
            return False
        if self.charge_target is not None:
            return True

        target = self._task_target(obs)
        
        if obs.can_safely_reach(target, extra_buffer=3):
            return False
        if target == "goal":
            destination = obs.goal_position
        elif target in obs.doors:
            destination = obs.doors[target].position
        else:
            destination = obs.keys[target].position

        distances = obs.reachable_charger_distances()
        pads = [pad for pad, distance in distances.items() if distance + 3 < obs.battery_level]
        if not pads:
            pads = [pad for pad, distance in distances.items() if distance < obs.battery_level]
        if not pads:
            return False

        def rank(pad):
            x, y = obs.chargers[pad].position
            return abs(x - destination[0]) + abs(y - destination[1]), distances[pad], pad

        self.charge_target = min(pads, key=rank)
        return True

    def _charge_option(self, obs: ControllerObservation) -> OptionCall:
        if obs.at(self.charge_target):
            return ChargeAt(self.charge_target)
        return NavigateTo(self.charge_target)

    def build_tree(self) -> BehaviorNode:
        def task_branch(name, predicate, option):
            return SequenceNode(
                ConditionNode(name, lambda obs: self.charge_target is None and predicate(obs)),
                ActionNode(name, option),
            )

        def target_is_door(obs):
            return not obs.goal_reachable and obs.can_unlock(obs.current_door_target)

        def target_is_key(obs):
            return not obs.goal_reachable and not obs.can_unlock(obs.current_door_target)

        def unlock_or_approach(obs):
            door = obs.current_door_target
            return UnlockDoor(door) if obs.at(door) else NavigateTo(door)

        def pick_up_or_approach(obs):
            key = obs.doors[obs.current_door_target].matching_key_id
            return PickupKey(key) if obs.at(key) else NavigateTo(key)

        return FallbackNode(
            SequenceNode(ConditionNode("Needs charge", self._needs_charge),
                         ActionNode("Recharge", self._charge_option)),
            task_branch("Reach goal", lambda obs: obs.goal_reachable, lambda obs: GoToGoal()),
            task_branch("Unlock door", target_is_door, unlock_or_approach),
            task_branch("Get matching key", target_is_key, pick_up_or_approach),
        )


