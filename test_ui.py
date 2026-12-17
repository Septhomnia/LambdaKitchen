# Tests that drive the real Tkinter interface. Run with: python test_ui.py
# A window opens briefly while the tests run.

import re
import sys
import tkinter as tk
import tkinter.font as tkfont

import ui
from levels import LEVELS
from test_game_logic import run_tests

LEVEL_BY_ID = {level["id"]: level for level in LEVELS}
LEVEL_IDS = [level["id"] for level in LEVELS]

CORRECT = {1: "lambda x: x * 2", 2: "lambda x: x * 3", 3: "lambda x: x > 2",
           4: "lambda a, b: a + b", 5: "lambda q: q * serving_count"}
EQUIVALENT = {1: "lambda n: n + n", 2: "lambda v: 3 * v", 3: "lambda x: not x <= 2",
              4: "lambda t, i: i + t", 5: "lambda q: serving_count * q"}
WRONG = {1: "lambda x: x * 3", 2: "lambda x: x + 3", 3: "lambda x: x < 2",
         4: "lambda a, b: a * b", 5: "lambda q: q + serving_count"}
EXPECTED_STEP_LINES = {
    1: ["3 → 6"],
    2: ["2 → 6", "3 → 9", "4 → 12"],
    3: ["2 → False   removed", "5 → True   kept", "Filtered list: [5, 4]"],
    4: ["acc=2, item=5 → 7", "acc=7, item=3 → 10", "acc=10, item=4 → 14", "Final value: 14"],
    5: ["Captured serving_count = 4", "1 → 4", "5 → 20"],
}

root = tk.Tk()
ui.create_main_window(root)
root.update()


def start_fresh(completed=()):
    """Start every test from a known state at Lambda Basics.

    Completed levels get a best rating of 3 stars; no hints are revealed.
    """
    ui.completed_levels.clear()
    ui.completed_levels.update(completed)
    ui.hints_used.clear()
    ui.best_stars.clear()
    for level_id in completed:
        ui.best_stars[level_id] = 3
    ui.show_level(LEVELS[0])
    root.update()


def open_all_levels():
    # Levels 1-4 completed, so all five levels can be opened (5 is not completed).
    start_fresh({1, 2, 3, 4})


def stars_text():
    return ui.widgets["stars_label"].cget("text")


def hint_text():
    return ui.widgets["hint_button"].cget("text")


def hint_enabled():
    return ui.widgets["hint_button"].cget("state") == "normal"


def notebook_text():
    return ui.widgets["notebook_text"].get("1.0", "end-1c")


def submit_with_hints(source, hint_count):
    """Reveal hint_count hints, then submit source."""
    for _ in range(hint_count):
        press("hint")
    type_lambda(source)
    press("submit")


FRESH_ATTEMPT_MESSAGE = "Fresh practice attempt started. Your best rating is kept."


def nav_text(level_id):
    return ui.widgets["level_buttons"][level_id].cget("text")


def is_locked(level_id):
    return ui.widgets["level_buttons"][level_id].cget("state") == "disabled"


def progress_text():
    return ui.widgets["progress_label"].cget("text")


def next_enabled():
    return ui.widgets["next_button"].cget("state") == "normal"


def select_level(level_id):
    ui.widgets["level_buttons"][level_id].invoke()
    root.update()


def type_lambda(text):
    ui.widgets["lambda_text"].set(text)


def press(button_name):
    ui.widgets[button_name + "_button"].invoke()
    root.update()


def visualizer_text():
    return ui.widgets["visualizer_text"].get("1.0", "end-1c")


def feedback_text():
    return ui.widgets["feedback_label"].cget("text")


def card_values():
    return [card.winfo_children()[0].cget("text") for card in ui.widgets["card_row"].winfo_children()]


def results_are_cleared():
    return (visualizer_text() == ui.VISUALIZER_PLACEHOLDER
            and feedback_text() == ui.FEEDBACK_PLACEHOLDER)


