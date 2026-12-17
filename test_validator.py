# Simple tests for validator.py. Run with: python test_validator.py
# The reference solutions are kept only in this file.

import copy
import sys

import test_game_logic
from levels import LEVELS
from validator import check_solution, create_function, run_solution

LEVEL_BY_ID = {level["id"]: level for level in LEVELS}

REFERENCE_SOLUTIONS = {
    1: "lambda x: x * 2",
    2: "lambda x: x * 3",
    3: "lambda x: x > 2",
    4: "lambda a, b: a + b",
    5: "lambda q: q * serving_count",
}


def error_message(level_id, source):
    """Return the error text for an invalid solution (or None if it ran)."""
    outcome = run_solution(LEVEL_BY_ID[level_id], source)
    if outcome["success"]:
        return None
    return outcome["error"]


def level_with(level_id, **changes):
    """Return a copy of a level with some values replaced."""
    level = dict(LEVEL_BY_ID[level_id])
    level.update(changes)
    return level


def test_reference_solutions():
    for level_id, source in REFERENCE_SOLUTIONS.items():
        report = check_solution(LEVEL_BY_ID[level_id], source)
        assert report["passed"], (level_id, report["message"])
        assert len(report["results"]) == 1 + len(LEVEL_BY_ID[level_id]["test_cases"])


def test_run_solution_results():
    expected = {1: 6, 2: [6, 9, 12], 3: [5, 4], 4: 14, 5: [4, 8, 12, 20]}
    for level_id, source in REFERENCE_SOLUTIONS.items():
        outcome = run_solution(LEVEL_BY_ID[level_id], source)
        assert outcome == {"success": True, "result": expected[level_id]}, level_id


def test_equivalent_solutions():
    equivalents = {
        1: ["lambda x: x + x", "lambda x: 2 * x", "lambda x: (x * 4) // 2"],
        2: ["lambda x: x + x + x", "lambda x: 3 * x"],
        3: ["lambda x: not x <= 2", "lambda x: 2 < x", "lambda x: x >= 3"],
        4: ["lambda a, b: b + a", "lambda a, b: a - -b"],
        5: ["lambda q: serving_count * q", "lambda q: (q * serving_count)"],
    }
    for level_id, sources in equivalents.items():
        for source in sources:
            assert check_solution(LEVEL_BY_ID[level_id], source)["passed"], source


def test_different_parameter_names():
    assert check_solution(LEVEL_BY_ID[1], "lambda quantity: quantity * 2")["passed"]
    assert check_solution(LEVEL_BY_ID[4], "lambda total, item: total + item")["passed"]
    assert check_solution(LEVEL_BY_ID[5], "lambda amount: amount * serving_count")["passed"]


def test_incorrect_but_valid_expressions():
    wrong = {1: "lambda x: x * 3", 2: "lambda x: x + 3", 3: "lambda x: x < 2",
             4: "lambda a, b: a * b", 5: "lambda q: q + serving_count"}
    for level_id, source in wrong.items():
        report = check_solution(LEVEL_BY_ID[level_id], source)
        assert not report["passed"], source
        # The expression itself was valid, so every case was run.
        assert len(report["results"]) == 1 + len(LEVEL_BY_ID[level_id]["test_cases"])


def test_syntax_errors():
    for source in ["lambda x: x *", "lambda x x * 2", "lambda x: (x * 2", "lambda x: x * * 2"]:
        assert error_message(1, source) == "There is a syntax error in your expression.", source


def test_parameter_counts():
    assert error_message(1, "lambda: 6") == "Your lambda should accept one parameter."
    assert error_message(2, "lambda a, b: a") == "Your lambda should accept one parameter."
    assert error_message(4, "lambda x: x") == "Your lambda should accept two parameters."
    assert error_message(4, "lambda a, b, c: a") == "Your lambda should accept two parameters."


def test_unknown_variables():
    assert error_message(1, "lambda x: y * 2") == "This variable is not defined: y"
    assert error_message(2, "lambda x: x * ingredients") == "This variable is not defined: ingredients"
    # serving_count is only available in the Closures level.
    assert error_message(2, "lambda x: x * serving_count") == "This variable is not defined: serving_count"


def test_division_by_zero():
    assert error_message(1, "lambda x: x // 0") == "Division by zero is not allowed."
    assert error_message(1, "lambda x: x % (x - x)") == "Division by zero is not allowed."
    # Floor division by a non-zero number works.
    assert run_solution(LEVEL_BY_ID[1], "lambda x: (x * 4) // 2")["result"] == 6


