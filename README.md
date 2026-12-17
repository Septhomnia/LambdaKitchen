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
python test_ui.py
```

- `test_game_logic.py` tests the functional programming engine and the level
  progression rules (17 tests).
- `test_validator.py` tests the expression evaluator and the execution trace,
  and also reruns the engine tests (26 tests).
- `test_ui.py` drives the real Tkinter interface: Run, Submit, Reset, level
  switching, clearing old results, locked and completed levels, the Next
  Level button, completing all five levels and window sizes (25 tests).
  A window opens briefly while it runs.

Each script prints PASS or FAIL for every test and exits with code 1 if any test fails.
Current result: all 68 tests pass (17 + 26 + 25).

## File Structure

| Path | Purpose |
|------|---------|
| `main.py` | Entry point: creates the window and starts the app |
| `ui.py` | Tkinter interface: layout, level navigation and progress, code editor, Run / Submit / Reset / Next Level and the execution visualizer |
| `levels.py` | Level data: a list of dictionaries (order, input, expected output, code template, starter lambda, explanation, example, hints, extra test cases) |
| `game_logic.py` | Functional programming engine (`apply_lambda`, `apply_map`, `apply_filter`, `apply_reduce`, `make_closure`, `execute_level`) and progression rules (`is_level_unlocked`, `mark_level_completed`, `get_next_level_id`, `count_completed`) |
| `validator.py` | Restricted lambda expression evaluator: `create_function`, `run_solution`, `check_solution` |
| `test_game_logic.py` | Tests for the engine (plain `assert`, no extra packages) |
| `test_validator.py` | Tests for the evaluator and the execution trace (plain `assert`, no extra packages) |
| `test_ui.py` | Tests that drive the real interface (plain `assert`, no extra packages) |
| `assets/ingredients/` | Ingredient images |
| `assets/characters/` | Customer character images |
| `assets/backgrounds/` | Background images |

## Playing a Level

The code editor shows the level's Python code. Only the highlighted lambda
line can be edited, and only that line is sent to the evaluator; the code
around it is read-only and is never run. Lambda Basics starts with
`lambda x: ` filled in; in the other levels the player writes the whole lambda.

- **Run** checks the lambda, runs it on the level's input and shows the real
  execution steps, the actual output next to the expected output, and short
  feedback. Run never completes or unlocks a level.
- **Submit** checks the lambda on the main challenge and on extra hidden
  checks, and shows whether the solution is correct and how many checks
  passed. Any equivalent correct lambda is accepted. The hidden inputs and
  answers are never shown. When every check passes, the level is completed
  (see Level Progression below).
- **Reset** restores the starting lambda and clears the steps and feedback.

Old results are cleared when the level changes, on Reset, when the lambda is
edited after a Run or Submit, and at the start of every new Run.

### Execution visualizer

`run_solution(level, source, trace=True)` wraps the player's function in a
small closure that records every call (its inputs and its result) and then
passes the wrapped function to the engine. The steps therefore come from the
real `map()`, `filter()`, `reduce()` and closure calls; the function is not
run a second time just for the display.

- Lambda Basics: input → result
- Map: each ingredient → new value
- Filter: each ingredient → True / False, kept or removed, and the filtered list
- Reduce: the accumulator and the next item → new accumulator, and the final value
- Closures: the captured `serving_count`, then each ingredient → new value

The ingredient cards always show the original input; the computed result is
shown separately in the visualizer.

## Level Progression

- Only Lambda Basics is open when the game starts. Map, Filter, Reduce and
  Closures are locked and open one after another.
- A level is completed only when **Submit** passes every check (the main order
  and the hidden checks). Completing it unlocks the next level.
- Run, a failed Submit, Reset and editing the lambda never change progress.
  A wrong attempt on a completed level does not undo its completion.
- The level bar shows each level's state:
  - locked levels show 🔒 and cannot be opened
  - completed levels show ✓ and can always be opened again
  - the selected level is dark green
  - Debugging and Final Challenge are marked "(soon)" and stay disabled
- The header shows live progress, for example `2 / 5 Completed`. Only the five
  playable levels are counted.
- The **Next Level →** button is enabled when the current level is completed
  and another level follows it. It opens that level.
- After all five levels are completed, the feedback shows
  "Congratulations! You have completed all core lessons." The game stays open
  and every level can be revisited.

### Session-based progress

Completed level ids are kept in a Python set, `completed_levels`, in memory.
A set stores each id only once, so completing a level again does not count
twice. Progress lasts for the current session only: it starts again from
Lambda Basics when the app is closed, and nothing is saved to a file.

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
With `trace=True` it also returns the execution steps (see below).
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

### Expression limitations

- Whole numbers only (no floats, strings or `True`/`False` constants)
- No `and` / `or`, no chained comparisons such as `1 < x < 5`
- No `**` and no `/` (use `//`)
- Only a single lambda expression is accepted; the code around it in the
  editor is fixed and is not run

## Status

Phase 7: level progression and completion

- Full application layout
- Five playable levels: Lambda Basics, Map, Filter, Reduce, Closures
- Selecting a level updates the order, ingredients, expected output,
  code editor and Chef's Notebook
- Engine in `game_logic.py` built on real lambdas, `map()`, `filter()`,
  `functools.reduce()` and closures
- Restricted AST-based evaluator in `validator.py` for player expressions
- Working Run, Submit and Reset buttons
- Execution visualizer that shows the real recorded steps
- Sequential level unlocking, completed-level navigation, a live
  `X / 5 Completed` counter and a Next Level button
- Engine, evaluator, trace, progression and interface are covered by tests

### Current limitations

- Progress is not saved; it resets when the app is closed
- No star scoring yet
- The Hint button is disabled
- The Debugging and Final Challenge levels (6 and 7) are not available yet
- Only the small expression subset listed above is supported; the evaluator
  is not a Python sandbox
- At the smallest window size (900x650) long traces do not fit in the
  visualizer at once; scroll it to see the remaining lines
