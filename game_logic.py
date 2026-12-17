# The functional programming engine of the game.
# Every function here receives another function as a parameter (higher-order functions).

from functools import reduce


def apply_lambda(value, function):
    return function(value)


def apply_map(values, function):
    # map() returns an iterator, so list() collects the results.
    return list(map(function, values))


def apply_filter(values, function):
    # filter() keeps the values for which the function returns True.
    return list(filter(function, values))


def apply_reduce(values, function):
    # No initial value: reduce() raises TypeError for an empty list.
    return reduce(function, values)


def make_closure(serving_count, operation):
    # The returned lambda remembers serving_count after make_closure has finished.
    return lambda quantity: operation(quantity, serving_count)


def execute_level(level, function):
    """Run the level's functional operation on its input data and return the result."""
    level_id = level["id"]
    input_data = level["input_data"]

    if level_id == 1:  # Lambda Basics
        return apply_lambda(input_data, function)
    elif level_id == 2:  # Map
        return apply_map(input_data, function)
    elif level_id == 3:  # Filter
        return apply_filter(input_data, function)
    elif level_id == 4:  # Reduce
        return apply_reduce(input_data, function)
    elif level_id == 5:  # Closures: function is a closure created by make_closure()
        return apply_map(input_data, function)
    else:
        raise ValueError("Unsupported level: " + str(level_id))
