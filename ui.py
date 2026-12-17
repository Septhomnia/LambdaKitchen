import tkinter as tk

from levels import LEVELS, FUTURE_LEVEL_NAMES
from validator import run_solution, check_solution
from game_logic import (
    is_level_unlocked,
    mark_level_completed,
    get_next_level_id,
    count_completed,
    calculate_stars,
    record_best_stars,
    count_total_stars,
    max_total_stars,
)

BACKGROUND_COLOR = "#F7F3EA"  # cream
ACCENT_COLOR = "#375B48"  # sage green
WOOD_COLOR = "#E9D1AD"  # warm wood
EDITOR_COLOR = "#25372E"  # dark code editor
EDITOR_INPUT_COLOR = "#34503F"  # editable lambda line
PANEL_COLOR = "#FFFDFA"  # soft white
TEXT_COLOR = "#3B2F2A"  # dark brown
EDITOR_TEXT_COLOR = "#F3EFE6"
FIXED_CODE_COLOR = "#A9BBAE"  # read-only code is dimmer than the lambda line
MUTED_TEXT_COLOR = "#8A7F74"
LIGHT_TEXT_COLOR = "#FFFFFF"
DISABLED_ON_ACCENT_COLOR = "#C9D6CD"
ERROR_COLOR = "#A4553F"  # warm muted red
COMPLETED_COLOR = "#D6E4D9"  # light sage for completed levels
LOCKED_COLOR = "#EFE6D8"  # pale wood for locked levels

TITLE_FONT = ("Segoe UI", 22, "bold")
SUBTITLE_FONT = ("Segoe UI", 11)
PROGRESS_FONT = ("Segoe UI", 13, "bold")
PANEL_TITLE_FONT = ("Segoe UI", 12, "bold")
BODY_FONT = ("Segoe UI", 11)
SMALL_FONT = ("Segoe UI", 9)
QUOTE_FONT = ("Segoe UI", 13, "italic")
BUTTON_FONT = ("Segoe UI", 10, "bold")
CODE_FONT = ("Consolas", 12)
EDITOR_FONT = ("Consolas", 11)
NOTEBOOK_CODE_FONT = ("Consolas", 11)
CARD_NUMBER_FONT = ("Segoe UI", 18, "bold")
CARD_CAPTION_FONT = ("Consolas", 9)

OUTER_PADDING = 12
INNER_PADDING = 8

VISUALIZER_PLACEHOLDER = "Run your code to see each step here."
FEEDBACK_PLACEHOLDER = "Press Run to try your lambda, or Submit to check it."
UNEXPECTED_ERROR_MESSAGE = "Something went wrong. Please check your lambda and try again."
ALL_COMPLETED_MESSAGE = "Congratulations! You have completed all core lessons."

# Playable levels in order, and a quick way to find a level by its id.
LEVEL_IDS = [level["id"] for level in LEVELS]
LEVEL_BY_ID = {level["id"]: level for level in LEVELS}

# Widgets that change when a new level is selected.
# They are stored here when created, so other functions can update them.
widgets = {}

# The current level, and whether results are on screen for the current text.
state = {"level": None, "results_shown": False}

# Ids of the levels the player has completed in this session.
# A set keeps every id only once, so completing a level twice changes nothing.
completed_levels = set()

# Level id -> number of hints revealed in the current attempt.
hints_used = {}

# Level id -> best star rating earned so far (1 to 3).
best_stars = {}


def create_main_window(root):
    root.title("Lambda Kitchen")
    root.geometry("1200x800")
    root.minsize(900, 650)
    root.resizable(True, True)
    root.configure(bg=BACKGROUND_COLOR)

    # Only the content row (row 2) grows when the window is resized.
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)

    header = create_header(root)
    header.grid(row=0, column=0, sticky="ew")

    navigation = create_level_navigation(root)
    navigation.grid(row=1, column=0, sticky="ew", padx=OUTER_PADDING, pady=(OUTER_PADDING, 0))

    content = create_content_area(root)
    content.grid(row=2, column=0, sticky="nsew", padx=OUTER_PADDING, pady=OUTER_PADDING)

    # The game starts at the first level (Lambda Basics).
    show_level(LEVELS[0])