def test_empty_input():
    for source in ["", "   ", "\n"]:
        assert error_message(1, source) == "Please enter a lambda expression."
    # An expression that is not a lambda is also rejected.
    assert error_message(1, "3 * 2") == "Please enter a lambda expression."


def test_unsupported_expressions():
    rejected = {
        "lambda x: __import__('os')": "Function calls are not allowed.",
        "lambda x: abs(x)": "Function calls are not allowed.",
        "lambda x: x.real": "Attribute access is not allowed.",
        "lambda x: lambda y: y": "Nested lambdas are not allowed.",
        "lambda x=1: x": "Please use simple parameters only (no defaults or *args).",
        "lambda *x: 1": "Please use simple parameters only (no defaults or *args).",
        "lambda x, /: x": "Please use simple parameters only (no defaults or *args).",
        "lambda x: 'two'": "Only whole numbers are supported.",
        "lambda x: x * 1.5": "Only whole numbers are supported.",
        "lambda x: True": "Only whole numbers are supported.",
        "lambda x: x / 2": "Please use // (floor division) instead of /.",
        "lambda x: 1 < x < 5": "Please compare only two values at a time.",
        "lambda x: [x][0]": "This operation is not supported.",
        "lambda x: [y for y in range(x)]": "This operation is not supported.",
        "lambda x: x if x else 1": "This operation is not supported.",
        "lambda x: x > 1 and x < 5": "This operation is not supported.",
        "lambda x: x ** 2": "This operation is not supported.",
        "lambda x: x << 1": "This operation is not supported.",
        "lambda x: (y := x)": "This operation is not supported.",
        "lambda x: x is 1": "This operation is not supported.",
    }
    for source, message in rejected.items():
        assert error_message(1, source) == message, (source, error_message(1, source))


def test_long_and_complex_expressions():
    too_long = "lambda x: " + "x + " * 70 + "x"
    too_many_nodes = "lambda x: " + " + ".join(["x"] * 30)
    too_deep = "lambda x: " + "-" * 20 + "x"
    many_minus = "lambda x: " + "-" * 240 + "x"
    nested_parentheses = "lambda x: " + "(" * 120 + "x" + ")" * 120
    for source in [too_long, too_many_nodes, too_deep, many_minus]:
        assert error_message(1, source) == "Your expression is too complex.", source[:30]
    # Parentheses only group; they do not appear in the AST, so this is still just x.
    assert run_solution(LEVEL_BY_ID[1], nested_parentheses) == {"success": True, "result": 3}


def test_large_numbers():
    assert error_message(1, "lambda x: x * 10000000") == "This number is too large."
    assert error_message(1, "lambda x: x * 999999 * 999999 * 999999") == "The numbers got too large."


def test_closure_rules():
    assert error_message(5, "lambda q: q * 4") == "Your lambda should use serving_count."
    assert error_message(5, "lambda serving_count: serving_count * 2") == (
        "serving_count is captured from outside; please use another parameter name.")


def test_different_serving_counts():
    source = REFERENCE_SOLUTIONS[5]
    for count in [2, 3, 4]:
        outcome = run_solution(level_with(5, serving_count=count), source)
        assert outcome["result"] == [1 * count, 2 * count, 3 * count, 5 * count]

    # Two closures made from the same text remember different counts.
    serve_two = create_function(level_with(5, serving_count=2), source)
    serve_four = create_function(level_with(5, serving_count=4), source)
    assert serve_two(5) == 10
    assert serve_four(5) == 20
    assert serve_two(5) == 10


def test_result_types():
    assert error_message(3, "lambda x: x % 2") == "Your filter lambda should return True or False."
    assert error_message(2, "lambda x: x > 2") == "Your lambda should return a number."
    assert error_message(1, "lambda x: not x") == "Your lambda should return a number."
    assert error_message(2, "lambda x: (x > 2) + 1") == "Arithmetic on True or False is not supported."


def test_reduce_empty_list():
    outcome = run_solution(level_with(4, input_data=[]), REFERENCE_SOLUTIONS[4])
    assert not outcome["success"]
    assert "reduce needs at least one value" in outcome["error"]