def test_starts_at_lambda_basics():
    start_fresh()
    assert ui.state["level"]["id"] == 1
    assert ui.widgets["lambda_text"].get() == "lambda x: "
    assert results_are_cleared()


def test_button_states():
    start_fresh()
    for name in ["run", "submit", "reset", "hint"]:
        assert ui.widgets[name + "_button"].cget("state") == "normal", name
    assert hint_text() == "Hint (0/3)"
    assert stars_text() == "★ Stars: 0 / 15"
    assert not next_enabled()


# --- Level progression ---

def test_initial_progress():
    start_fresh()
    assert ui.state["level"]["id"] == 1
    assert not is_locked(1)
    assert nav_text(1) == "Lambda Basics"
    for level_id in [2, 3, 4, 5]:
        assert is_locked(level_id), level_id
        assert nav_text(level_id) == "🔒 " + LEVEL_BY_ID[level_id]["name"]
    assert progress_text() == "Completed: 0 / 5"
    assert not next_enabled()


def test_locked_level_does_not_open():
    start_fresh()
    ui.widgets["level_buttons"][3].invoke()  # a disabled button ignores invoke()
    ui.show_level(LEVEL_BY_ID[3])  # the safety check refuses it too
    root.update()
    assert ui.state["level"]["id"] == 1
    assert ui.widgets["lambda_text"].get() == "lambda x: "


def test_future_levels_stay_disabled():
    start_fresh({1, 2, 3, 4, 5})
    navigation = ui.widgets["level_buttons"][1].master
    future = [button for button in navigation.winfo_children()
              if button not in ui.widgets["level_buttons"].values()]
    assert [button.cget("text") for button in future] == ["Debugging (soon)",
                                                         "Final Challenge (soon)"]
    for button in future:
        assert button.cget("state") == "disabled"
    assert progress_text() == "Completed: 5 / 5"


def test_correct_submit_unlocks_next_level():
    start_fresh()
    type_lambda(CORRECT[1])
    press("submit")
    assert ui.completed_levels == {1}
    assert not is_locked(2) and nav_text(2) == "Map"
    assert is_locked(3)
    assert nav_text(1) == "✓ Lambda Basics 3★"
    assert progress_text() == "Completed: 1 / 5"
    assert feedback_text() == "Order completed! You earned 3 stars."
    assert "Correct solution!" in visualizer_text()
    assert "Map is unlocked." in visualizer_text()
    assert next_enabled()


def test_failed_submit_unlocks_nothing():
    start_fresh()
    for source in [WRONG[1], "lambda x: x *", "lambda x: abs(x)", ""]:
        type_lambda(source)
        press("submit")
        assert ui.completed_levels == set(), source
        assert is_locked(2)
        assert progress_text() == "Completed: 0 / 5"
        assert not next_enabled()


def test_run_does_not_change_progress():
    start_fresh()
    type_lambda(CORRECT[1])
    press("run")
    assert "Match!" in visualizer_text()
    assert ui.completed_levels == set()
    assert is_locked(2)
    assert progress_text() == "Completed: 0 / 5"
    assert not next_enabled()


def test_completed_levels_stay_accessible():
    start_fresh()
    type_lambda(CORRECT[1])
    press("submit")
    press("next")
    assert ui.state["level"]["id"] == 2
    select_level(1)
    assert ui.state["level"]["id"] == 1
    assert nav_text(1) == "✓ Lambda Basics 3★"
    assert next_enabled()  # level 1 is completed and Map follows it


def test_duplicate_completion_counts_once():
    start_fresh()
    for source in [CORRECT[1], CORRECT[1], EQUIVALENT[1]]:
        type_lambda(source)
        press("submit")
    assert ui.completed_levels == {1}
    assert progress_text() == "Completed: 1 / 5"