def create_header(parent):
    header = tk.Frame(parent, bg=WOOD_COLOR, padx=OUTER_PADDING * 2, pady=INNER_PADDING)
    header.columnconfigure(0, weight=1)

    title_area = tk.Frame(header, bg=WOOD_COLOR)
    title_area.grid(row=0, column=0, sticky="w")

    tk.Label(
        title_area, text="Lambda Kitchen", font=TITLE_FONT, fg=ACCENT_COLOR, bg=WOOD_COLOR
    ).pack(anchor="w")
    tk.Label(
        title_area,
        text="Learn Functional Programming Through Cooking",
        font=SUBTITLE_FONT,
        fg=TEXT_COLOR,
        bg=WOOD_COLOR,
    ).pack(anchor="w")

    # Completed levels and stars; both are updated by update_progress().
    score_area = tk.Frame(header, bg=WOOD_COLOR)
    score_area.grid(row=0, column=1, sticky="e")
    progress_label = tk.Label(score_area, font=PROGRESS_FONT, fg=ACCENT_COLOR, bg=WOOD_COLOR)
    progress_label.pack(anchor="e")
    stars_label = tk.Label(score_area, font=PROGRESS_FONT, fg=ACCENT_COLOR, bg=WOOD_COLOR)
    stars_label.pack(anchor="e")
    widgets["progress_label"] = progress_label
    widgets["stars_label"] = stars_label

    return header


def create_level_navigation(parent):
    navigation = tk.Frame(parent, bg=BACKGROUND_COLOR)
    widgets["level_buttons"] = {}

    for index, level in enumerate(LEVELS):
        # chosen_level=level stores the current level as a default value.
        # Without it, every lambda would use the last value of the loop variable.
        level_button = tk.Button(
            navigation,
            text=level["name"],
            font=BUTTON_FONT,
            relief="flat",
            pady=4,
            disabledforeground=MUTED_TEXT_COLOR,
            command=lambda chosen_level=level: show_level(chosen_level),
        )
        level_button.grid(row=0, column=index, sticky="ew", padx=2)
        navigation.columnconfigure(index, weight=1)
        widgets["level_buttons"][level["id"]] = level_button

    # Future levels are shown but stay disabled.
    for index, level_name in enumerate(FUTURE_LEVEL_NAMES, start=len(LEVELS)):
        future_button = tk.Button(
            navigation,
            text=level_name + " (soon)",
            font=BUTTON_FONT,
            bg=WOOD_COLOR,
            disabledforeground=MUTED_TEXT_COLOR,
            relief="flat",
            pady=4,
            state="disabled",
        )
        future_button.grid(row=0, column=index, sticky="ew", padx=2)
        navigation.columnconfigure(index, weight=1)

    return navigation


def create_content_area(parent):
    content = tk.Frame(parent, bg=BACKGROUND_COLOR)

    # uniform="column" keeps both columns the same width.
    content.columnconfigure(0, weight=1, uniform="column")
    content.columnconfigure(1, weight=1, uniform="column")
    content.rowconfigure(0, weight=1)

    left_column = create_left_column(content)
    left_column.grid(row=0, column=0, sticky="nsew", padx=(0, INNER_PADDING))

    right_column = create_right_column(content)
    right_column.grid(row=0, column=1, sticky="nsew", padx=(INNER_PADDING, 0))

    return content


def create_panel(parent, title, note=""):
    """Return a white panel with a wooden border, a title and an optional small note."""
    panel = tk.Frame(
        parent, bg=PANEL_COLOR, highlightbackground=WOOD_COLOR, highlightthickness=2
    )
    title_row = tk.Frame(panel, bg=PANEL_COLOR)
    title_row.pack(fill="x", padx=INNER_PADDING, pady=(INNER_PADDING, 2))
    tk.Label(
        title_row, text=title, font=PANEL_TITLE_FONT, fg=ACCENT_COLOR, bg=PANEL_COLOR
    ).pack(side="left")
    if note:
        tk.Label(
            title_row, text=note, font=SMALL_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR
        ).pack(side="right")
    return panel


def create_read_only_text(parent, height, font, foreground, background):
    """A Text widget that the player can read and scroll, but not edit."""
    return tk.Text(
        parent,
        height=height,
        width=30,
        font=font,
        fg=foreground,
        bg=background,
        relief="flat",
        wrap="word",
        state="disabled",
    )


def set_text(text_widget, lines):
    """Replace the content of a read-only Text widget.

    lines is a list of (text, tag) pairs; tag can be None.
    """
    text_widget.config(state="normal")
    text_widget.delete("1.0", "end")
    for line_text, tag in lines:
        text_widget.insert("end", line_text + "\n", tag)
    text_widget.delete("end-2c")  # remove the last newline
    text_widget.config(state="disabled")


