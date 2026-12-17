# Lambda Kitchen

Programming Languages course project.
Topic: **Lambda Expression and Higher-Order Function Visualizer**

## Idea

Lambda Kitchen is an educational cooking puzzle game. Customers place orders,
and the player writes one Python lambda expression to prepare each order. The
game then shows, step by step, how the lambda was really called by `map()`,
`filter()`, `functools.reduce()` or a closure.

## Requirements

- Python 3 with Tkinter (included in the standard Python installer on Windows)
- No other packages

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

- `test_game_logic.py`: the functional programming engine, level progression
  and star scoring (20 tests).
- `test_validator.py`: the restricted evaluator and the execution trace; it
  also reruns the engine tests (26 tests).
- `test_ui.py`: drives the real Tkinter window: Run, Submit, Reset, Hint, Next
  Level, locked and completed levels, stars, images and fallbacks, animations
  and their cancellation, and the layout at 900x650, 1200x800 and 1600x1000
  (43 tests). A window opens briefly while it runs.

Each script prints PASS or FAIL for every test and exits with code 1 if any
test fails. Current result: all 89 tests pass (20 + 26 + 43).

## File Structure

| Path | Purpose |
|------|---------|
| `main.py` | Entry point: creates the window and starts the app |
| `ui.py` | Tkinter interface: layout, navigation, customer panel, ingredient cards, code editor, buttons, hints, stars and animations |
| `visualizer.py` | Turns the recorded calls of the player's lambda into the lines shown in the Execution Visualizer (plain text formatting, no Tkinter) |
| `levels.py` | Level data: a list of dictionaries (order, customer, ingredients, input, expected output, code template, explanation, example, hints, hidden test cases) |
| `game_logic.py` | Functional programming engine (`apply_lambda`, `apply_map`, `apply_filter`, `apply_reduce`, `make_closure`, `execute_level`), progression rules and star scoring |
| `validator.py` | Restricted lambda evaluator: `create_function`, `run_solution`, `check_solution`, `make_traced_function` |
| `test_game_logic.py`, `test_validator.py`, `test_ui.py` | Tests (plain `assert`, no extra packages) |
| `assets/characters/`, `assets/ingredients/`, `assets/backgrounds/` | Optional PNG images (none are included yet) |

## The Five Levels

| Level | Customer | Order | Concept |
|-------|----------|-------|---------|
| 1. Lambda Basics | Mila | Double the amount! | a lambda is a value that can be called |
| 2. Map | Tomas | Triple every ingredient quantity! | `map()` |
| 3. Filter | Priya | Keep quantities greater than 2! | `filter()` and predicates |
| 4. Reduce | Grandpa Leo | Calculate the total quantity! | `functools.reduce()` |
| 5. Closures | The Rivera Family | Prepare a recipe for four people! | a lambda that remembers `serving_count` |

Customer names and ingredient names are for display only. They never change
the input data or the expected results.

## Playing a Level

The code editor shows the level's Python code. Only the highlighted lambda
line can be edited, and only that line is checked; the code around it is
read-only and is never run.

- **Run** runs the lambda on the order and shows every real step, the actual
  output and the expected output. Run never completes a level.
- **Submit** checks the lambda on the order and on hidden test cases. Any
  equivalent correct lambda is accepted; the hidden data is never shown.
- **Reset** restores the starting lambda and clears the results.
- **Hint (n/3)** reveals the next hint in the Chef's Notebook.
- **Next Level →** opens the next level once the current one is completed.

Old results are cleared when the level changes, on Reset, when the lambda is
edited and at the start of every Run or Submit.

## Execution Visualizer

`run_solution(level, source, trace=True)` wraps the player's function with
`make_traced_function`, a small closure that writes down every call (its
inputs and its output). The engine then uses the wrapped function, so the
steps come from the real `map()`, `filter()`, `reduce()` and closure calls.
The lambda is never run a second time just for the display.