def test_reset_keeps_progress():
    start_fresh()
    type_lambda(CORRECT[1])
    press("submit")
    press("reset")
    assert ui.completed_levels == {1}
    assert progress_text() == "Completed: 1 / 5"
    assert not is_locked(2)
    assert ui.widgets["lambda_text"].get() == "lambda x: "
    assert visualizer_text() == ui.VISUALIZER_PLACEHOLDER
    assert feedback_text() == FRESH_ATTEMPT_MESSAGE


def test_wrong_attempt_keeps_completion():
    start_fresh()
    type_lambda(CORRECT[1])
    press("submit")
    for source in [WRONG[1], "lambda x: x *"]:
        type_lambda(source)
        press("submit")
        assert feedback_text().startswith("Not correct yet.")
    type_lambda("lambda x: x + 100")  # editing does not revoke either
    assert ui.completed_levels == {1}
    assert nav_text(1) == "✓ Lambda Basics 3★"
    assert not is_locked(2)
    assert progress_text() == "Completed: 1 / 5"


def test_next_level_button():
    start_fresh()
    type_lambda(CORRECT[1])
    press("submit")
    press("next")
    assert ui.state["level"]["id"] == 2
    assert ui.widgets["lambda_text"].get() == ""
    assert results_are_cleared()
    assert not next_enabled()  # Map is not completed yet


def test_complete_all_levels():
    start_fresh()
    for level_id in LEVEL_IDS:
        assert ui.state["level"]["id"] == level_id
        type_lambda(CORRECT[level_id])
        press("submit")
        assert progress_text() == "Completed: " + str(level_id) + " / 5"
        if level_id < 5:
            press("next")
    assert ui.completed_levels == {1, 2, 3, 4, 5}
    assert "Congratulations! You have completed all core lessons." in feedback_text()
    assert not next_enabled()  # there is no level after Closures
    for level_id in LEVEL_IDS:
        assert not is_locked(level_id)
        assert nav_text(level_id).startswith("✓ ")
    # The player can still go back to any level.
    select_level(2)
    assert ui.state["level"]["id"] == 2
    assert progress_text() == "Completed: 5 / 5"


# --- Hints and stars ---

def test_hints_are_revealed_one_at_a_time():
    start_fresh()
    hints = LEVEL_BY_ID[1]["hints"]
    assert "Hints:" not in notebook_text()
    for count in range(1, 4):
        press("hint")
        assert hint_text() == "Hint (" + str(count) + "/3)"
        for number in range(3):
            shown = str(number + 1) + ". " + hints[number]
            assert (shown in notebook_text()) == (number < count), (count, number)
        # The explanation and example stay readable above the hints.
        assert LEVEL_BY_ID[1]["explanation"] in notebook_text()
    assert not hint_enabled()
    press("hint")  # a disabled button ignores clicks
    assert ui.hints_used[1] == 3


def test_hints_do_not_reveal_answers():
    for level in LEVELS:
        reference = CORRECT[level["id"]]
        body = reference.split(":", 1)[1].strip()  # for example "x * 2"
        for hint in level["hints"]:
            assert reference not in hint and body not in hint, hint
            assert not re.search(r"lambda\s+\w+(\s*,\s*\w+)*\s*:", hint), hint  # no lambda code
            for case in level["test_cases"]:
                answer = case["expected_output"]
                if isinstance(answer, list) or abs(answer) >= 10:
                    assert str(answer) not in hint, hint


def test_hints_survive_level_switch_and_reset():
    start_fresh({1})
    select_level(2)
    press("hint")
    press("hint")
    select_level(1)
    assert hint_text() == "Hint (0/3)"
    select_level(2)
    assert hint_text() == "Hint (2/3)"
    assert "2. " + LEVEL_BY_ID[2]["hints"][1] in notebook_text()
    press("reset")  # Map is not completed, so its hints are kept
    assert hint_text() == "Hint (2/3)"
    assert ui.hints_used[2] == 2