def create_left_column(parent):
    column = tk.Frame(parent, bg=BACKGROUND_COLOR)
    column.columnconfigure(0, weight=1)

    panels = [
        create_order_panel(column),
        create_counter_panel(column),
        create_expected_output_panel(column),
        create_notebook_panel(column),
    ]
    for row, panel in enumerate(panels):
        panel.grid(row=row, column=0, sticky="nsew", pady=(0, INNER_PADDING))

    # The notebook (last row) takes any extra height.
    column.rowconfigure(3, weight=1)
    return column


def create_order_panel(parent):
    panel = create_panel(parent, "Customer Order")
    order_label = tk.Label(panel, font=QUOTE_FONT, fg=TEXT_COLOR, bg=PANEL_COLOR)
    order_label.pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    widgets["order_label"] = order_label
    return panel


def create_counter_panel(parent):
    panel = create_panel(parent, "Kitchen Counter")
    input_label = tk.Label(
        panel, font=CODE_FONT, fg=TEXT_COLOR, bg=PANEL_COLOR, justify="left"
    )
    input_label.pack(anchor="w", padx=INNER_PADDING)

    # The ingredient cards are created later by show_counter_cards().
    card_row = tk.Frame(panel, bg=PANEL_COLOR)
    card_row.pack(anchor="w", padx=INNER_PADDING, pady=INNER_PADDING)

    widgets["input_label"] = input_label
    widgets["card_row"] = card_row
    return panel


def create_expected_output_panel(parent):
    panel = create_panel(parent, "Expected Output")
    expected_label = tk.Label(panel, font=CODE_FONT, fg=ACCENT_COLOR, bg=PANEL_COLOR)
    expected_label.pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    widgets["expected_label"] = expected_label
    return panel


