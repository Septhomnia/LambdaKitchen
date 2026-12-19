# Turns the recorded calls of the player's lambda into lines of text for the
# Execution Visualizer. Nothing here runs the lambda again: every value comes
# from outcome["steps"], the real calls made by map(), filter(), reduce() or
# the closure (see make_traced_function in validator.py).
#
# Each line is a (text, tags) pair. Tags choose the color in the visualizer;
# lines tagged "step" are highlighted one by one by the animation.

NAME_WIDTH = 9  # ingredient names are padded so the numbers line up
FILTER_WIDTH = 24  # "kept" / "removed" start in the same column


def format_trace(level, outcome, source=""):
    """Return the visualizer lines for one Run."""
    steps = outcome["steps"]

    # The lambda was rejected before it was ever called.
    if not outcome["success"] and not steps:
        return [("Stopped: " + outcome["error"], "bad")]

    level_id = level["id"]
    if level_id == 1:
        lines = lambda_lines(level, steps, source)
    elif level_id == 2:
        lines = map_lines(level, steps)
    elif level_id == 3:
        lines = filter_lines(level, steps, outcome)
    elif level_id == 4:
        lines = reduce_lines(level, steps, outcome)
    else:
        lines = closure_lines(level, steps, outcome)

    if not outcome["success"]:
        lines.append(("Stopped: " + outcome["error"], "bad"))
        return lines
    return lines + result_lines(level, outcome)


def lambda_lines(level, steps, source):
    # input -> lambda -> output
    lines = [("Your lambda was called once:", "heading")]
    for step in steps:
        text = ("input:   quantity = " + str(step["inputs"][0])
                + " (" + ingredient_name(level, 0) + ")\n"
                + "lambda:  " + source.strip() + "\n"
                + "output:  " + str(step["output"]))
        lines.append((text, "step"))
    return lines


def map_lines(level, steps):
    lines = [("map() called your lambda for each ingredient:", "heading")]
    for index, step in enumerate(steps):
        lines.append((arrow_text(level, index, step), "step"))
    return lines


def filter_lines(level, steps, outcome):
    lines = [("filter() checked each ingredient:", "heading")]
    for index, step in enumerate(steps):
        text = arrow_text(level, index, step).ljust(FILTER_WIDTH)
        if step["output"]:
            lines.append((text + "✓ kept", ("step", "good")))
        else:
            lines.append((text + "✗ removed", ("step", "bad")))
    if outcome["success"]:
        lines.append(("Filtered list: " + str(outcome["result"]), "total"))
    return lines


def reduce_lines(level, steps, outcome):
    lines = [
        ("reduce() combined two values at a time:", "heading"),
        ("acc = result so far, item = next ingredient", "label"),
    ]
    for index, step in enumerate(steps):
        accumulator, item = step["inputs"]
        # The first call already uses the second ingredient as its item.
        text = ("Step " + str(index + 1) + ":  acc=" + str(accumulator)
                + ", item=" + str(item) + " (" + ingredient_name(level, index + 1) + ")"
                + " → " + str(step["output"]))
        lines.append((text, "step"))
    if outcome["success"]:
        lines.append(("Final value: " + str(outcome["result"]), "total"))
    return lines


def closure_lines(level, steps, outcome):
    lines = [
        ("Captured serving_count = " + str(outcome["serving_count"]), "banner"),
        ("map() called the closure for each ingredient:", "heading"),
    ]
    for index, step in enumerate(steps):
        lines.append((arrow_text(level, index, step), "step"))
    return lines


def result_lines(level, outcome):
    """The final comparison of the player's output with the expected output."""
    lines = [
        ("", None),
        ("Your output: " + str(outcome["result"]), None),
        ("Expected:    " + str(level["expected_output"]), None),
    ]
    if outcome["result"] == level["expected_output"]:
        lines.append(("Match!", "match"))
    else:
        lines.append(("Not a match yet.", "bad"))
    return lines


def arrow_text(level, index, step):
    # For example "Tomato   2 → 6"
    return (ingredient_name(level, index).ljust(NAME_WIDTH)
            + str(step["inputs"][0]) + " → " + str(step["output"]))


def ingredient_name(level, index):
    names = level["ingredient_names"]
    if index < len(names):
        return names[index]
    return "item " + str(index + 1)
