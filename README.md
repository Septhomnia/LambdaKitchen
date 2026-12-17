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
```

The script prints PASS or FAIL for each test and exits with code 1 if any test fails.

## File Structure

| Path | Purpose |
|------|---------|
| `main.py` | Entry point: creates the window and starts the app |
| `ui.py` | Tkinter interface: layout, colors, level navigation and panel updates |
| `levels.py` | Level data: a list of dictionaries (order, input, expected output, starter code, explanation, example, hints) |
| `game_logic.py` | Functional programming engine: `apply_lambda`, `apply_map`, `apply_filter`, `apply_reduce`, `make_closure`, `execute_level` |
| `test_game_logic.py` | Tests for the engine (plain `assert`, no extra packages) |
| `validator.py` | Safe checking of player expressions (not implemented yet) |
| `assets/ingredients/` | Ingredient images |
| `assets/characters/` | Customer character images |
| `assets/backgrounds/` | Background images |

## Status

Phase 4: functional programming engine

- Full application layout
- Five selectable levels: Lambda Basics, Map, Filter, Reduce, Closures
- Selecting a level updates the order, ingredients, expected output,
  starter code and Chef's Notebook
- Engine in `game_logic.py` built on real lambdas, `map()`, `filter()`,
  `functools.reduce()` and closures, covered by tests

Not implemented yet: checking the player's code, the Run and Submit
buttons, hints, scoring, the execution visualizer, and the Debugging
and Final Challenge levels.