`visualizer.py` only formats these recorded calls as text:

- Lambda Basics: input → lambda → output
- Map: each ingredient and its new quantity, for example `Tomato   2 → 6`
- Filter: each ingredient with `✓ kept` (green) or `✗ removed` (rose), and the filtered list
- Reduce: every step with the accumulator and the next item, and the final value
- Closures: the captured `serving_count`, then each ingredient and its new quantity

The ingredient cards on the Kitchen Counter always show the original input.

## Animations

Animations use only Tkinter's `after()`, so the window never freezes (no
`time.sleep()` and no threads):

- after Run, the steps are highlighted one after another together with their
  ingredient card
- a correct output makes the feedback glow briefly
- a successful Submit makes the star counter blink

All text is shown immediately; animations only change colors, so they never
change results, completion or stars. Pending animations are cancelled on
Reset, level change, editing, a new Run or Submit and when the window closes.
When an animation ends, the visualizer shows its first line.

## Hints and Stars

- Each level has three hints, revealed one at a time. Revealed hints stay
  visible when switching levels. Hints describe the idea in words and never
  contain lambda code or the hidden answers.
- Stars are given only when Submit passes every check:

| Hints used | Stars |
|-----------|-------|
| 0 | 3 |
| 1 | 2 |
| 2 or 3 | 1 |

- Each level keeps its best rating (`max()`), so replaying can only improve
  it. The header shows `Completed: X / 5` and `★ Stars: Y / 15`.
- Reset on a completed level starts a fresh practice attempt without hints;
  completion and the best rating are kept.

## Level Progression

- Only Lambda Basics is open at the start. Each correct Submit unlocks the
  next level.
- The level bar shows locked levels with 🔒, completed levels with ✓ and their
  best rating (for example `✓ Map 2★`), and the selected level in dark green.
- Run, a failed Submit, Reset and editing never change progress.
- After all five levels: "Congratulations! You have completed all core lessons."
- Progress, hints and stars last for the current session only. Nothing is
  saved to a file.

## Optional Images

PNG files are loaded with `tk.PhotoImage` from paths relative to the project
folder. Large images are scaled down. If a file is missing or not a valid PNG,
a colored circle with initials is drawn instead, so the game works without any
images. Expected file names:

- customers: `assets/characters/mila.png`, `tomas.png`, `priya.png`, `leo.png`, `rivera.png`
- ingredients: `assets/ingredients/<name>.png` in lower case, for example `tomato.png`

## Restricted Expression Evaluator

`validator.py` never runs the player's text as Python code (`eval()`,
`exec()` and `compile()` are not used):

1. The text is parsed with `ast.parse(source, mode="eval")` into a tree.
2. The root must be a lambda with the right number of parameters.
3. Every node is checked against a short list of allowed operations.
4. The tree is evaluated by our own recursive function.

Supported: whole numbers, the lambda's parameters, `serving_count` (Closures
only), `+ - * // %`, one comparison (`== != < <= > >=`), unary `+`, `-`,
`not` and parentheses. Limits: 256 characters, 64 AST nodes, depth 12,
constants up to 1,000,000 and results up to 10^12.

This is a restricted evaluator for the game, **not** a general Python sandbox.

## Status

Phase 9: visual design and lightweight animations.

## Current Limitations

- No PNG images are included yet, so the drawn fallbacks are shown everywhere.
  The fallback circles have no anti-aliasing.
- Progress, hints and stars are not saved; they reset when the app closes.
- Debugging and Final Challenge (levels 6 and 7) are planned future levels
  and are not shown yet.
- Only whole numbers and the operations listed above are supported (no
  floats, strings, `and` / `or`, `**`, `/` or chained comparisons).
- At the smallest window size (900x650) longer traces and the Chef's Notebook
  need scrolling to see every line.
- The level bar is tight at 900 px wide when every level is completed and rated.
- The third hint of each level is deliberately strong.