def test_run_and_failed_submit_give_no_stars():
    start_fresh()
    type_lambda(CORRECT[1])
    press("run")
    for source in [WRONG[1], "lambda x: x *", ""]:
        type_lambda(source)
        press("submit")
    assert ui.best_stars == {}
    assert stars_text() == "★ Stars: 0 / 15"
    # Wrong attempts and Run do not cost stars either.
    type_lambda(CORRECT[1])
    press("submit")
    assert ui.best_stars == {1: 3}


def test_stars_depend_on_hints():
    for hint_count, expected in [(0, 3), (1, 2), (2, 1), (3, 1)]:
        start_fresh()
        submit_with_hints(CORRECT[1], hint_count)
        assert ui.best_stars == {1: expected}, hint_count
        assert "You earned " + ui.star_text(expected) + "." in feedback_text()
        assert ("Try again without hints" in feedback_text()) == (expected < 3)
        assert stars_text() == "★ Stars: " + str(expected) + " / 15"
        assert nav_text(1) == "✓ Lambda Basics " + str(expected) + "★"


def test_duplicate_submit_does_not_add_stars():
    start_fresh()
    submit_with_hints(CORRECT[1], 1)
    for source in [CORRECT[1], EQUIVALENT[1], CORRECT[1]]:
        type_lambda(source)
        press("submit")
    assert ui.best_stars == {1: 2}
    assert stars_text() == "★ Stars: 2 / 15"


def test_replay_improves_best_rating():
    start_fresh()
    submit_with_hints(CORRECT[1], 2)
    assert ui.best_stars[1] == 1
    press("reset")  # completed level: fresh practice attempt
    assert hint_text() == "Hint (0/3)"
    assert "Hints:" not in notebook_text()
    assert feedback_text() == FRESH_ATTEMPT_MESSAGE
    assert ui.completed_levels == {1} and not is_locked(2)
    submit_with_hints(CORRECT[1], 0)
    assert ui.best_stars[1] == 3
    assert stars_text() == "★ Stars: 3 / 15"


def test_lower_replay_keeps_best_rating():
    start_fresh()
    submit_with_hints(CORRECT[1], 0)
    press("reset")
    submit_with_hints(CORRECT[1], 3)
    assert ui.best_stars[1] == 3
    assert "You earned 1 star." in feedback_text()
    assert "Best rating for this level: 3 stars" in visualizer_text()
    assert stars_text() == "★ Stars: 3 / 15"
    assert progress_text() == "Completed: 1 / 5"


def test_total_stars_never_exceed_maximum():
    start_fresh()
    for level_id in LEVEL_IDS:
        type_lambda(CORRECT[level_id])
        press("submit")
        type_lambda(CORRECT[level_id])
        press("submit")  # a second submit adds nothing
        if level_id < 5:
            press("next")
    assert stars_text() == "★ Stars: 15 / 15"
    assert "You earned 15 / 15 stars." in feedback_text()
    for level_id in LEVEL_IDS:
        select_level(level_id)
        press("reset")
        type_lambda(CORRECT[level_id])
        press("submit")
    assert stars_text() == "★ Stars: 15 / 15"
    assert progress_text() == "Completed: 5 / 5"


def test_fixed_code_is_read_only():
    for name in ["code_before", "code_after", "visualizer_text", "notebook_text"]:
        assert ui.widgets[name].cget("state") == "disabled", name
    assert ui.widgets["lambda_entry"].cget("state") == "normal"


def test_reduce_template_order():
    open_all_levels()
    select_level(4)
    lines = ui.widgets["code_before"].get("1.0", "end-1c").split("\n")
    assert lines == ["from functools import reduce", "", "ingredients = [2, 5, 3, 4]",
                     "result = reduce("], lines


def test_run_shows_real_steps():
    open_all_levels()
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        cards_before = card_values()
        type_lambda(CORRECT[level_id])
        press("run")
        text = visualizer_text()
        for line in EXPECTED_STEP_LINES[level_id]:
            assert line in text, (level_id, line)
        assert "Match!" in text
        assert "Your output matches" in feedback_text()
        # The ingredient cards still show the original input.
        assert card_values() == cards_before


