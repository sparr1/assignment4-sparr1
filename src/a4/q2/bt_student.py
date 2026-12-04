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
from a4.core.options import OptionCall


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
        self.recovering = False
        super().__init__()

    def reset(self) -> None:
        """Reset per-episode BT state."""
        super().reset()
        self.recovering = False

    def build_tree(self) -> BehaviorNode:
        """Return the root BehaviorNode for the policy."""
        raise NotImplementedError("Implement your behavior tree in src/a4/q2/bt_student.py.")