def test_level_data_is_not_changed():
    original = copy.deepcopy(LEVELS)
    for level_id, source in REFERENCE_SOLUTIONS.items():
        check_solution(LEVEL_BY_ID[level_id], source)
    assert LEVELS == original


def traced_run(level_id, source, **changes):
    return run_solution(level_with(level_id, **changes), source, trace=True)


def test_trace_lambda_basics():
    outcome = traced_run(1, "lambda x: x + x")
    assert outcome["success"] and outcome["result"] == 6
    assert outcome["steps"] == [{"inputs": (3,), "output": 6}]


def test_trace_map():
    outcome = traced_run(2, "lambda x: x * 3")
    assert outcome["steps"] == [
        {"inputs": (2,), "output": 6},
        {"inputs": (3,), "output": 9},
        {"inputs": (4,), "output": 12},
    ]


def test_trace_filter_keep_and_remove():
    outcome = traced_run(3, "lambda x: x > 2")
    kept_or_removed = [(step["inputs"][0], step["output"]) for step in outcome["steps"]]
    assert kept_or_removed == [(2, False), (5, True), (1, False), (4, True)]
    assert outcome["result"] == [5, 4]


def test_trace_reduce_accumulator():
    outcome = traced_run(4, "lambda a, b: a + b")
    assert outcome["steps"] == [
        {"inputs": (2, 5), "output": 7},
        {"inputs": (7, 3), "output": 10},
        {"inputs": (10, 4), "output": 14},
    ]
    assert outcome["result"] == 14


def test_trace_closure_serving_count():
    outcome = traced_run(5, "lambda q: q * serving_count")
    assert outcome["serving_count"] == 4
    assert [step["output"] for step in outcome["steps"]] == [4, 8, 12, 20]

    outcome = traced_run(5, "lambda q: q * serving_count", serving_count=2)
    assert outcome["serving_count"] == 2
    assert [step["output"] for step in outcome["steps"]] == [2, 4, 6, 10]


def test_trace_counts_real_calls():
    # One recorded step per real call: n items for map/filter, n - 1 for reduce.
    for level_id, source in REFERENCE_SOLUTIONS.items():
        level = LEVEL_BY_ID[level_id]
        outcome = run_solution(level, source, trace=True)
        if level_id == 1:
            expected_calls = 1
        elif level_id == 4:
            expected_calls = len(level["input_data"]) - 1
        else:
            expected_calls = len(level["input_data"])
        assert len(outcome["steps"]) == expected_calls, level_id


def test_trace_with_wrong_and_invalid_code():
    wrong = traced_run(2, "lambda x: x + 3")
    assert wrong["success"] and wrong["result"] == [5, 6, 7] and len(wrong["steps"]) == 3

    for source, message in [
        ("lambda x: x *", "There is a syntax error in your expression."),
        ("lambda x: abs(x)", "Function calls are not allowed."),
        ("lambda a, b: a", "Your lambda should accept one parameter."),
    ]:
        outcome = traced_run(2, source)
        assert outcome == {"success": False, "error": message, "steps": []}, source

    # A runtime error keeps the steps recorded before it.
    stopped = traced_run(2, "lambda x: 12 // (x - 3)")
    assert stopped["error"] == "Division by zero is not allowed."
    assert stopped["steps"] == [{"inputs": (2,), "output": -12}]


def test_phase_4_engine_regression():
    for test in test_game_logic.ALL_TESTS:
        test()


ALL_TESTS = [
    test_reference_solutions,
    test_run_solution_results,
    test_equivalent_solutions,
    test_different_parameter_names,
    test_incorrect_but_valid_expressions,
    test_syntax_errors,
    test_parameter_counts,
    test_unknown_variables,
    test_division_by_zero,
    test_empty_input,
    test_unsupported_expressions,
    test_long_and_complex_expressions,
    test_large_numbers,
    test_closure_rules,
    test_different_serving_counts,
    test_result_types,
    test_reduce_empty_list,
    test_level_data_is_not_changed,
    test_trace_lambda_basics,
    test_trace_map,
    test_trace_filter_keep_and_remove,
    test_trace_reduce_accumulator,
    test_trace_closure_serving_count,
    test_trace_counts_real_calls,
    test_trace_with_wrong_and_invalid_code,
    test_phase_4_engine_regression,
]


if __name__ == "__main__":
    # run_tests() is shared with test_game_logic.py.
    if test_game_logic.run_tests(ALL_TESTS) > 0:
        sys.exit(1)
