# Tests that drive the real Tkinter interface. Run with: python test_ui.py
# A window opens briefly while the tests run.

import sys
import tkinter as tk
import tkinter.font as tkfont

import ui
from levels import LEVELS
from test_game_logic import run_tests

LEVEL_BY_ID = {level["id"]: level for level in LEVELS}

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
    select_level(1)
    assert ui.state["level"]["id"] == 1
    assert ui.widgets["lambda_text"].get() == "lambda x: "
    assert results_are_cleared()


def test_button_states():
    for name in ["run", "submit", "reset"]:
        assert ui.widgets[name + "_button"].cget("state") == "normal", name
    assert ui.widgets["hint_button"].cget("state") == "disabled"


def test_fixed_code_is_read_only():
    for name in ["code_before", "code_after", "visualizer_text", "notebook_text"]:
        assert ui.widgets[name].cget("state") == "disabled", name
    assert ui.widgets["lambda_entry"].cget("state") == "normal"


def test_reduce_template_order():
    select_level(4)
    lines = ui.widgets["code_before"].get("1.0", "end-1c").split("\n")
    assert lines == ["from functools import reduce", "", "ingredients = [2, 5, 3, 4]",
                     "result = reduce("], lines


def test_run_shows_real_steps():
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
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        type_lambda(WRONG[level_id])
        press("run")
        assert "Not a match yet." in visualizer_text(), level_id
        assert "does not match yet" in feedback_text()


def test_submit_correct_and_equivalent():
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        total = 1 + len(LEVEL_BY_ID[level_id]["test_cases"])
        for source in [CORRECT[level_id], EQUIVALENT[level_id]]:
            type_lambda(source)
            press("submit")
            assert feedback_text().startswith("Correct solution!"), (level_id, source)
            assert "All " + str(total) + " checks passed" in feedback_text()


def test_submit_wrong_does_not_reveal_test_data():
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
    for level_id in LEVEL_BY_ID:
        select_level(level_id)
        cards_before = card_values()
        type_lambda(CORRECT[level_id])
        press("run")
        press("reset")
        assert ui.widgets["lambda_text"].get() == LEVEL_BY_ID[level_id]["starter_lambda"]
        assert results_are_cleared()
        assert card_values() == cards_before


def test_level_switch_clears_results():
    select_level(2)
    type_lambda(CORRECT[2])
    press("run")
    assert not results_are_cleared()
    select_level(3)
    assert results_are_cleared()
    assert ui.widgets["lambda_text"].get() == ""
    assert card_values() == ["2", "5", "1", "4"]


def test_editing_clears_results():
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
    problems = []
    for size in ["900x650", "1200x800", "1600x1000"]:
        root.geometry(size)
        for level_id in LEVEL_BY_ID:
            select_level(level_id)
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
            for button in ui.widgets["level_buttons"].values():
                if button.winfo_reqwidth() > button.winfo_width() + 2:
                    problems.append((size, level_id, "button text cut"))
    root.geometry("1200x800")
    assert not problems, problems


ALL_TESTS = [
    test_starts_at_lambda_basics,
    test_button_states,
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