def create_notebook_panel(parent):
    panel = create_panel(parent, "Chef's Notebook")

    text_area = tk.Frame(panel, bg=PANEL_COLOR)
    text_area.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    # A scrollbar lets long explanations scroll instead of being cut off.
    notebook_text = create_read_only_text(text_area, 3, BODY_FONT, TEXT_COLOR, PANEL_COLOR)
    scrollbar = tk.Scrollbar(text_area, command=notebook_text.yview)
    notebook_text.config(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    notebook_text.pack(side="left", fill="both", expand=True)

    # Text marked with the "code" tag is shown in a code font.
    notebook_text.tag_configure("code", font=NOTEBOOK_CODE_FONT, foreground=ACCENT_COLOR)
    notebook_text.tag_configure("info", foreground=MUTED_TEXT_COLOR)
    notebook_text.tag_configure("hint_title", foreground=ACCENT_COLOR, font=BUTTON_FONT)
    notebook_text.tag_configure("hint", foreground=ACCENT_COLOR)

    widgets["notebook_text"] = notebook_text
    return panel


def create_right_column(parent):
    column = tk.Frame(parent, bg=BACKGROUND_COLOR)
    column.columnconfigure(0, weight=1)

    create_code_editor(column).grid(row=0, column=0, sticky="nsew", pady=(0, INNER_PADDING))
    create_action_buttons(column).grid(row=1, column=0, sticky="ew", pady=(0, INNER_PADDING))
    create_visualizer_panel(column).grid(row=2, column=0, sticky="nsew", pady=(0, INNER_PADDING))
    create_feedback_panel(column).grid(row=3, column=0, sticky="nsew", pady=(0, INNER_PADDING))

    # Extra height goes to the visualizer, which can have the most lines.
    column.rowconfigure(2, weight=1)
    return column


def create_code_editor(parent):
    panel = create_panel(parent, "Code Editor", "Only the highlighted line is checked")

    # Dark area: read-only code above and below one editable lambda line.
    editor_area = tk.Frame(panel, bg=EDITOR_COLOR, padx=INNER_PADDING, pady=2)
    editor_area.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    code_before = create_read_only_text(editor_area, 1, EDITOR_FONT, FIXED_CODE_COLOR, EDITOR_COLOR)
    code_before.config(wrap="none")
    code_before.pack(fill="x")

    lambda_row = tk.Frame(editor_area, bg=EDITOR_COLOR)
    lambda_row.pack(fill="x", pady=1)

    # The indent label lines the lambda up with the code around it.
    indent_label = tk.Label(lambda_row, font=EDITOR_FONT, bg=EDITOR_COLOR)
    indent_label.pack(side="left")

    lambda_text = tk.StringVar()
    lambda_entry = tk.Entry(
        lambda_row,
        textvariable=lambda_text,
        font=EDITOR_FONT,
        bg=EDITOR_INPUT_COLOR,
        fg=EDITOR_TEXT_COLOR,
        insertbackground=EDITOR_TEXT_COLOR,
        relief="flat",
        highlightthickness=1,
        highlightbackground=WOOD_COLOR,
        highlightcolor=WOOD_COLOR,
    )
    lambda_entry.pack(side="left", fill="x", expand=True, ipady=2)

    # Pressing Enter in the lambda line works like the Run button.
    lambda_entry.bind("<Return>", lambda event: run_code())

    # Any change to the lambda text makes old results out of date.
    lambda_text.trace_add("write", lambda *args: on_lambda_changed())

    code_after = create_read_only_text(editor_area, 1, EDITOR_FONT, FIXED_CODE_COLOR, EDITOR_COLOR)
    code_after.config(wrap="none")
    code_after.pack(fill="both", expand=True)

    widgets["code_before"] = code_before
    widgets["code_after"] = code_after
    widgets["indent_label"] = indent_label
    widgets["lambda_entry"] = lambda_entry
    widgets["lambda_text"] = lambda_text
    return panel


def create_action_buttons(parent):
    button_row = tk.Frame(parent, bg=BACKGROUND_COLOR)

    # (text, background, function to call)
    button_styles = [
        ("Reset", WOOD_COLOR, reset_code),
        ("Hint", WOOD_COLOR, show_hint),
        ("Run", ACCENT_COLOR, run_code),
        ("Submit", ACCENT_COLOR, submit_code),
        ("Next Level →", WOOD_COLOR, go_to_next_level),
    ]
    for index, (text, background, command) in enumerate(button_styles):
        if background == ACCENT_COLOR:
            foreground, disabled_color = LIGHT_TEXT_COLOR, DISABLED_ON_ACCENT_COLOR
        else:
            foreground, disabled_color = TEXT_COLOR, MUTED_TEXT_COLOR

        action_button = tk.Button(
            button_row,
            text=text,
            font=BUTTON_FONT,
            bg=background,
            fg=foreground,
            activebackground=background,
            activeforeground=foreground,
            disabledforeground=disabled_color,
            relief="flat",
            pady=4,
            cursor="hand2",
        )
        action_button.config(command=command)

        action_button.grid(row=0, column=index, sticky="ew", padx=2)
        button_row.columnconfigure(index, weight=1)
        widgets[text.split()[0].lower() + "_button"] = action_button

    return button_row


def create_visualizer_panel(parent):
    panel = create_panel(parent, "Execution Visualizer")

    text_area = tk.Frame(panel, bg=PANEL_COLOR)
    text_area.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    visualizer_text = create_read_only_text(
        text_area, 2, NOTEBOOK_CODE_FONT, TEXT_COLOR, PANEL_COLOR
    )
    # A little inner space so the last line never touches the bottom edge.
    visualizer_text.config(pady=4)
    scrollbar = tk.Scrollbar(text_area, command=visualizer_text.yview)
    visualizer_text.config(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    visualizer_text.pack(side="left", fill="both", expand=True)

    visualizer_text.tag_configure("muted", foreground=MUTED_TEXT_COLOR, font=BODY_FONT)
    visualizer_text.tag_configure("heading", foreground=ACCENT_COLOR)
    visualizer_text.tag_configure("good", foreground=ACCENT_COLOR)
    visualizer_text.tag_configure("bad", foreground=ERROR_COLOR)

    widgets["visualizer_text"] = visualizer_text
    return panel


def create_feedback_panel(parent):
    panel = create_panel(parent, "Feedback")
    feedback_label = tk.Label(
        panel, font=BODY_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR, justify="left", anchor="w"
    )
    feedback_label.pack(fill="x", padx=INNER_PADDING, pady=(0, INNER_PADDING))

    # Re-wrap the feedback text whenever the panel changes width.
    panel.bind(
        "<Configure>",
        lambda event: feedback_label.config(wraplength=event.width - 3 * INNER_PADDING),
    )
    widgets["feedback_label"] = feedback_label
    return panel


def show_level(level):
    """Fill every panel with the data of the selected level."""
    # Safety check: a locked level never opens.
    if not is_level_unlocked(level["id"], completed_levels, LEVEL_IDS):
        return

    state["level"] = level
    refresh_navigation()
    update_progress()

    widgets["order_label"].config(text='"' + level["customer_order"] + '"')
    widgets["input_label"].config(text="\n".join(get_input_lines(level)))
    show_counter_cards(level["input_data"])

    # str() shows a number as 6 and a list as [6, 9, 12].
    widgets["expected_label"].config(text=str(level["expected_output"]))

    show_code_template(level)
    show_notebook(level)
    update_hint_button()
    clear_results()


def get_input_lines(level):
    """Return the Python lines that create the level's input, e.g. "quantity = 3"."""
    # A single number is called "quantity", a list is called "ingredients".
    if isinstance(level["input_data"], list):
        lines = ["ingredients = " + str(level["input_data"])]
    else:
        lines = ["quantity = " + str(level["input_data"])]
    if "serving_count" in level:
        lines.append("serving_count = " + str(level["serving_count"]))
    return lines


def show_code_template(level):
    before_lines = []
    if "imports" in level:
        before_lines = level["imports"].split("\n") + [""]
    before_lines += get_input_lines(level) + level["code_before"].split("\n")
    after_lines = level["code_after"].split("\n")

    set_text(widgets["code_before"], [(line, None) for line in before_lines])
    set_text(widgets["code_after"], [(line, None) for line in after_lines])
    widgets["code_before"].config(height=len(before_lines))
    widgets["code_after"].config(height=len(after_lines))

    # The lambda line is indented 4 spaces more than the line above it.
    last_line = before_lines[-1]
    indent = len(last_line) - len(last_line.lstrip(" ")) + 4
    widgets["indent_label"].config(text=" " * indent)

    set_lambda_text(level["starter_lambda"])


def set_lambda_text(text):
    entry = widgets["lambda_entry"]
    widgets["lambda_text"].set(text)
    entry.icursor("end")


def refresh_navigation():
    """Show every level button as selected, completed, available or locked."""
    for level in LEVELS:
        level_id = level["id"]
        button = widgets["level_buttons"][level_id]
        text = level["name"]
        if level_id in completed_levels:
            # For example "✓ Map 2★": completed, with its best rating.
            text = "✓ " + text + " " + str(best_stars.get(level_id, 0)) + "★"

        if not is_level_unlocked(level_id, completed_levels, LEVEL_IDS):
            # Locked: disabled, so clicking it does nothing.
            button.config(text="🔒 " + level["name"], state="disabled", cursor="",
                          bg=LOCKED_COLOR, activebackground=LOCKED_COLOR)
            continue

        if level_id == state["level"]["id"]:
            background, foreground = ACCENT_COLOR, LIGHT_TEXT_COLOR
        elif level_id in completed_levels:
            background, foreground = COMPLETED_COLOR, ACCENT_COLOR
        else:
            background, foreground = WOOD_COLOR, TEXT_COLOR
        button.config(text=text, state="normal", cursor="hand2", bg=background, fg=foreground,
                      activebackground=background, activeforeground=foreground)


def update_progress():
    """Update the header counter and the Next Level button."""
    done = count_completed(completed_levels, LEVEL_IDS)
    widgets["progress_label"].config(text="Completed: " + str(done) + " / " + str(len(LEVEL_IDS)))
    widgets["stars_label"].config(text="★ Stars: " + total_stars_text())

    # Next Level works when the current level is completed and another level follows.
    level_id = state["level"]["id"]
    next_id = get_next_level_id(level_id, LEVEL_IDS)
    button = widgets["next_button"]
    if level_id in completed_levels and next_id is not None:
        button.config(state="normal", cursor="hand2", bg=ACCENT_COLOR, fg=LIGHT_TEXT_COLOR,
                      activebackground=ACCENT_COLOR, activeforeground=LIGHT_TEXT_COLOR)
    else:
        button.config(state="disabled", cursor="", bg=WOOD_COLOR,
                      activebackground=WOOD_COLOR)


def total_stars_text():
    """For example "7 / 15"; the maximum comes from the number of playable levels."""
    return str(count_total_stars(best_stars, LEVEL_IDS)) + " / " + str(max_total_stars(LEVEL_IDS))


def star_text(count):
    return str(count) + (" star" if count == 1 else " stars")


def update_hint_button():
    level = state["level"]
    used = hints_used.get(level["id"], 0)
    total = len(level["hints"])
    button = widgets["hint_button"]
    button.config(text="Hint (" + str(used) + "/" + str(total) + ")")
    if used < total:
        button.config(state="normal", cursor="hand2")
    else:
        button.config(state="disabled", cursor="")


def show_hint():
    """Hint button: reveal the next hint of the current level in the Chef's Notebook."""
    level = state["level"]
    used = hints_used.get(level["id"], 0)
    if used >= len(level["hints"]):
        return
    hints_used[level["id"]] = used + 1
    show_notebook(level)
    widgets["notebook_text"].see("end")  # scroll to the new hint
    update_hint_button()


def go_to_next_level():
    next_id = get_next_level_id(state["level"]["id"], LEVEL_IDS)
    if next_id is not None:
        show_level(LEVEL_BY_ID[next_id])


def show_counter_cards(input_data):
    card_row = widgets["card_row"]

    # Remove the cards of the previous level.
    for old_card in card_row.winfo_children():
        old_card.destroy()

    # A single number gets one card; a list gets one card per item.
    if isinstance(input_data, list):
        cards = [(quantity, "[" + str(index) + "]") for index, quantity in enumerate(input_data)]
    else:
        cards = [(input_data, "quantity")]

    for quantity, caption in cards:
        card = tk.Frame(card_row, bg=WOOD_COLOR, padx=14, pady=4)
        card.pack(side="left", padx=(0, INNER_PADDING))
        tk.Label(
            card, text=str(quantity), font=CARD_NUMBER_FONT, fg=TEXT_COLOR, bg=WOOD_COLOR
        ).pack()
        tk.Label(
            card, text=caption, font=CARD_CAPTION_FONT, fg=TEXT_COLOR, bg=WOOD_COLOR
        ).pack()


def show_notebook(level):
    level_info = "Topic: " + level["topic"] + "  |  Difficulty: " + level["difficulty"]
    lines = [
        (level_info, "info"),
        (level["explanation"], None),
        ("", None),
        ("Example:", None),
        (level["example"], "code"),
    ]
    # Hints revealed so far stay readable below the example.
    used = hints_used.get(level["id"], 0)
    if used > 0:
        lines.append(("", None))
        lines.append(("Hints:", "hint_title"))
        for number in range(used):
            lines.append((str(number + 1) + ". " + level["hints"][number], "hint"))
    set_text(widgets["notebook_text"], lines)


def show_feedback(message, color):
    widgets["feedback_label"].config(text=message, fg=color)


def clear_results():
    """Remove old steps and feedback, so nothing stale stays on screen."""
    set_text(widgets["visualizer_text"], [(VISUALIZER_PLACEHOLDER, "muted")])
    show_feedback(FEEDBACK_PLACEHOLDER, MUTED_TEXT_COLOR)
    state["results_shown"] = False


def on_lambda_changed():
    # Results belong to the code that produced them; edited code clears them.
    if state["results_shown"]:
        clear_results()


def run_code():
    """Run button: run the lambda on the level's input and show every step."""
    level = state["level"]
    clear_results()
    try:
        outcome = run_solution(level, widgets["lambda_text"].get(), trace=True)
        lines = format_trace(level, outcome)
    except Exception:
        # Never show a raw traceback in the game.
        show_feedback(UNEXPECTED_ERROR_MESSAGE, ERROR_COLOR)
        state["results_shown"] = True
        return

    set_text(widgets["visualizer_text"], lines)
    if not outcome["success"]:
        show_feedback(outcome["error"], ERROR_COLOR)
    elif outcome["result"] == level["expected_output"]:
        show_feedback("Your output matches! Press Submit to check more orders.", ACCENT_COLOR)
    else:
        show_feedback("Your output does not match yet. Check the steps above.", ERROR_COLOR)
    state["results_shown"] = True


def submit_code():
    """Submit button: check the lambda on the order and on hidden test orders."""
    level = state["level"]
    clear_results()
    try:
        report = check_solution(level, widgets["lambda_text"].get())
    except Exception:
        show_feedback(UNEXPECTED_ERROR_MESSAGE, ERROR_COLOR)
        state["results_shown"] = True
        return

    # Only the pass count is shown, never the hidden test data.
    if not report["passed"]:
        # A failed submit never changes progress, not even on a completed level.
        show_feedback("Not correct yet. " + report["message"], ERROR_COLOR)
        state["results_shown"] = True
        return

    # Every check passed: stars depend only on the hints used in this attempt.
    level_id = level["id"]
    used = hints_used.get(level_id, 0)
    earned = calculate_stars(used)
    best = record_best_stars(best_stars, level_id, earned)  # keeps the higher rating
    mark_level_completed(completed_levels, level_id)  # a set: counted only once
    refresh_navigation()
    update_progress()

    # Short summary in the visualizer; the hidden test data is never shown.
    summary = [
        ("Submit results:", "heading"),
        ("Correct solution! " + report["message"], "good"),
        ("Hints used: " + str(used) + "  →  " + star_text(earned), None),
        ("Best rating for this level: " + star_text(best), None),
    ]
    next_id = get_next_level_id(level_id, LEVEL_IDS)
    all_done = count_completed(completed_levels, LEVEL_IDS) == len(LEVEL_IDS)
    if all_done:
        summary.append(("Total stars: " + total_stars_text(), None))
    elif next_id is not None:
        summary.append((LEVEL_BY_ID[next_id]["name"] + " is unlocked.", "good"))
    set_text(widgets["visualizer_text"], summary)

    if all_done:
        message = ALL_COMPLETED_MESSAGE + " You earned " + total_stars_text() + " stars."
    else:
        message = "Order completed! You earned " + star_text(earned) + "."
        if earned < 3:
            message += " Great job! Try again without hints to improve your best rating."
    show_feedback(message, ACCENT_COLOR)
    state["results_shown"] = True


def reset_code():
    """Reset button: restore the starting lambda text and clear all results.

    On a completed level, Reset also starts a fresh practice attempt without hints.
    Completion, unlocked levels and the best rating are always kept.
    """
    level = state["level"]
    set_lambda_text(level["starter_lambda"])
    clear_results()
    if level["id"] in completed_levels:
        hints_used[level["id"]] = 0
        show_notebook(level)
        update_hint_button()
        show_feedback("Fresh practice attempt started. Your best rating is kept.", MUTED_TEXT_COLOR)
        state["results_shown"] = True  # editing the lambda clears this note


def format_trace(level, outcome):
    """Turn the recorded steps into (text, tag) lines for the visualizer."""
    steps = outcome["steps"]
    level_id = level["id"]
    lines = []

    # The lambda was rejected before it was ever called.
    if not outcome["success"] and not steps:
        return [("Stopped: " + outcome["error"], "bad")]

    if level_id == 1:
        lines.append(("Your lambda was called once:", "heading"))
        for step in steps:
            lines.append((str(step["inputs"][0]) + " → " + str(step["output"]), None))

    elif level_id == 2:
        lines.append(("map() called your lambda for each ingredient:", "heading"))
        for step in steps:
            lines.append((str(step["inputs"][0]) + " → " + str(step["output"]), None))

    elif level_id == 3:
        lines.append(("filter() checked each ingredient:", "heading"))
        for step in steps:
            text = str(step["inputs"][0]) + " → " + str(step["output"])
            if step["output"]:
                lines.append((text + "   kept", "good"))
            else:
                lines.append((text + "   removed", "bad"))
        if outcome["success"]:
            lines.append(("Filtered list: " + str(outcome["result"]), None))

    elif level_id == 4:
        lines.append(("reduce() combined two values at a time (acc = result so far):",
                      "heading"))
        for step in steps:
            accumulator, item = step["inputs"]
            lines.append(("acc=" + str(accumulator) + ", item=" + str(item)
                          + " → " + str(step["output"]), None))
        if outcome["success"]:
            lines.append(("Final value: " + str(outcome["result"]), None))

    elif level_id == 5:
        lines.append(("Captured serving_count = " + str(outcome["serving_count"]), "heading"))
        lines.append(("map() called the closure for each ingredient:", "heading"))
        for step in steps:
            lines.append((str(step["inputs"][0]) + " → " + str(step["output"]), None))

    if not outcome["success"]:
        lines.append(("Stopped: " + outcome["error"], "bad"))
        return lines

    lines.append(("", None))
    lines.append(("Your output: " + str(outcome["result"]), None))
    lines.append(("Expected:    " + str(level["expected_output"]), None))
    if outcome["result"] == level["expected_output"]:
        lines.append(("Match!", "good"))
    else:
        lines.append(("Not a match yet.", "bad"))
    return lines