def test_run_wrong_answer():
    open_all_levels()
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        type_lambda(WRONG[level_id])
        press("run")
        assert "Not a match yet." in visualizer_text(), level_id
        assert "does not match yet" in feedback_text()


def test_submit_correct_and_equivalent():
    open_all_levels()
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        total = 1 + len(LEVEL_BY_ID[level_id]["test_cases"])
        for source in [CORRECT[level_id], EQUIVALENT[level_id]]:
            type_lambda(source)
            press("submit")
            assert "Correct solution!" in visualizer_text(), (level_id, source)
            assert "All " + str(total) + " checks passed" in visualizer_text()


def test_submit_wrong_does_not_reveal_test_data():
    open_all_levels()
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        type_lambda(WRONG[level_id])
        press("submit")
        message = feedback_text()
        assert message.startswith("Not correct yet."), level_id
        assert "checks passed" in message
        for case in LEVEL_BY_ID[level_id]["test_cases"]:
            if case["expected_output"] not in ([], 0):
                assert str(case["expected_output"]) not in message, level_id


def test_friendly_errors():
    open_all_levels()
    errors = [
        (1, "lambda x: x *", "There is a syntax error in your expression."),
        (2, "lambda x: abs(x)", "Function calls are not allowed."),
        (2, "lambda x: x.real", "Attribute access is not allowed."),
        (4, "lambda x: x", "Your lambda should accept two parameters."),
        (1, "lambda x: x // 0", "Division by zero is not allowed."),
        (5, "lambda q: q * 4", "Your lambda should use serving_count."),
        (1, "", "Please enter a lambda expression."),
    ]
    for level_id, source, message in errors:
        select_level(level_id)
        for button in ["run", "submit"]:
            type_lambda(source)
            press(button)
            assert message in feedback_text(), (level_id, source, button, feedback_text())
            shown = feedback_text() + visualizer_text()
            assert "Traceback" not in shown and ":\\" not in shown


def test_reset():
    open_all_levels()
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        cards_before = card_values()
        type_lambda(CORRECT[level_id])
        press("run")
        press("reset")
        assert ui.widgets["lambda_text"].get() == LEVEL_BY_ID[level_id]["starter_lambda"]
        assert visualizer_text() == ui.VISUALIZER_PLACEHOLDER
        if level_id in ui.completed_levels:
            assert feedback_text() == FRESH_ATTEMPT_MESSAGE
        else:
            assert feedback_text() == ui.FEEDBACK_PLACEHOLDER
        assert card_values() == cards_before


def test_level_switch_clears_results():
    open_all_levels()
    select_level(2)
    type_lambda(CORRECT[2])
    press("run")
    assert not results_are_cleared()
    select_level(3)
    assert results_are_cleared()
    assert ui.widgets["lambda_text"].get() == ""
    assert card_values() == ["2", "5", "1", "4"]


def test_editing_clears_results():
    open_all_levels()
    select_level(2)
    type_lambda(CORRECT[2])
    press("run")
    assert not results_are_cleared()
    ui.widgets["lambda_entry"].insert("end", " ")
    assert results_are_cleared()

    type_lambda(CORRECT[2])
    press("submit")
    assert not results_are_cleared()
    ui.widgets["lambda_entry"].delete(0)
    assert results_are_cleared()


