# Lambda Kitchen

**Lambda Expression and Higher-Order Function Visualizer**

Lambda Kitchen is a functional educational game prototype, developed for the
Programming Languages course, that teaches functional programming in Python
through cooking puzzles. It is a course project, not a complete commercial game. Each customer order is a small
programming task: the player writes a real Python lambda expression, runs it on
the ingredient quantities and watches, step by step, how `map()`, `filter()`,
`functools.reduce()` or a closure actually calls it.

Course project (Topic 10), Software Engineering, Atlas University, Fall 2026–2027. Developed by Esra Rüzgar and Belinay Biçen.

## Features

- Five levels, one new concept each: lambda expressions, `map()`, `filter()`,
  `reduce()` and closures
- The player writes the code; there are no multiple-choice answers
- Restricted AST-based evaluator: user input is never run with `eval()`,
  `exec()` or `compile()`
- Execution Visualizer built from the real calls of the player's lambda
- Submit checks the visible order and hidden test cases, so any equivalent
  correct solution is accepted
- Three progressive hints per level, star rating, level unlocking
- Cozy pastel kitchen interface with lightweight Tkinter animations

## Requirements

- Python 3 with Tkinter (included in the standard Python installer on Windows)
- No third-party packages, database, web server or external API

## Running the Application

From the project folder:

```
python main.py
```

The window opens at 1200 × 800 and can be resized down to 900 × 650.

## Levels

| Level | Customer | Order | Input | Expected output | Concept |
|-------|----------|-------|-------|-----------------|---------|
| 1. Lambda Basics | Mila | Double the amount! | `3` | `6` | a lambda is a callable value |
| 2. Map | Tomas | Triple every ingredient quantity! | `[2, 3, 4]` | `[6, 9, 12]` | `map()` transforms every item |
| 3. Filter | Priya | Keep quantities greater than 2! | `[2, 5, 1, 4]` | `[5, 4]` | `filter()` and predicates |
| 4. Reduce | Grandpa Leo | Calculate the total quantity! | `[2, 5, 3, 4]` | `14` | `functools.reduce()` and the accumulator |
| 5. Closures | The Rivera Family | Prepare a recipe for four people! | `[1, 2, 3, 5]`, 4 servings | `[4, 8, 12, 20]` | a lambda that remembers `serving_count` |

Customer and ingredient names are for display only and never change the
calculation. Only Lambda Basics is open at the start; each correct Submit
unlocks the next level.

## How to Play

1. Read the customer order, the ingredient quantities and the expected output.
2. Write the lambda in the highlighted line of the code editor. The code around
   it is read-only and is never run.
3. **Run** executes the lambda on the order and shows every step, the actual
   output and the expected output. Run never completes a level.
4. **Submit** checks the order and hidden test cases. Passing all of them
   completes the level and awards stars.

**Hint (n/3)** reveals the next hint in the Chef's Notebook, **Reset** restores
the starting lambda and clears the results, and **Next Level →** opens the next
unlocked level. Resetting a completed level starts a fresh practice attempt
without hints, while its completion status and best star rating are kept.

| Hints used | Stars |
|-----------|-------|
| 0 | 3 |
| 1 | 2 |
| 2 or 3 | 1 |

Each level keeps its best rating, so the maximum is 15 stars. Wrong attempts
never reduce the score.

## How It Works

| File | Responsibility |
|------|----------------|
| `main.py` | Entry point: creates the Tkinter window and starts the event loop |
| `ui.py` | Tkinter interface: layout, editor, buttons, hints, stars, animations |
| `levels.py` | Level data: orders, customers, inputs, expected outputs, hints, hidden test cases |
| `game_logic.py` | Functional engine (`apply_lambda`, `apply_map`, `apply_filter`, `apply_reduce`, `make_closure`, `execute_level`), progression and star scoring |
| `validator.py` | Restricted lambda evaluator and execution tracing |
| `visualizer.py` | Formats the recorded calls as Execution Visualizer lines (no Tkinter) |
| `test_*.py` | Automated tests |
| `assets/` | Images: `screenshots/` for this README, plus optional `characters/` and `ingredients/` PNGs for the game |
| `docs/` | Final technical report and presentation |

