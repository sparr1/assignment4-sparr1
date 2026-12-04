"""Command-line entrypoint for Assignment 4."""

import argparse
from collections.abc import Callable

from a4.core.behavior_tree import BehaviorTreeController
from a4.core.evaluation import (
    DEFAULT_Q1_SEEDS,
    DEFAULT_Q2_SEEDS,
    EvaluationSummary,
    evaluate_behavior_tree,
    evaluate_fsm,
    failed_episode_from_exception,
    run_behavior_tree_episode,
    run_fsm_episode,
)
from a4.core.fsm import FiniteStateController


def load_fsm_controller(policy: str) -> Callable[[], FiniteStateController]:
    """Load an FSM controller factory by name."""
    if policy == "student":
        from a4.q1.fsm_student import StudentFSMController

        return StudentFSMController
    if policy == "instructor":
        from a4.q1.fsm_instructor import InstructorFSMController

        return InstructorFSMController

    raise ValueError(f"Unknown Q1 policy: {policy}")


def load_bt_controller(policy: str) -> Callable[[], BehaviorTreeController]:
    """Load a BT controller factory by name."""
    if policy == "student":
        from a4.q2.bt_student import StudentBehaviorTreeController

        return StudentBehaviorTreeController
    if policy == "instructor":
        from a4.q2.bt_instructor import InstructorBehaviorTreeController

        return InstructorBehaviorTreeController
    raise ValueError(f"Unknown Q2 policy: {policy}")


def make_fsm_controller_factory(policy: str) -> Callable[[], FiniteStateController]:
    """Create an FSM factory that also captures import-time controller errors."""

    def factory() -> FiniteStateController:
        return load_fsm_controller(policy)()

    return factory


def make_bt_controller_factory(policy: str) -> Callable[[], BehaviorTreeController]:
    """Create a BT factory that also captures import-time controller errors."""

    def factory() -> BehaviorTreeController:
        return load_bt_controller(policy)()

    return factory


def print_summary(summary: EvaluationSummary) -> None:
    """Print a compact evaluation summary."""
    print(f"successes: {summary.successes}/{summary.total}")
    print(f"average primitive steps: {summary.average_steps:.2f}")
    if not any(summary.failures):
        print("failures: none")
        return
    print("failures:")
    for seed, failure in zip(summary.seeds, summary.failures, strict=True):
        if failure is not None:
            print(f"  seed {seed}: {failure}")


def print_test_summary(question: str, summary: EvaluationSummary) -> None:
    """Print a public test-suite summary with seed-level failures."""
    print(f"{question} public suite")
    print(f"successes: {summary.successes}/{summary.total}")
    print(f"average primitive steps: {summary.average_steps:.2f}")
    for seed, failure in zip(summary.seeds, summary.failures, strict=True):
        if failure is not None:
            print(f"seed {seed}: {failure}")


def run_public_tests(question: str | None = None, policy: str = "student") -> int:
    """Run the public evaluation suites for one controller policy."""
    failed = False

    if question in (None, "q1"):
        controller_factory = make_fsm_controller_factory(policy)
        summary = evaluate_fsm(controller_factory, seeds=DEFAULT_Q1_SEEDS)
        print_test_summary("Q1", summary)
        failed = failed or summary.successes != summary.total

    if question in (None, "q2"):
        if question is None:
            print()
        controller_factory = make_bt_controller_factory(policy)
        summary = evaluate_behavior_tree(controller_factory, seeds=DEFAULT_Q2_SEEDS)
        print_test_summary("Q2", summary)
        failed = failed or summary.successes != summary.total

    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(description="Assignment 4 runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    eval_parser = subparsers.add_parser(
        "eval",
        help="Evaluate a controller on one seed or the public suite.",
    )
    eval_parser.add_argument("question", choices=("q1", "q2"))
    eval_parser.add_argument("policy", help="student or instructor (Q1 only)")
    eval_parser.add_argument(
        "--seed",
        type=int,
        help="Run a single seeded episode instead of the full suite.",
    )
    eval_parser.add_argument("--render", action="store_true", help="Open the visual debugger.")

    test_parser = subparsers.add_parser(
        "test",
        help="Run the public student evaluation suites.",
    )
    test_parser.add_argument(
        "--question",
        choices=("q1", "q2"),
        help="Run only one question's public suite.",
    )
    test_parser.add_argument(
        "--policy",
        choices=("student", "instructor"),
        default="student",
        help=argparse.SUPPRESS,
    )

    return parser


def main() -> None:
    """Parse CLI arguments and dispatch to the requested evaluation command."""
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "test":
            raise SystemExit(run_public_tests(args.question, args.policy))

        if args.question == "q1":
            controller_factory = make_fsm_controller_factory(args.policy)
            if args.seed is not None:
                try:
                    controller = controller_factory()
                except Exception as error:
                    result = failed_episode_from_exception(args.seed, error)
                else:
                    result = run_fsm_episode(controller, seed=args.seed, render=args.render)
                print(f"success: {result.success}")
                print(f"primitive steps: {result.primitive_steps}")
                print(f"failure reason: {result.failure_reason}")
                print("option history:")
                for entry in result.option_history:
                    print(f"  {entry}")
            else:
                summary = evaluate_fsm(
                    controller_factory,
                    seeds=DEFAULT_Q1_SEEDS,
                    render=args.render,
                )
                print_summary(summary)
            return

        controller_factory = make_bt_controller_factory(args.policy)
        if args.seed is not None:
            try:
                controller = controller_factory()
            except Exception as error:
                result = failed_episode_from_exception(args.seed, error)
            else:
                result = run_behavior_tree_episode(
                    controller,
                    seed=args.seed,
                    render=args.render,
                )
            print(f"success: {result.success}")
            print(f"primitive steps: {result.primitive_steps}")
            print(f"failure reason: {result.failure_reason}")
            print("tick trace:")
            for entry in result.option_history:
                print(f"  {entry}")
        else:
            summary = evaluate_behavior_tree(
                controller_factory,
                seeds=DEFAULT_Q2_SEEDS,
                render=args.render,
            )
            print_summary(summary)
    except NotImplementedError as error:
        print(error)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
