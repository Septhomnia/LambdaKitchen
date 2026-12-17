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


# Level progression: completed_levels is a set of level ids, level_ids is the
# list of playable level ids in order (taken from levels.py).

def is_level_unlocked(level_id, completed_levels, level_ids):
    """The first level is always open; any other level opens after the previous one."""
    position = level_ids.index(level_id)
    if position == 0 or level_id in completed_levels:
        return True
    previous_id = level_ids[position - 1]
    return previous_id in completed_levels


def mark_level_completed(completed_levels, level_id):
    """Add the level to the set. Return True only the first time."""
    if level_id in completed_levels:
        return False
    completed_levels.add(level_id)
    return True


def get_next_level_id(level_id, level_ids):
    """Return the id of the level after level_id, or None for the last level."""
    position = level_ids.index(level_id)
    if position + 1 < len(level_ids):
        return level_ids[position + 1]
    return None


def count_completed(completed_levels, level_ids):
    # Only the playable levels in level_ids are counted.
    return len([level_id for level_id in level_ids if level_id in completed_levels])


# Star scoring: fewer hints give more stars. best_stars maps level id -> best rating.

STARS_PER_LEVEL = 3


def calculate_stars(hints_used):
    """0 hints -> 3 stars, 1 hint -> 2 stars, 2 or 3 hints -> 1 star."""
    return max(1, STARS_PER_LEVEL - hints_used)


def record_best_stars(best_stars, level_id, earned):
    """Keep the higher of the old best rating and the new one, and return it."""
    best_stars[level_id] = max(best_stars.get(level_id, 0), earned)
    return best_stars[level_id]


def count_total_stars(best_stars, level_ids):
    # One best rating per playable level, so the same level is never added twice.
    return sum(best_stars.get(level_id, 0) for level_id in level_ids)


def max_total_stars(level_ids):
    return STARS_PER_LEVEL * len(level_ids)
