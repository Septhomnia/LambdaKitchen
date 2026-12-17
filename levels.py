# Each level is a dictionary. The interface reads these values to fill its panels.
# input_data and expected_output are plain Python values (a number or a list).
# "customer" and "ingredient_names" are for display only; they never change
# the calculation.

LEVELS = [
    {
        "id": 1,
        "name": "Lambda Basics",
        "topic": "Lambda expressions",
        "difficulty": "Easy",
        "customer_order": "Double the amount!",
        "customer": {
            "name": "Mila",
            "role": "Breakfast regular",
            "portrait": "assets/characters/mila.png",
            "color": "#D98C79",
        },
        "ingredient_names": ["Eggs"],
        "input_data": 3,
        "expected_output": 6,
        # The editor shows code_before, then the editable lambda line, then code_after.
        # Only the lambda line is checked; the fixed code is for reading.
        "code_before": "double = (",
        "starter_lambda": "lambda x: ",
        "code_after": ")\nresult = double(quantity)",
        "explanation": (
            "A lambda is a small function without a name. It has the form "
            "lambda parameter: expression. The value of the expression is "
            "returned automatically, so there is no return keyword. "
            "A lambda is a value, so it can be stored in a variable and called later."
        ),
        "example": "add_five = lambda x: x + 5\nadd_five(10)  # 15",
        "hints": [
            "A lambda starts with the keyword lambda, then a parameter name, then a colon.",
            "After the colon, write one expression that uses the parameter.",
            "Doubling means multiplying the parameter by 2.",
        ],
        # Extra checks used by Submit. They are not shown on screen.
        "test_cases": [
            {"input_data": 10, "expected_output": 20},
            {"input_data": 0, "expected_output": 0},
            {"input_data": -4, "expected_output": -8},
        ],
    },
    {
        "id": 2,
        "name": "Map",
        "topic": "map()",
        "difficulty": "Easy",
        "customer_order": "Triple every ingredient quantity!",
        "customer": {
            "name": "Tomas",
            "role": "Soup cook",
            "portrait": "assets/characters/tomas.png",
            "color": "#E8BD62",
        },
        "ingredient_names": ["Tomato", "Carrot", "Onion"],
        "input_data": [2, 3, 4],
        "expected_output": [6, 9, 12],
        "code_before": "result = list(map(",
        "starter_lambda": "",
        "code_after": "    ingredients,\n))",
        "explanation": (
            "map(function, items) calls the function on every item, one by one, "
            "and gives back the new values. map() returns a map object (an iterator), "
            "so we wrap it in list() to see the results."
        ),
        "example": "list(map(lambda x: x + 1, [1, 2, 3]))  # [2, 3, 4]",
        "hints": [
            "map() calls your lambda once for each ingredient quantity.",
            "Your lambda receives one quantity and must return the new quantity.",
            "Tripling means multiplying that one quantity by 3.",
        ],
        "test_cases": [
            {"input_data": [1, 5], "expected_output": [3, 15]},
            {"input_data": [0, -2], "expected_output": [0, -6]},
            {"input_data": [], "expected_output": []},
        ],
    },
    {
        "id": 3,
        "name": "Filter",
        "topic": "filter()",
        "difficulty": "Medium",
        "customer_order": "Keep quantities greater than 2!",
        "customer": {
            "name": "Priya",
            "role": "Picky eater",
            "portrait": "assets/characters/priya.png",
            "color": "#7FA38C",
        },
        "ingredient_names": ["Pepper", "Mushroom", "Garlic", "Potato"],
        "input_data": [2, 5, 1, 4],
        "expected_output": [5, 4],
        "code_before": "result = list(filter(",
        "starter_lambda": "",
        "code_after": "    ingredients,\n))",
        "explanation": (
            "filter(function, items) keeps only the items for which the function "
            "returns True. A function that answers True or False is called a "
            "predicate. Like map(), filter() returns an iterator, so we wrap it in list()."
        ),
        "example": "list(filter(lambda x: x % 2 == 0, [1, 2, 3, 4]))  # [2, 4]",
        "hints": [
            "filter() keeps an item only when your lambda returns True.",
            "Your lambda should compare one quantity with a number.",
            "Use the > comparison operator with the number 2.",
        ],
        "test_cases": [
            {"input_data": [3, 2, 7, 0], "expected_output": [3, 7]},
            {"input_data": [1, 2], "expected_output": []},
            {"input_data": [], "expected_output": []},
        ],
    },
    {
        "id": 4,
        "name": "Reduce",
        "topic": "reduce()",
        "difficulty": "Medium",
        "customer_order": "Calculate the total quantity!",
        "customer": {
            "name": "Grandpa Leo",
            "role": "Counts every gram",
            "portrait": "assets/characters/leo.png",
            "color": "#B98A5E",
        },
        "ingredient_names": ["Flour", "Sugar", "Butter", "Milk"],
        "input_data": [2, 5, 3, 4],
        "expected_output": 14,
        # Shown above the ingredients line, like a real Python file.
        "imports": "from functools import reduce",
        "code_before": "result = reduce(",
        "starter_lambda": "",
        "code_after": "    ingredients,\n)",
        "explanation": (
            "reduce(function, items) combines a list into a single value. "
            "The function takes two parameters: the result so far and the next item. "
            "reduce() is not built in; it is imported from the functools module."
        ),
        "example": (
            "from functools import reduce\n"
            "reduce(lambda a, b: a * b, [1, 2, 3, 4])  # 24"
        ),
        "hints": [
            "reduce() combines the list into one value, two values at a time.",
            "Your lambda needs two parameters: the total so far and the next quantity.",
            "Return the sum of the two parameters.",
        ],
        "test_cases": [
            {"input_data": [10], "expected_output": 10},
            {"input_data": [1, 1, 1], "expected_output": 3},
            {"input_data": [-2, 5], "expected_output": 3},
        ],
    },
    {
        "id": 5,
        "name": "Closures",
        "topic": "Closures",
        "difficulty": "Hard",
        "customer_order": "Prepare a recipe for four people!",
        "customer": {
            "name": "The Rivera Family",
            "role": "Dinner for four",
            "portrait": "assets/characters/rivera.png",
            "color": "#375B48",
        },
        "ingredient_names": ["Rice", "Beans", "Corn", "Peas"],
        "input_data": [1, 2, 3, 5],
        # Extra value only this level needs; the lambda must capture it.
        "serving_count": 4,
        "expected_output": [4, 8, 12, 20],
        "code_before": "def make_portion(serving_count):\n    return (",
        "starter_lambda": "",
        "code_after": (
            "    )\n"
            "portion = make_portion(serving_count)\n"
            "result = list(map(portion, ingredients))"
        ),
        "explanation": (
            "A closure is a function that remembers variables from the place where "
            "it was created. A lambda written inside another function can use that "
            "function's variables, even after the outer function has finished running."
        ),
        "example": (
            "def make_adder(extra):\n"
            "    return lambda x: x + extra\n"
            "\n"
            "add_ten = make_adder(10)\n"
            "add_ten(5)  # 15"
        ),
        "hints": [
            "make_portion returns a function: the lambda you write inside it.",
            "Your lambda can use serving_count, because it is created inside make_portion.",
            "Multiply each quantity by serving_count inside the lambda.",
        ],
        # Each case has its own serving_count, so the captured value changes.
        "test_cases": [
            {"input_data": [2, 3], "serving_count": 2, "expected_output": [4, 6]},
            {"input_data": [1, 2, 3, 5], "serving_count": 3, "expected_output": [3, 6, 9, 15]},
            {"input_data": [0, 7], "serving_count": 1, "expected_output": [0, 7]},
        ],
    },
]

# Display only: a color and an optional image for every ingredient name.
# Missing images are replaced by a colored circle with the first letter.
INGREDIENT_STYLES = {
    "Eggs": "#E8BD62",
    "Tomato": "#D98C79",
    "Carrot": "#E39B5B",
    "Onion": "#C9A0B4",
    "Pepper": "#C8664F",
    "Mushroom": "#B49A82",
    "Garlic": "#CDBF9F",
    "Potato": "#C9A46A",
    "Flour": "#D8CDB8",
    "Sugar": "#C7B9A6",
    "Butter": "#E8CF7A",
    "Milk": "#A9BFCB",
    "Rice": "#CFC6AE",
    "Beans": "#9C6B54",
    "Corn": "#E8BD62",
    "Peas": "#7FA38C",
}


def ingredient_image_path(name):
    return "assets/ingredients/" + name.lower() + ".png"


# Planned future levels. They are not shown in the navigation yet.
FUTURE_LEVEL_NAMES = ["Debugging", "Final Challenge"]
