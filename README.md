# Assignment 4

Assignment 4 for CSCI 1952-D (Spring 2026).

## Setup

This assignment doesn't use ROS 2, so it uses a new Conda environment. Create
and activate the assignment environment, then install the package in editable mode:

```bash
conda create -n a4 python=3.11
conda activate a4
pip install -e .
```

## Problem Setting: Household Environment

Both questions in this assignment use the Household domain, a fully observable grid-world environment with:

- One robot
- One or more locked doors, each with exactly one matching key
- Zero or more distractor keys
- One or more charging pads
- One goal cell

The robot must navigate through the household, unlocking doors as necessary, to reach the goal cell.

**Key mechanics**:

- The robot can only hold one key at once.
- Primitive actions are in the global frame: `UP`, `DOWN`, `LEFT`, `RIGHT`, `INTERACT`, and `WAIT`.
- High-level skills are modeled as options and may execute over multiple primitive timesteps.
- `PickupKey(key_id)` will swap to the target key if the robot is already holding a different key.
- `UnlockDoor(door_id)` consumes the matching key and leaves the door permanently open.
- The robot's battery decreases after each primitive timestep, including failed actions.
- If the robot's battery is fully depleted before it reaches the goal, the episode ends in failure.

In Question 1, the environment is deterministic. Question 2 adds seeded stochastic option failures.

For both questions, we provide options implementing high-level skills in this environment. Your task
is to write high-level policies using a finite state machine (Q1) and a behavior tree (Q2).

## Question 1: Finite State Machine (FSM)

Implement a hand-authored finite-state controller in [`src/a4/q1/fsm_student.py`](src/a4/q1/fsm_student.py).

Your controller will only be called once the current option has terminated. It should:

1. Inspect the current sensor observation.
2. Update its internal state.
3. Return the next option to execute.

Predefined option constructors are exported from `a4.core.options`:

- `NavigateTo(target_id)`
- `PickupKey(key_id)`
- `UnlockDoor(door_id)`
- `ChargeAt(charger_id)`
- `GoToGoal()`

Evaluate your Q1 controller with:

```bash
# Run all test cases for Q1 without visualization
python -m a4 eval q1 student

# Run one test case for Q1 (seed 17) with visualization
python -m a4 eval q1 student --seed 17 --render
```

## Question 2: Behavior Tree (BT)

Implement a reactive behavior tree in [`src/a4/q2/bt_student.py`](src/a4/q2/bt_student.py).

Unlike in Q1, the behavior tree is ticked every primitive timestep, to allow the
high-level controller to react to stochastic option failures or changing battery state.

Evaluate your Q2 controller with:

```bash
# Run all test cases for Q2 without visualization
python -m a4 eval q2 student

# Run one test case for Q2 (seed 19) with visualization
python -m a4 eval q2 student --seed 19 --render
```

## Full Test Suite

You can run the same public evaluation suites used by the GitHub Actions autograder with:

```bash
python -m a4 test
```

You can also run one question at a time:

```bash
python -m a4 test --question q1
python -m a4 test --question q2
```
