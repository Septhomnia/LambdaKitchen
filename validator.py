# Turns a player's lambda expression (text) into a Python function, safely.
#
# The text is never run as Python code. Instead it is parsed into an AST
# (a tree that describes the expression), every node of the tree is checked
# against a small list of allowed operations, and then the tree is evaluated
# by our own code. This is a restricted evaluator for the game, not a
# general Python sandbox.

import ast

from game_logic import execute_level, make_closure

MAX_SOURCE_LENGTH = 256
MAX_NODES = 64
MAX_DEPTH = 12
MAX_CONSTANT = 1_000_000
MAX_RESULT = 10**12

CAPTURED_NAME = "serving_count"
CLOSURES_LEVEL_ID = 5
FILTER_LEVEL_ID = 3

# How many parameters the player's lambda must accept, by level id.
PARAMETER_COUNTS = {1: 1, 2: 1, 3: 1, 4: 2, 5: 1}

# Allowed operators. Each AST operator type is mapped to a lambda that performs it.
BINARY_OPERATORS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.FloorDiv: lambda a, b: a // b,
    ast.Mod: lambda a, b: a % b,
}

UNARY_OPERATORS = {
    ast.UAdd: lambda a: +a,
    ast.USub: lambda a: -a,
    ast.Not: lambda a: not a,
}

COMPARISON_OPERATORS = {
    ast.Eq: lambda a, b: a == b,
    ast.NotEq: lambda a, b: a != b,
    ast.Lt: lambda a, b: a < b,
    ast.LtE: lambda a, b: a <= b,
    ast.Gt: lambda a, b: a > b,
    ast.GtE: lambda a, b: a >= b,
}

UNSUPPORTED_MESSAGE = "This operation is not supported."


def create_function(level, source):
    """Check the player's lambda text and return a Python function for this level."""
    source = source.strip()
    if source == "":
        raise ValueError("Please enter a lambda expression.")
    if len(source) > MAX_SOURCE_LENGTH:
        raise ValueError("Your expression is too complex.")

    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError:
        raise ValueError("There is a syntax error in your expression.")
    except (RecursionError, MemoryError):
        raise ValueError("Your expression is too complex.")

    lambda_node = tree.body
    if not isinstance(lambda_node, ast.Lambda):
        raise ValueError("Please enter a lambda expression.")

    if len(list(ast.walk(tree))) > MAX_NODES or get_depth(tree) > MAX_DEPTH:
        raise ValueError("Your expression is too complex.")

    level_id = level["id"]
    parameter_names = check_parameters(lambda_node.args, level_id)

    allowed_names = list(parameter_names)
    if level_id == CLOSURES_LEVEL_ID:
        allowed_names.append(CAPTURED_NAME)
        if not uses_name(lambda_node.body, CAPTURED_NAME):
            raise ValueError("Your lambda should use " + CAPTURED_NAME + ".")

    # The whole expression is validated before anything is evaluated.
    validate_node(lambda_node.body, allowed_names)

    body = lambda_node.body

    if level_id == CLOSURES_LEVEL_ID:
        def evaluate_with_count(quantity, count):
            variables = {parameter_names[0]: quantity, CAPTURED_NAME: count}
            return check_result_type(level_id, evaluate_node(body, variables))

        # make_closure() returns a lambda that remembers serving_count.
        return make_closure(level[CAPTURED_NAME], evaluate_with_count)

    # player_function is itself a closure: it remembers body and parameter_names.
    def player_function(*values):
        variables = dict(zip(parameter_names, values))
        return check_result_type(level_id, evaluate_node(body, variables))

    return player_function


def get_depth(node):
    children = list(ast.iter_child_nodes(node))
    if not children:
        return 1
    return 1 + max(get_depth(child) for child in children)


def check_parameters(arguments, level_id):
    """Check the lambda's parameter list and return the parameter names."""
    if (arguments.posonlyargs or arguments.kwonlyargs or arguments.vararg
            or arguments.kwarg or arguments.defaults):
        raise ValueError("Please use simple parameters only (no defaults or *args).")

    names = [argument.arg for argument in arguments.args]
    expected_count = PARAMETER_COUNTS.get(level_id)
    if expected_count is None:
        raise ValueError("Unsupported level: " + str(level_id))

    if len(names) != expected_count:
        if expected_count == 1:
            raise ValueError("Your lambda should accept one parameter.")
        raise ValueError("Your lambda should accept two parameters.")

    if level_id == CLOSURES_LEVEL_ID and CAPTURED_NAME in names:
        raise ValueError(CAPTURED_NAME + " is captured from outside; "
                         "please use another parameter name.")
    return names


def uses_name(node, name):
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and child.id == name:
            return True
    return False