**Restricted evaluation.** `validator.py` parses the expression with
`ast.parse(source, mode="eval")`, checks that it is a lambda with the right
number of parameters, allows only a short list of node types and evaluates the
tree with its own recursive function. Supported: whole numbers, the lambda's
parameters, `serving_count` (Closures only), `+ - * // %`, one comparison
(`== != < <= > >=`), unary `+`, `-`, `not` and parentheses. Limits: 256
characters, 64 AST nodes, depth 12, constants up to 1,000,000 and results up to
10^12. This is a restricted evaluator for the game, not a general Python sandbox.

**Execution trace.** The validated function is wrapped by a small closure that
records each call's inputs and output. The engine uses the wrapped function, so
every visualizer line comes from a real `map()`, `filter()`, `reduce()` or
closure call; the lambda is never run a second time for display.

**Animations** are scheduled with Tkinter's `after()`, which runs each step
later from the event loop instead of pausing it (no `time.sleep()` or threads),
so the interface never blocks and stays responsive. They change colors only,
never results, completion or stars.

## Running the Tests

```
python test_game_logic.py
python test_validator.py
python test_ui.py
```

| Test file | Scope | Result |
|-----------|-------|--------|
| `test_game_logic.py` | Functional operations, closures, progression, scoring | 20 / 20 |
| `test_validator.py` | Validation, equivalent solutions, error messages, traces | 26 / 26 |
| `test_ui.py` | Buttons, navigation, hints, feedback, progression, animations, layout at 900×650, 1200×800 and 1600×1000 | 43 / 43 |
| **Total** | | **89 / 89** |

The tests use plain `assert` and need no extra packages. Each script prints
PASS or FAIL per test and exits with code 1 on any failure. `test_ui.py` opens
a Tkinter window briefly while it runs.

## Screenshots

Taken from the latest version during a full playthrough at 1200 × 800.

**Map:** `map()` calls the lambda once for every ingredient.

![Map level](assets/screenshots/map.png)

**Filter:** each ingredient is kept or removed by the predicate.

![Filter level](assets/screenshots/filter.png)

**Reduce:** the accumulator changes from 2 to 7, 10 and 14.

![Reduce level](assets/screenshots/reduce.png)

**All five levels completed** with 15 / 15 stars.

![All levels completed](assets/screenshots/all_completed.png)

## Optional Images

Character and ingredient PNGs can be placed in `assets/characters/`
(`mila.png`, `tomas.png`, `priya.png`, `leo.png`, `rivera.png`) and
`assets/ingredients/` (lower-case ingredient name, for example `tomato.png`).
None are included; when a file is missing, a colored circle with initials is
drawn instead.

## Limitations

- Lambda Kitchen is a prototype with a deliberately small scope: five core
  levels, one lambda per level and integer data only. It is not a complete
  commercial game.
- Only a small subset of Python is supported: whole numbers, the operators
  listed above and one comparison (no floats, strings, `and` / `or`, `**`, `/`
  or chained comparisons).
- Progress, hints and stars last for the current session only.
- The planned Debugging and Final Challenge levels are not included.
- At the smallest window size, long traces and the Chef's Notebook need
  scrolling.
- The tests check program behavior, not learning outcomes; no user study has
  been conducted.

## Documentation

- [Technical report (PDF)](docs/LambdaKitchen_Report.pdf)
- [Presentation (PPTX)](docs/LambdaKitchen_Presentation.pptx)

## Copyright and Usage

Copyright © 2026 Esra Rüzgar and Belinay Biçen.

All rights reserved.

Lambda Kitchen is an academic project developed for the Programming Languages
course at Atlas University.

This repository is publicly available for educational reference and portfolio
demonstration purposes. No permission is granted to reproduce, modify,
redistribute, or commercially use the original project materials without prior
written consent from the copyright holders, except as permitted by applicable
law or GitHub's Terms of Service.
