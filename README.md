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

## File Structure

| Path | Purpose |
|------|---------|
| `main.py` | Entry point: creates the window and starts the app |
| `ui.py` | Tkinter interface: layout, colors, level navigation and panel updates |
| `levels.py` | Level data: a list of dictionaries (order, input, expected output, starter code, explanation, example, hints) |
| `game_logic.py` | Game rules and scoring |
| `validator.py` | Safe checking of player expressions |
| `assets/ingredients/` | Ingredient images |
| `assets/characters/` | Customer character images |
| `assets/backgrounds/` | Background images |

## Status

Phase 3: level data and navigation

- Full application layout
- Five selectable levels: Lambda Basics, Map, Filter, Reduce, Closures
- Selecting a level updates the order, ingredients, expected output,
  starter code and Chef's Notebook

Not implemented yet: running and checking code, hints, scoring,
and the Debugging and Final Challenge levels.
