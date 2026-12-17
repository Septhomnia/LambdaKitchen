# Lambda Kitchen

Programming Languages course project.
Topic: **Lambda Expression and Higher-Order Function Visualizer**

## Idea

Lambda Kitchen is an educational cooking puzzle game. Players receive customer
orders and write Python lambda expressions to transform ingredient quantities.
Step-by-step visualizations show how lambdas, `map`, `filter`, `reduce` and
closures work, so each level is solved by understanding the concept.

## Requirements

- Python 3 with Tkinter (included in the standard Python installer on Windows)

## How to Run

```
python main.py
```

## How to Run the Tests

```
python test_game_logic.py
python test_validator.py
```

- `test_game_logic.py` tests the functional programming engine.
- `test_validator.py` tests the expression evaluator and also reruns the engine tests.

Each script prints PASS or FAIL for every test and exits with code 1 if any test fails.

## File Structure

| Path | Purpose |
|------|---------|
| `main.py` | Entry point: creates the window and starts the app |
| `ui.py` | Tkinter interface: layout, colors, level navigation and panel updates |
| `levels.py` | Level data: a list of dictionaries (order, input, expected output, starter code, explanation, example, hints, extra test cases) |
| `game_logic.py` | Functional programming engine: `apply_lambda`, `apply_map`, `apply_filter`, `apply_reduce`, `make_closure`, `execute_level` |
| `validator.py` | Restricted lambda expression evaluator: `create_function`, `run_solution`, `check_solution` |
| `test_game_logic.py` | Tests for the engine (plain `assert`, no extra packages) |
| `test_validator.py` | Tests for the evaluator (plain `assert`, no extra packages) |
| `assets/ingredients/` | Ingredient images |
| `assets/characters/` | Customer character images |
| `assets/backgrounds/` | Background images |

## Restricted Expression Evaluator

`validator.py` turns a player's lambda text into a Python function without
running the text as Python code:

1. The text is parsed with `ast.parse(source, mode="eval")` into an AST
   (a tree that describes the expression).
2. The root must be a lambda with the right number of parameters for the level.
3. The whole tree is checked against a short list of allowed nodes before
   anything is evaluated.
4. The tree is evaluated by our own recursive function.
   `eval()`, `exec()` and `compile()` are never used.

Limits: 256 characters, 64 AST nodes, AST depth 12, constants up to
1,000,000 and results up to 10^12. Division by zero, unknown names and
unsupported syntax are rejected with a short, friendly message.

`run_solution(level, source)` runs the expression on the level's input.
`check_solution(level, source)` runs it on the challenge and on the extra
test cases in `levels.py` and compares the results. The code text is never
compared, so any equivalent correct answer is accepted.

This is a restricted evaluator for a small expression subset used by the
game. It is **not** a general Python sandbox.

### Supported expressions

- Integer constants
- Lambda parameters
- `serving_count`, in the Closures level only
- `+`, `-`, `*`, `//`, `%`
- `==`, `!=`, `<`, `<=`, `>`, `>=` (one comparison at a time)
- Unary `+` and `-`, and `not`
- Parentheses

### Current limitations

- Whole numbers only (no floats, strings or `True`/`False` constants)
- No `and` / `or`, no chained comparisons such as `1 < x < 5`
- No `**` and no `/` (use `//`)
- Only a single lambda expression is accepted; the starter templates in the
  editor are not connected to the evaluator yet
- The Run and Submit buttons are not connected yet (Phase 6)
- No execution visualizer, hints or scoring yet

## Status

Phase 5: restricted lambda expression evaluator

- Full application layout
- Five selectable levels: Lambda Basics, Map, Filter, Reduce, Closures
- Selecting a level updates the order, ingredients, expected output,
  starter code and Chef's Notebook
- Engine in `game_logic.py` built on real lambdas, `map()`, `filter()`,
  `functools.reduce()` and closures
- Restricted AST-based evaluator in `validator.py` for player expressions
- Both are covered by tests

Not implemented yet: connecting the Run and Submit buttons, hints,
scoring, the execution visualizer, and the Debugging and Final Challenge
levels.
