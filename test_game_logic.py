# Simple tests for game_logic.py. Run with: python test_game_logic.py
# The reference solutions (lambdas) are kept only in this file.

import sys

from game_logic import (
    apply_lambda,
    apply_map,
    apply_filter,
    apply_reduce,
    make_closure,
    execute_level,
    is_level_unlocked,
    mark_level_completed,
    get_next_level_id,
    count_completed,
    calculate_stars,
    record_best_stars,
    count_total_stars,
    max_total_stars,
)
from levels import LEVELS


def multiply(quantity, count):
    return quantity * count


def test_lambda():
    assert apply_lambda(3, lambda x: x * 2) == 6
    assert apply_lambda(10, lambda x: x * 2) == 20


def test_map():
    assert apply_map([2, 3, 4], lambda x: x * 3) == [6, 9, 12]
    assert apply_map([1, 1], lambda x: x * 3) == [3, 3]


def test_filter():
    assert apply_filter([2, 5, 1, 4], lambda x: x > 2) == [5, 4]
    assert apply_filter([3, 0, 7], lambda x: x > 2) == [3, 7]


def test_reduce():
    assert apply_reduce([2, 5, 3, 4], lambda a, b: a + b) == 14
    assert apply_reduce([10], lambda a, b: a + b) == 10


def test_closure():
    serve_four = make_closure(4, lambda quantity, count: quantity * count)
    assert apply_map([1, 2, 3, 5], serve_four) == [4, 8, 12, 20]


def test_equivalent_lambdas():
    assert apply_lambda(3, lambda x: x * 2) == apply_lambda(3, lambda x: x + x)
    assert apply_map([2, 3, 4], lambda x: x * 3) == apply_map([2, 3, 4], lambda x: x + x + x)
    assert apply_filter([2, 5, 1, 4], lambda x: x > 2) == apply_filter([2, 5, 1, 4], lambda x: not x <= 2)
    assert apply_reduce([2, 5, 3, 4], lambda a, b: a + b) == apply_reduce([2, 5, 3, 4], lambda a, b: b + a)


def test_two_closures_are_independent():
    serve_two = make_closure(2, multiply)
    serve_four = make_closure(4, multiply)
    ingredients = [1, 2, 3]
    assert apply_map(ingredients, serve_two) == [2, 4, 6]
    assert apply_map(ingredients, serve_four) == [4, 8, 12]
    # Creating serve_four did not change the value remembered by serve_two.
    assert serve_two(5) == 10


def test_empty_lists():
    assert apply_map([], lambda x: x * 3) == []
    assert apply_filter([], lambda x: x > 2) == []


def test_reduce_empty_list_raises_error():
    error_raised = False
    try:
        apply_reduce([], lambda a, b: a + b)
    except TypeError:
        error_raised = True
    assert error_raised


def test_inputs_are_not_changed():
    ingredients = [2, 5, 1, 4]
    original = list(ingredients)

    apply_map(ingredients, lambda x: x * 3)
    apply_filter(ingredients, lambda x: x > 2)
    apply_reduce(ingredients, lambda a, b: a + b)
    apply_map(ingredients, make_closure(4, multiply))

    assert ingredients == original


def test_execute_level_with_level_data():
    solutions = {
        1: lambda x: x * 2,
        2: lambda x: x * 3,
        3: lambda x: x > 2,
        4: lambda a, b: a + b,
    }
    for level in LEVELS:
        if level["id"] == 5:
            function = make_closure(level["serving_count"], lambda quantity, count: quantity * count)
        else:
            function = solutions[level["id"]]

        original_input = level["input_data"]
        if isinstance(original_input, list):
            original_input = list(original_input)

        result = execute_level(level, function)
        assert result == level["expected_output"], level["name"]
        assert level["input_data"] == original_input


def test_execute_level_unsupported():
    error_raised = False
    try:
        execute_level({"id": 99, "input_data": [1, 2]}, lambda x: x)
    except ValueError:
        error_raised = True
    assert error_raised


# Each test function is passed as a value in this list, then called in the loop.
PLAYABLE_IDS = [level["id"] for level in LEVELS]