def test_layout_sizes():
    content = root.grid_slaves(row=2)[0]
    columns = [content.grid_slaves(column=0)[0], content.grid_slaves(column=1)[0]]
    editor_font = tkfont.Font(font=ui.EDITOR_FONT)
    header = root.grid_slaves(row=0)[0]
    navigation = ui.widgets["level_buttons"][1].master
    problems = []
    for size in ["900x650", "1200x800", "1600x1000"]:
        root.geometry(size)
        for completed in [(), (1,), (1, 2, 3, 4)]:
            start_fresh(completed)
            for button in navigation.winfo_children():
                if button.winfo_reqwidth() > button.winfo_width() + 2:
                    problems.append((size, completed, "nav text cut: " + button.cget("text")))
            if header.winfo_reqwidth() > header.winfo_width():
                problems.append((size, completed, "header clipped"))
        open_all_levels()
        for level_id in LEVEL_BY_ID:
            select_level(level_id)
            for _ in range(3):
                press("hint")  # all hints revealed: the longest notebook
            notebook = ui.widgets["notebook_text"]
            notebook.see("end")
            root.update()
            box = notebook.dlineinfo("end-1c linestart")
            if box is None or box[1] + box[3] > notebook.winfo_height():
                problems.append((size, level_id, "last hint not reachable"))
            type_lambda(CORRECT[level_id])
            press("run")  # fill the visualizer with a real trace
            for column in columns:
                if column.winfo_reqheight() > column.winfo_height():
                    problems.append((size, level_id, "column clipped"))
                for panel in column.grid_slaves():
                    if panel.winfo_reqwidth() > panel.winfo_width() + 1:
                        problems.append((size, level_id, "panel too narrow"))
            # Scrolled to the end, the last trace line must be fully visible.
            text = ui.widgets["visualizer_text"]
            text.see("end")
            root.update()
            box = text.dlineinfo("end-1c linestart")
            if box is None or box[1] + box[3] > text.winfo_height():
                problems.append((size, level_id, "last visualizer line cut"))
            code_width = ui.widgets["code_before"].winfo_width()
            for name in ["code_before", "code_after"]:
                for line in ui.widgets[name].get("1.0", "end-1c").split("\n"):
                    if editor_font.measure(line) > code_width:
                        problems.append((size, level_id, "code line cut: " + line))
            for button in navigation.winfo_children() + ui.widgets["next_button"].master.winfo_children():
                if button.winfo_reqwidth() > button.winfo_width() + 2:
                    problems.append((size, level_id, "button text cut: " + button.cget("text")))
            # Submit with 3 hints gives the longest star feedback; on level 5 it is
            # also the final congratulations.
            if level_id in (4, 5):
                press("submit")
                for column in columns:
                    if column.winfo_reqheight() > column.winfo_height():
                        problems.append((size, level_id, "column clipped after submit"))
    root.geometry("1200x800")
    assert not problems, problems


ALL_TESTS = [
    test_starts_at_lambda_basics,
    test_button_states,
    test_initial_progress,
    test_locked_level_does_not_open,
    test_future_levels_stay_disabled,
    test_correct_submit_unlocks_next_level,
    test_failed_submit_unlocks_nothing,
    test_run_does_not_change_progress,
    test_completed_levels_stay_accessible,
    test_duplicate_completion_counts_once,
    test_reset_keeps_progress,
    test_wrong_attempt_keeps_completion,
    test_next_level_button,
    test_complete_all_levels,
    test_hints_are_revealed_one_at_a_time,
    test_hints_do_not_reveal_answers,
    test_hints_survive_level_switch_and_reset,
    test_run_and_failed_submit_give_no_stars,
    test_stars_depend_on_hints,
    test_duplicate_submit_does_not_add_stars,
    test_replay_improves_best_rating,
    test_lower_replay_keeps_best_rating,
    test_total_stars_never_exceed_maximum,
    test_fixed_code_is_read_only,
    test_reduce_template_order,
    test_run_shows_real_steps,
    test_run_wrong_answer,
    test_submit_correct_and_equivalent,
    test_submit_wrong_does_not_reveal_test_data,
    test_friendly_errors,
    test_reset,
    test_level_switch_clears_results,
    test_editing_clears_results,
    test_layout_sizes,
]


if __name__ == "__main__":
    failures = run_tests(ALL_TESTS)
    root.destroy()
    if failures > 0:
        sys.exit(1)
