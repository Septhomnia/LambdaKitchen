# The functional programming engine of the game.
# Each function below takes another function as a parameter, so each one is a
# higher-order function. Functions are first-class values in Python: they can be
# passed around, stored and returned like numbers.

from functools import reduce


# Level 1, lambda: a function is a value, so we can receive it and call it.
def apply_lambda(value, function):
    return function(value)


# Level 2, map(): calls the function on every item and collects the results.
# map() returns an iterator, so list() is needed to get a list.
def apply_map(values, function):
    return list(map(function, values))


# Level 3, filter(): keeps only the items for which the function returns True.
def apply_filter(values, function):
    return list(filter(function, values))


# Level 4, reduce(): combines the list into one value, two values at a time.
# Without an initial value, reduce() raises TypeError for an empty list.
def apply_reduce(values, function):
    return reduce(function, values)


# Level 5, closure: the returned lambda remembers serving_count,
# even after make_closure() has finished running.
def make_closure(serving_count, operation):
    return lambda quantity: operation(quantity, serving_count)


# Chooses the higher-order function of the level and passes the player's function to it.
def execute_level(level, function):
    level_id = level["id"]
    input_data = level["input_data"]

    if level_id == 1:
        return apply_lambda(input_data, function)
    if level_id == 2:
        return apply_map(input_data, function)
    if level_id == 3:
        return apply_filter(input_data, function)
    if level_id == 4:
        return apply_reduce(input_data, function)
    if level_id == 5:
        # Here function is already a closure made by make_closure().
        return apply_map(input_data, function)
    raise ValueError("Unsupported level: " + str(level_id))


# --- Level progression ---
# completed_levels is a set of level ids; level_ids lists the playable levels in order.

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
    """Count only the playable levels in level_ids."""
    count = 0
    for level_id in level_ids:
        if level_id in completed_levels:
            count += 1
    return count


# --- Star scoring ---
# Fewer hints give more stars. best_stars maps level id -> best rating.

STARS_PER_LEVEL = 3


def calculate_stars(hints_used):
    """0 hints -> 3 stars, 1 hint -> 2 stars, 2 or 3 hints -> 1 star."""
    return max(1, STARS_PER_LEVEL - hints_used)


def record_best_stars(best_stars, level_id, earned):
    """Keep the higher of the old best rating and the new one, and return it."""
    best_stars[level_id] = max(best_stars.get(level_id, 0), earned)
    return best_stars[level_id]


def count_total_stars(best_stars, level_ids):
    """Add one best rating per playable level, so no level is counted twice."""
    total = 0
    for level_id in level_ids:
        total += best_stars.get(level_id, 0)
    return total


def max_total_stars(level_ids):
    return STARS_PER_LEVEL * len(level_ids)