def validate_node(node, allowed_names):
    """Raise ValueError if the node, or anything inside it, is not allowed."""
    if isinstance(node, ast.Constant):
        # type() is used because True and False also count as int in Python.
        if type(node.value) is not int:
            raise ValueError("Only whole numbers are supported.")
        if abs(node.value) > MAX_CONSTANT:
            raise ValueError("This number is too large.")

    elif isinstance(node, ast.Name):
        if node.id not in allowed_names:
            raise ValueError("This variable is not defined: " + node.id)

    elif isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Div):
            raise ValueError("Please use // (floor division) instead of /.")
        if type(node.op) not in BINARY_OPERATORS:
            raise ValueError(UNSUPPORTED_MESSAGE)
        validate_node(node.left, allowed_names)
        validate_node(node.right, allowed_names)

    elif isinstance(node, ast.UnaryOp):
        if type(node.op) not in UNARY_OPERATORS:
            raise ValueError(UNSUPPORTED_MESSAGE)
        validate_node(node.operand, allowed_names)

    elif isinstance(node, ast.Compare):
        if len(node.ops) != 1:
            raise ValueError("Please compare only two values at a time.")
        if type(node.ops[0]) not in COMPARISON_OPERATORS:
            raise ValueError(UNSUPPORTED_MESSAGE)
        validate_node(node.left, allowed_names)
        validate_node(node.comparators[0], allowed_names)

    elif isinstance(node, ast.Call):
        raise ValueError("Function calls are not allowed.")
    elif isinstance(node, ast.Attribute):
        raise ValueError("Attribute access is not allowed.")
    elif isinstance(node, ast.Lambda):
        raise ValueError("Nested lambdas are not allowed.")
    else:
        raise ValueError(UNSUPPORTED_MESSAGE)


def evaluate_node(node, variables):
    """Compute the value of an already validated node."""
    if isinstance(node, ast.Constant):
        return node.value

    if isinstance(node, ast.Name):
        return variables[node.id]

    if isinstance(node, ast.BinOp):
        left = evaluate_node(node.left, variables)
        right = evaluate_node(node.right, variables)
        if type(left) is bool or type(right) is bool:
            raise ValueError("Arithmetic on True or False is not supported.")
        if isinstance(node.op, (ast.FloorDiv, ast.Mod)) and right == 0:
            raise ValueError("Division by zero is not allowed.")
        result = BINARY_OPERATORS[type(node.op)](left, right)
        return check_size(result)

    if isinstance(node, ast.UnaryOp):
        operand = evaluate_node(node.operand, variables)
        if not isinstance(node.op, ast.Not) and type(operand) is bool:
            raise ValueError("Arithmetic on True or False is not supported.")
        return UNARY_OPERATORS[type(node.op)](operand)

    if isinstance(node, ast.Compare):
        left = evaluate_node(node.left, variables)
        right = evaluate_node(node.comparators[0], variables)
        return COMPARISON_OPERATORS[type(node.ops[0])](left, right)

    # validate_node() makes sure this line is never reached.
    raise ValueError(UNSUPPORTED_MESSAGE)


def check_size(number):
    if abs(number) > MAX_RESULT:
        raise ValueError("The numbers got too large.")
    return number


def check_result_type(level_id, result):
    if level_id == FILTER_LEVEL_ID:
        if type(result) is not bool:
            raise ValueError("Your filter lambda should return True or False.")
    elif type(result) is not int:
        raise ValueError("Your lambda should return a number.")
    return result


def make_traced_function(function, steps):
    """Wrap function so that every call is written down in steps.

    traced_function is a closure: it remembers function and steps from here.
    map(), filter() and reduce() call it exactly like the original function,
    so the visualizer shows the real calls, not a second run.
    """
    def traced_function(*inputs):
        output = function(*inputs)
        steps.append({"inputs": inputs, "output": output})
        return output

    return traced_function


def run_solution(level, source, trace=False):
    """Validate the player's lambda and run it on the level's input.

    With trace=True, every real call made by map(), filter(), reduce() or the
    closure is recorded in "steps". The function is not called again for this.
    """
    steps = []
    try:
        function = create_function(level, source)
        if trace:
            function = make_traced_function(function, steps)
        outcome = {"success": True, "result": execute_level(level, function)}
    except ValueError as error:
        outcome = {"success": False, "error": str(error)}
    except TypeError:
        # For example, reduce() on an empty list without an initial value.
        outcome = {"success": False, "error": "This input cannot be processed "
                                              "(reduce needs at least one value)."}

    if trace:
        outcome["steps"] = steps
        if CAPTURED_NAME in level:
            outcome[CAPTURED_NAME] = level[CAPTURED_NAME]
    return outcome


def check_solution(level, source):
    """Run the player's lambda on the challenge and on the extra test cases."""
    challenge = {"input_data": level["input_data"], "expected_output": level["expected_output"]}
    if CAPTURED_NAME in level:
        challenge[CAPTURED_NAME] = level[CAPTURED_NAME]
    cases = [challenge] + level["test_cases"]

    results = []
    for case in cases:
        # A copy of the level with this case's input (and serving_count).
        case_level = dict(level)
        case_level.update(case)

        outcome = run_solution(case_level, source)
        if not outcome["success"]:
            return {"passed": False, "message": outcome["error"], "results": results}

        results.append({
            "input": case["input_data"],
            "serving_count": case.get(CAPTURED_NAME),
            "expected": case["expected_output"],
            "actual": outcome["result"],
            "passed": outcome["result"] == case["expected_output"],
        })

    passed_count = len([result for result in results if result["passed"]])
    if passed_count == len(results):
        message = "Order complete! All " + str(len(results)) + " checks passed."
    else:
        message = str(passed_count) + " of " + str(len(results)) + " checks passed."
    return {"passed": passed_count == len(results), "message": message, "results": results}