def test_first_level_is_unlocked():
    completed = set()
    assert is_level_unlocked(1, completed, PLAYABLE_IDS)
    for level_id in [2, 3, 4, 5]:
        assert not is_level_unlocked(level_id, completed, PLAYABLE_IDS), level_id


def test_levels_unlock_in_order():
    completed = {1}
    assert is_level_unlocked(2, completed, PLAYABLE_IDS)
    assert not is_level_unlocked(3, completed, PLAYABLE_IDS)
    completed.update([2, 3])
    assert is_level_unlocked(4, completed, PLAYABLE_IDS)
    assert not is_level_unlocked(5, completed, PLAYABLE_IDS)
    # Completed levels stay open.
    for level_id in [1, 2, 3]:
        assert is_level_unlocked(level_id, completed, PLAYABLE_IDS)


def test_mark_level_completed_once():
    completed = set()
    assert mark_level_completed(completed, 1) is True
    assert mark_level_completed(completed, 1) is False
    assert completed == {1}
    assert count_completed(completed, PLAYABLE_IDS) == 1


def test_next_level_id():
    assert get_next_level_id(1, PLAYABLE_IDS) == 2
    assert get_next_level_id(4, PLAYABLE_IDS) == 5
    assert get_next_level_id(5, PLAYABLE_IDS) is None


def test_count_completed():
    assert count_completed(set(), PLAYABLE_IDS) == 0
    assert count_completed({1, 2, 3, 4, 5}, PLAYABLE_IDS) == 5
    # Ids that are not playable levels are not counted.
    assert count_completed({1, 99}, PLAYABLE_IDS) == 1


def test_calculate_stars():
    assert calculate_stars(0) == 3
    assert calculate_stars(1) == 2
    assert calculate_stars(2) == 1
    assert calculate_stars(3) == 1


def test_record_best_stars_keeps_the_best():
    best = {}
    assert record_best_stars(best, 1, 1) == 1
    assert record_best_stars(best, 1, 3) == 3  # a better replay improves it
    assert record_best_stars(best, 1, 2) == 3  # a worse replay does not lower it
    assert best == {1: 3}


def test_total_stars():
    assert max_total_stars(PLAYABLE_IDS) == 15
    assert count_total_stars({}, PLAYABLE_IDS) == 0
    assert count_total_stars({1: 3, 2: 1}, PLAYABLE_IDS) == 4
    # Ids that are not playable levels are not counted.
    assert count_total_stars({1: 3, 99: 3}, PLAYABLE_IDS) == 3
    all_best = {level_id: 3 for level_id in PLAYABLE_IDS}
    assert count_total_stars(all_best, PLAYABLE_IDS) == max_total_stars(PLAYABLE_IDS)


ALL_TESTS = [
    test_lambda,
    test_map,
    test_filter,
    test_reduce,
    test_closure,
    test_equivalent_lambdas,
    test_two_closures_are_independent,
    test_empty_lists,
    test_reduce_empty_list_raises_error,
    test_inputs_are_not_changed,
    test_execute_level_with_level_data,
    test_execute_level_unsupported,
    test_first_level_is_unlocked,
    test_levels_unlock_in_order,
    test_mark_level_completed_once,
    test_next_level_id,
    test_count_completed,
    test_calculate_stars,
    test_record_best_stars_keeps_the_best,
    test_total_stars,
]


def run_tests(tests):
    """Run every test, print the results and return the number of failures."""
    failures = 0
    for test in tests:
        try:
            test()
            print("PASS", test.__name__)
        except AssertionError as error:
            # ascii() keeps symbols such as → printable on any console.
            print("FAIL", test.__name__, ascii(str(error)))
            failures += 1
        except Exception as error:
            # An unexpected error also counts as a failure.
            print("ERROR", test.__name__, type(error).__name__, ascii(str(error)))
            failures += 1
    print(len(tests) - failures, "of", len(tests), "tests passed")
    return failures


if __name__ == "__main__":
    # A non-zero exit code tells other tools that a test failed.
    if run_tests(ALL_TESTS) > 0:
        sys.exit(1)
