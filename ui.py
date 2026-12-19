# The Tkinter interface of Lambda Kitchen.
#
# Sections, in order:
#   1. Colors, fonts and texts
#   2. Game state
#   3. Main window
#   4. Images and fallbacks
#   5. Small widget helpers
#   6. Building the panels
#   7. Showing a level
#   8. Animations (after() only)
#   9. Button handlers

import os
import tkinter as tk

from levels import LEVELS, INGREDIENT_STYLES, ingredient_image_path
from validator import run_solution, check_solution
from visualizer import format_trace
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


# ---------------------------------------------------------------------------
# 1. Colors, fonts and texts
# ---------------------------------------------------------------------------

# Main palette
CREAM = "#F7F3EA"
SAGE = "#375B48"
WOOD = "#E9D1AD"
ROSE = "#D98C79"  # palette reference; used through ROSE_TINT and ERROR_TEXT_COLOR
FOREST = "#26392E"
HONEY = "#E8BD62"

# Lighter and darker shades of the palette
PANEL_COLOR = "#FFFDFA"  # soft white panels
TEXT_COLOR = "#3B2F2A"  # dark brown text
MUTED_TEXT_COLOR = "#8A7F74"
LIGHT_TEXT_COLOR = "#FFFFFF"
SAGE_TINT = "#DCE8DF"  # completed levels, kept ingredients
ROSE_TINT = "#F6E1DA"  # removed ingredients
HONEY_TINT = "#F8E7BF"  # highlights and rewards
WOOD_PALE = "#F1E7D7"  # locked and disabled buttons
ERROR_TEXT_COLOR = "#A94E39"  # a darker rose that is easy to read on white
EDITOR_INPUT_COLOR = "#34503F"  # the editable lambda line
EDITOR_TEXT_COLOR = "#F3EFE6"
FIXED_CODE_COLOR = "#A9BBAE"  # read-only code is dimmer than the lambda line

TITLE_FONT = ("Segoe UI", 22, "bold")
SUBTITLE_FONT = ("Segoe UI", 11)
PROGRESS_FONT = ("Segoe UI", 13, "bold")
PANEL_TITLE_FONT = ("Segoe UI", 12, "bold")
BODY_FONT = ("Segoe UI", 11)
BOLD_FONT = ("Segoe UI", 11, "bold")
SMALL_FONT = ("Segoe UI", 9)
QUOTE_FONT = ("Segoe UI", 12, "italic")
BUTTON_FONT = ("Segoe UI", 10, "bold")
CODE_FONT = ("Consolas", 12)
SMALL_CODE_FONT = ("Consolas", 9)
EDITOR_FONT = ("Consolas", 11)
NOTEBOOK_CODE_FONT = ("Consolas", 11)
TRACE_BOLD_FONT = ("Consolas", 11, "bold")
CARD_NUMBER_FONT = ("Segoe UI", 15, "bold")

OUTER_PADDING = 12
INNER_PADDING = 8
PORTRAIT_SIZE = 40
INGREDIENT_ICON_SIZE = 22

# Animation timing in milliseconds
STEP_DELAY = 350
BLINK_DELAY = 300

VISUALIZER_PLACEHOLDER = "Run your code to see each step here."
FEEDBACK_PLACEHOLDER = "Press Run to try your lambda, or Submit to check it."
UNEXPECTED_ERROR_MESSAGE = "Something went wrong. Please check your lambda and try again."
ALL_COMPLETED_MESSAGE = "Congratulations! You have completed all core lessons."

# Images are looked up next to this file, so the game works from any folder.
PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 2. Game state
# ---------------------------------------------------------------------------

# Playable levels in order, and a quick way to find a level by its id.
LEVEL_IDS = [level["id"] for level in LEVELS]
LEVEL_BY_ID = {level["id"]: level for level in LEVELS}

# Widgets that other functions update later, stored by name when created.
widgets = {}

# The current level, and whether results are on screen for the current text.
state = {"level": None, "results_shown": False}

# Ids of completed levels. A set keeps every id only once.
completed_levels = set()

# Level id -> number of hints revealed in the current attempt.
hints_used = {}

# Level id -> best star rating earned so far (1 to 3).
best_stars = {}

# Loaded images by (path, size). Tkinter forgets an image that nothing refers
# to, so they are kept here. A missing image is stored as None.
image_cache = {}

# Ids of pending after() callbacks, so they can be cancelled.
animation_jobs = []


# ---------------------------------------------------------------------------
# 3. Main window
# ---------------------------------------------------------------------------

def create_main_window(root):
    root.title("Lambda Kitchen")
    root.geometry("1200x800")
    root.minsize(900, 650)
    root.configure(bg=CREAM)
    widgets["root"] = root

    # Only the content row (row 2) grows when the window is resized.
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)

    create_header(root).grid(row=0, column=0, sticky="ew")
    create_level_navigation(root).grid(
        row=1, column=0, sticky="ew", padx=OUTER_PADDING, pady=(OUTER_PADDING, 0))
    create_content_area(root).grid(
        row=2, column=0, sticky="nsew", padx=OUTER_PADDING, pady=OUTER_PADDING)

    # Pending animations are cancelled before the window closes.
    root.protocol("WM_DELETE_WINDOW", lambda: close_window(root))

    show_level(LEVELS[0])


def close_window(root):
    cancel_animations()
    root.destroy()


# ---------------------------------------------------------------------------
# 4. Images and fallbacks
# ---------------------------------------------------------------------------

def load_image(relative_path, max_size=None):
    """Return a tk.PhotoImage for a PNG in the project, or None if it is missing.

    An image larger than max_size pixels is shrunk with subsample().
    """
    key = (relative_path, max_size)
    if key in image_cache:
        return image_cache[key]

    image = None
    path = os.path.join(PROJECT_FOLDER, relative_path)
    if os.path.isfile(path):
        try:
            image = tk.PhotoImage(file=path)
            if max_size is not None:
                largest = max(image.width(), image.height())
                factor = (largest + max_size - 1) // max_size  # rounded up
                if factor > 1:
                    image = image.subsample(factor)
        except tk.TclError:
            image = None  # not a valid image: use the fallback

    image_cache[key] = image
    return image


def make_icon(parent, image_path, letters, color, size, background):
    """Show the image if it exists; otherwise a colored circle with letters."""
    image = load_image(image_path, size)
    if image is not None:
        return tk.Label(parent, image=image, bg=background, bd=0)

    canvas = tk.Canvas(parent, width=size, height=size, bg=background, highlightthickness=0)
    canvas.create_oval(1, 1, size - 1, size - 1, fill=color, outline="")
    canvas.create_text(size / 2, size / 2, text=letters, fill=text_color_on(color),
                       font=("Segoe UI", max(8, size // 3), "bold"))
    return canvas


def text_color_on(color):
    """Dark letters on light colors, white letters on dark colors."""
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    brightness = (299 * red + 587 * green + 114 * blue) / 1000
    if brightness > 165:
        return FOREST
    return LIGHT_TEXT_COLOR


def initials(name):
    # "Grandpa Leo" -> "GL", "The Rivera Family" -> "RF"
    letters = ""
    for word in name.split():
        if word.lower() != "the" and len(letters) < 2:
            letters += word[0]
    return letters.upper()


# ---------------------------------------------------------------------------
# 5. Small widget helpers
# ---------------------------------------------------------------------------

def make_button(parent, text, command, pady):
    """A flat button; its colors are set with paint_button()."""
    return tk.Button(parent, text=text, command=command, font=BUTTON_FONT, relief="flat",
                     pady=pady, disabledforeground=MUTED_TEXT_COLOR)


def paint_button(button, background, foreground):
    button.config(bg=background, fg=foreground,
                  activebackground=background, activeforeground=foreground)


def create_panel(parent, title, note=""):
    """A white panel with a wooden border, a title and an optional small note."""
    panel = tk.Frame(parent, bg=PANEL_COLOR, highlightbackground=WOOD, highlightthickness=2)
    title_row = tk.Frame(panel, bg=PANEL_COLOR)
    title_row.pack(fill="x", padx=INNER_PADDING, pady=(INNER_PADDING, 2))
    tk.Label(title_row, text=title, font=PANEL_TITLE_FONT, fg=SAGE,
             bg=PANEL_COLOR).pack(side="left")
    if note:
        tk.Label(title_row, text=note, font=SMALL_FONT, fg=MUTED_TEXT_COLOR,
                 bg=PANEL_COLOR).pack(side="right")
    return panel


def create_read_only_text(parent, height, font, foreground, background):
    """A Text widget that the player can read and scroll, but not edit."""
    return tk.Text(parent, height=height, width=30, font=font, fg=foreground, bg=background,
                   relief="flat", wrap="word", state="disabled")


def create_scrolled_text(panel, height, font):
    """A read-only Text with a scrollbar, filling the rest of the panel."""
    text_area = tk.Frame(panel, bg=PANEL_COLOR)
    text_area.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    text = create_read_only_text(text_area, height, font, TEXT_COLOR, PANEL_COLOR)
    scrollbar = tk.Scrollbar(text_area, command=text.yview)
    text.config(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    return text


def set_text(text_widget, lines):
    """Replace the content of a read-only Text widget.

    lines is a list of (text, tags) pairs; tags can be None, one tag or a tuple.
    """
    text_widget.config(state="normal")
    text_widget.delete("1.0", "end")
    for line_text, tags in lines:
        text_widget.insert("end", line_text + "\n", tags)
    text_widget.delete("end-2c")  # remove the last newline
    text_widget.config(state="disabled")


def clear_children(frame):
    for child in frame.winfo_children():
        child.destroy()


# ---------------------------------------------------------------------------
# 6. Building the panels
# ---------------------------------------------------------------------------

def create_header(parent):
    header = tk.Frame(parent, bg=FOREST, padx=OUTER_PADDING * 2, pady=INNER_PADDING)
    header.columnconfigure(0, weight=1)

    title_area = tk.Frame(header, bg=FOREST)
    title_area.grid(row=0, column=0, sticky="w")
    tk.Label(title_area, text="Lambda Kitchen", font=TITLE_FONT, fg=CREAM,
             bg=FOREST).pack(anchor="w")
    tk.Label(title_area, text="Learn Functional Programming Through Cooking",
             font=SUBTITLE_FONT, fg=WOOD, bg=FOREST).pack(anchor="w")

    # Completed levels and stars, filled in by update_progress().
    score_area = tk.Frame(header, bg=FOREST)
    score_area.grid(row=0, column=1, sticky="e")
    widgets["progress_label"] = tk.Label(score_area, font=PROGRESS_FONT, fg=CREAM, bg=FOREST)
    widgets["progress_label"].pack(anchor="e")
    widgets["stars_label"] = tk.Label(score_area, font=PROGRESS_FONT, fg=HONEY, bg=FOREST)
    widgets["stars_label"].pack(anchor="e")
    return header


def create_level_navigation(parent):
    # Only the five playable levels are shown; FUTURE_LEVEL_NAMES in levels.py
    # lists levels that may be added later.
    navigation = tk.Frame(parent, bg=CREAM)
    widgets["level_buttons"] = {}

    for index, level in enumerate(LEVELS):
        # chosen_level=level saves the current level in the lambda. Without the
        # default value, every button would open the last level of the loop.
        button = make_button(navigation, level["name"],
                             lambda chosen_level=level: show_level(chosen_level), pady=6)
        button.grid(row=0, column=index, sticky="ew", padx=3)
        navigation.columnconfigure(index, weight=1, uniform="level")
        widgets["level_buttons"][level["id"]] = button

    return navigation


def create_content_area(parent):
    content = tk.Frame(parent, bg=CREAM)
    # uniform="column" keeps both columns the same width.
    content.columnconfigure(0, weight=1, uniform="column")
    content.columnconfigure(1, weight=1, uniform="column")
    content.rowconfigure(0, weight=1)

    create_left_column(content).grid(row=0, column=0, sticky="nsew", padx=(0, INNER_PADDING))
    create_right_column(content).grid(row=0, column=1, sticky="nsew", padx=(INNER_PADDING, 0))
    return content


def create_left_column(parent):
    column = tk.Frame(parent, bg=CREAM)
    column.columnconfigure(0, weight=1)

    panels = [
        create_order_panel(column),
        create_counter_panel(column),
        create_expected_output_panel(column),
        create_notebook_panel(column),
    ]
    for row, panel in enumerate(panels):
        panel.grid(row=row, column=0, sticky="nsew", pady=(0, INNER_PADDING))

    column.rowconfigure(3, weight=1)  # the notebook takes any extra height
    return column


def create_right_column(parent):
    column = tk.Frame(parent, bg=CREAM)
    column.columnconfigure(0, weight=1)

    parts = [
        create_code_editor(column),
        create_action_buttons(column),
        create_visualizer_panel(column),
        create_feedback_panel(column),
    ]
    for row, part in enumerate(parts):
        part.grid(row=row, column=0, sticky="nsew", pady=(0, INNER_PADDING))

    column.rowconfigure(2, weight=1)  # the visualizer takes any extra height
    return column


def create_order_panel(parent):
    panel = create_panel(parent, "Customer Order")
    row = tk.Frame(panel, bg=PANEL_COLOR)
    row.pack(fill="x", padx=INNER_PADDING, pady=(0, INNER_PADDING))

    # The portrait (or its fallback) is added by show_customer().
    portrait_holder = tk.Frame(row, bg=PANEL_COLOR)
    portrait_holder.pack(side="left", anchor="n", padx=(0, INNER_PADDING))

    details = tk.Frame(row, bg=PANEL_COLOR)
    details.pack(side="left", fill="x", expand=True)
    customer_label = tk.Label(details, font=BOLD_FONT, fg=TEXT_COLOR, bg=PANEL_COLOR, anchor="w")
    customer_label.pack(fill="x")

    # The order is shown in a small cream speech bubble that wraps with the panel.
    order_label = tk.Label(details, font=QUOTE_FONT, fg=TEXT_COLOR, bg=CREAM, anchor="w",
                           justify="left", padx=10, pady=3)
    order_label.pack(anchor="w")
    details.bind("<Configure>", lambda event: order_label.config(wraplength=event.width - 24))

    widgets["portrait_holder"] = portrait_holder
    widgets["customer_label"] = customer_label
    widgets["order_label"] = order_label
    return panel


def create_counter_panel(parent):
    panel = create_panel(parent, "Kitchen Counter")

    # The Python input lines, for example "ingredients = [2, 3, 4]".
    input_label = tk.Label(panel, font=SMALL_CODE_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR,
                           justify="left")
    input_label.pack(anchor="w", padx=INNER_PADDING)

    # The ingredient cards are added by show_counter_cards().
    card_row = tk.Frame(panel, bg=PANEL_COLOR)
    card_row.pack(anchor="w", padx=INNER_PADDING, pady=(2, 6))

    widgets["input_label"] = input_label
    widgets["card_row"] = card_row
    widgets["counter_cards"] = []
    return panel


def create_expected_output_panel(parent):
    panel = create_panel(parent, "Expected Output")
    widgets["expected_label"] = tk.Label(panel, font=CODE_FONT, fg=SAGE, bg=PANEL_COLOR)
    widgets["expected_label"].pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    return panel


def create_notebook_panel(parent):
    panel = create_panel(parent, "Chef's Notebook")
    notebook_text = create_scrolled_text(panel, 3, BODY_FONT)

    notebook_text.tag_configure("info", foreground=MUTED_TEXT_COLOR)
    notebook_text.tag_configure("code", font=NOTEBOOK_CODE_FONT, foreground=SAGE)
    notebook_text.tag_configure("hint_title", foreground=SAGE, font=BUTTON_FONT)
    notebook_text.tag_configure("hint", foreground=SAGE, background=HONEY_TINT)

    widgets["notebook_text"] = notebook_text
    return panel


def create_code_editor(parent):
    panel = create_panel(parent, "Code Editor", "Only the highlighted line is checked")

    # Dark area: read-only code above and below one editable lambda line.
    editor_area = tk.Frame(panel, bg=FOREST, padx=INNER_PADDING, pady=2)
    editor_area.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    code_before = create_read_only_text(editor_area, 1, EDITOR_FONT, FIXED_CODE_COLOR, FOREST)
    code_before.config(wrap="none")
    code_before.pack(fill="x")

    lambda_row = tk.Frame(editor_area, bg=FOREST)
    lambda_row.pack(fill="x", pady=1)

    # The indent label lines the lambda up with the code around it.
    indent_label = tk.Label(lambda_row, font=EDITOR_FONT, bg=FOREST)
    indent_label.pack(side="left")

    lambda_text = tk.StringVar()
    lambda_entry = tk.Entry(lambda_row, textvariable=lambda_text, font=EDITOR_FONT,
                            bg=EDITOR_INPUT_COLOR, fg=EDITOR_TEXT_COLOR,
                            insertbackground=EDITOR_TEXT_COLOR, relief="flat",
                            highlightthickness=1, highlightbackground=HONEY,
                            highlightcolor=HONEY)
    lambda_entry.pack(side="left", fill="x", expand=True, ipady=2)

    # Enter works like the Run button, and any edit makes old results out of date.
    lambda_entry.bind("<Return>", lambda event: run_code())
    lambda_text.trace_add("write", lambda *args: on_lambda_changed())

    code_after = create_read_only_text(editor_area, 1, EDITOR_FONT, FIXED_CODE_COLOR, FOREST)
    code_after.config(wrap="none")
    code_after.pack(fill="both", expand=True)

    widgets["code_before"] = code_before
    widgets["code_after"] = code_after
    widgets["indent_label"] = indent_label
    widgets["lambda_entry"] = lambda_entry
    widgets["lambda_text"] = lambda_text
    return panel


def create_action_buttons(parent):
    button_row = tk.Frame(parent, bg=CREAM)

    # Wood buttons are secondary, green buttons are the main actions.
    # (widget name, text, background, text color, function to call)
    buttons = [
        ("reset_button", "Reset", WOOD, TEXT_COLOR, reset_code),
        ("hint_button", "Hint", WOOD, TEXT_COLOR, show_hint),
        ("run_button", "Run", SAGE, LIGHT_TEXT_COLOR, run_code),
        ("submit_button", "Submit", FOREST, LIGHT_TEXT_COLOR, submit_code),
        ("next_button", "Next Level →", WOOD_PALE, TEXT_COLOR, go_to_next_level),
    ]
    for index, (name, text, background, foreground, command) in enumerate(buttons):
        button = make_button(button_row, text, command, pady=4)
        paint_button(button, background, foreground)
        button.config(cursor="hand2")
        button.grid(row=0, column=index, sticky="ew", padx=2)
        button_row.columnconfigure(index, weight=1)
        widgets[name] = button

    return button_row


def create_visualizer_panel(parent):
    panel = create_panel(parent, "Execution Visualizer")
    visualizer_text = create_scrolled_text(panel, 2, NOTEBOOK_CODE_FONT)
    visualizer_text.config(pady=4)  # the last line never touches the bottom edge

    # The tags used by visualizer.py
    visualizer_text.tag_configure("muted", foreground=MUTED_TEXT_COLOR, font=BODY_FONT)
    visualizer_text.tag_configure("heading", foreground=SAGE, font=TRACE_BOLD_FONT)
    visualizer_text.tag_configure("label", foreground=MUTED_TEXT_COLOR)
    visualizer_text.tag_configure("good", foreground=SAGE, background=SAGE_TINT)
    visualizer_text.tag_configure("bad", foreground=ERROR_TEXT_COLOR, background=ROSE_TINT)
    visualizer_text.tag_configure("banner", foreground=FOREST, background=HONEY_TINT,
                                  font=TRACE_BOLD_FONT)
    visualizer_text.tag_configure("total", foreground=FOREST, background=HONEY_TINT,
                                  font=TRACE_BOLD_FONT)
    visualizer_text.tag_configure("match", foreground=SAGE, font=TRACE_BOLD_FONT)
    visualizer_text.tag_configure("reward", foreground=FOREST, background=HONEY_TINT)

    # "active" marks the step highlighted by the animation; it is drawn on top.
    visualizer_text.tag_configure("active", background=HONEY)
    visualizer_text.tag_raise("active")

    widgets["visualizer_text"] = visualizer_text
    return panel


def create_feedback_panel(parent):
    panel = create_panel(parent, "Feedback")
    feedback_label = tk.Label(panel, font=BODY_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR,
                              justify="left", anchor="w")
    feedback_label.pack(fill="x", padx=INNER_PADDING, pady=(0, INNER_PADDING))

    # Re-wrap the feedback text whenever the panel changes width.
    panel.bind("<Configure>",
               lambda event: feedback_label.config(wraplength=event.width - 3 * INNER_PADDING))
    widgets["feedback_label"] = feedback_label
    return panel


# ---------------------------------------------------------------------------
# 7. Showing a level
# ---------------------------------------------------------------------------

def show_level(level):
    """Fill every panel with the data of the selected level."""
    if not is_level_unlocked(level["id"], completed_levels, LEVEL_IDS):
        return  # a locked level never opens

    state["level"] = level
    refresh_navigation()
    update_progress()

    show_customer(level)
    widgets["input_label"].config(text="   ".join(get_input_lines(level)))
    show_counter_cards(level)
    widgets["expected_label"].config(text=str(level["expected_output"]))

    show_code_template(level)
    show_notebook(level)
    update_hint_button()
    clear_results()


def show_customer(level):
    customer = level["customer"]
    holder = widgets["portrait_holder"]
    clear_children(holder)
    make_icon(holder, customer["portrait"], initials(customer["name"]), customer["color"],
              PORTRAIT_SIZE, PANEL_COLOR).pack()

    widgets["customer_label"].config(text=customer["name"] + "  ·  " + customer["role"])
    widgets["order_label"].config(text='"' + level["customer_order"] + '"')


def get_input_lines(level):
    """The Python lines that create the input, for example "quantity = 3"."""
    # A single number is called "quantity", a list is called "ingredients".
    if isinstance(level["input_data"], list):
        lines = ["ingredients = " + str(level["input_data"])]
    else:
        lines = ["quantity = " + str(level["input_data"])]
    if "serving_count" in level:
        lines.append("serving_count = " + str(level["serving_count"]))
    return lines


def get_quantities(level):
    # A single number is shown as one card.
    if isinstance(level["input_data"], list):
        return level["input_data"]
    return [level["input_data"]]


def show_counter_cards(level):
    """One card per ingredient: a picture (or colored circle), the quantity and the name."""
    card_row = widgets["card_row"]
    clear_children(card_row)
    widgets["counter_cards"] = []

    for quantity, name in zip(get_quantities(level), level["ingredient_names"]):
        card = tk.Frame(card_row, bg=WOOD, padx=10, pady=2)
        card.pack(side="left", padx=(0, INNER_PADDING))
        color = INGREDIENT_STYLES.get(name, SAGE)
        make_icon(card, ingredient_image_path(name), name[0], color,
                  INGREDIENT_ICON_SIZE, WOOD).pack()
        tk.Label(card, text=str(quantity), font=CARD_NUMBER_FONT, fg=TEXT_COLOR,
                 bg=WOOD).pack()
        tk.Label(card, text=name, font=SMALL_FONT, fg=TEXT_COLOR, bg=WOOD).pack()
        widgets["counter_cards"].append(card)


def card_quantity_texts():
    # On each card: picture, quantity, name. The quantity is the second widget.
    return [card.winfo_children()[1].cget("text") for card in widgets["counter_cards"]]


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
    widgets["lambda_text"].set(text)
    widgets["lambda_entry"].icursor("end")


def show_notebook(level):
    lines = [
        ("Topic: " + level["topic"] + "  |  Difficulty: " + level["difficulty"], "info"),
        (level["explanation"], None),
        ("", None),
        ("Example:", None),
        (level["example"], "code"),
    ]
    # The hints revealed so far stay below the example.
    used = hints_used.get(level["id"], 0)
    if used > 0:
        lines.append(("", None))
        lines.append(("Hints:", "hint_title"))
        for number in range(used):
            lines.append((str(number + 1) + ". " + level["hints"][number], "hint"))
    set_text(widgets["notebook_text"], lines)


def refresh_navigation():
    """Show every level button as locked, selected, completed or available."""
    for level in LEVELS:
        level_id = level["id"]
        button = widgets["level_buttons"][level_id]

        if not is_level_unlocked(level_id, completed_levels, LEVEL_IDS):
            button.config(text="🔒 " + level["name"], state="disabled", cursor="")
            paint_button(button, WOOD_PALE, TEXT_COLOR)
            continue

        text = level["name"]
        if level_id in completed_levels:
            # For example "✓ Map 2★": completed, with its best rating.
            text = "✓ " + text + " " + str(best_stars.get(level_id, 0)) + "★"
        button.config(text=text, state="normal", cursor="hand2")

        if level_id == state["level"]["id"]:
            paint_button(button, FOREST, CREAM)
        elif level_id in completed_levels:
            paint_button(button, SAGE_TINT, SAGE)
        else:
            paint_button(button, WOOD, TEXT_COLOR)


def update_progress():
    """Update the header counters and the Next Level button."""
    done = count_completed(completed_levels, LEVEL_IDS)
    widgets["progress_label"].config(text="Completed: " + str(done) + " / " + str(len(LEVEL_IDS)))
    widgets["stars_label"].config(text="★ Stars: " + total_stars_text())

    # Next Level works when this level is completed and another level follows.
    level_id = state["level"]["id"]
    button = widgets["next_button"]
    if level_id in completed_levels and get_next_level_id(level_id, LEVEL_IDS) is not None:
        button.config(state="normal", cursor="hand2")
        paint_button(button, HONEY, FOREST)
    else:
        button.config(state="disabled", cursor="")
        paint_button(button, WOOD_PALE, TEXT_COLOR)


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


def total_stars_text():
    # For example "7 / 15"
    return str(count_total_stars(best_stars, LEVEL_IDS)) + " / " + str(max_total_stars(LEVEL_IDS))


def star_text(count):
    if count == 1:
        return "1 star"
    return str(count) + " stars"


def star_symbols(count):
    # 2 -> "★★☆"
    return "★" * count + "☆" * (3 - count)


def show_feedback(message, color):
    widgets["feedback_label"].config(text=message, fg=color)


def clear_results():
    """Remove old steps and feedback, so nothing stale stays on screen."""
    cancel_animations()
    set_text(widgets["visualizer_text"], [(VISUALIZER_PLACEHOLDER, "muted")])
    show_feedback(FEEDBACK_PLACEHOLDER, MUTED_TEXT_COLOR)
    state["results_shown"] = False


def on_lambda_changed():
    # Results belong to the code that produced them; edited code clears them.
    cancel_animations()
    if state["results_shown"]:
        clear_results()


# ---------------------------------------------------------------------------
# 8. Animations
#
# All text is on screen before an animation starts; animations only change
# colors, using after(). They never change results, completion or stars.
# ---------------------------------------------------------------------------

def schedule(delay, callback):
    """Call callback after delay milliseconds, and remember the job."""
    job = widgets["root"].after(delay, callback)
    animation_jobs.append(job)


def cancel_animations():
    """Cancel every pending job and put all colors back to normal."""
    if "root" not in widgets:
        return
    for job in animation_jobs:
        widgets["root"].after_cancel(job)
    animation_jobs.clear()

    remove_highlights()
    widgets["feedback_label"].config(bg=PANEL_COLOR)
    widgets["stars_label"].config(fg=HONEY)


def remove_highlights():
    widgets["visualizer_text"].tag_remove("active", "1.0", "end")
    for card in widgets["counter_cards"]:
        set_card_color(card, WOOD)


def set_card_color(card, color):
    card.config(bg=color)
    for child in card.winfo_children():
        child.config(bg=color)


def animate_trace(level):
    """Highlight each recorded step, one after another, with its ingredient card."""
    ranges = widgets["visualizer_text"].tag_ranges("step")  # start, end, start, end, ...
    cards = widgets["counter_cards"]

    # reduce() starts with the first two items, so step 1 belongs to the second card.
    first_card = 0
    if level["id"] == 4:
        first_card = 1

    step_count = len(ranges) // 2
    for index in range(step_count):
        start = ranges[2 * index]
        end = ranges[2 * index + 1]
        card = None
        if first_card + index < len(cards):
            card = cards[first_card + index]
        # Default values save this step's start, end and card in the lambda.
        schedule(index * STEP_DELAY,
                 lambda start=start, end=end, card=card: highlight_step(start, end, card))
    schedule(step_count * STEP_DELAY, finish_trace_animation)


def highlight_step(start, end, card):
    remove_highlights()
    text = widgets["visualizer_text"]
    text.tag_add("active", start, end)
    text.see(start)
    if card is not None:
        set_card_color(card, HONEY_TINT)


def finish_trace_animation():
    remove_highlights()
    # Go back to the top, so the first line is never cut in half.
    # Tk cannot scroll past the last line, so scrolling to the end of a long
    # trace could leave the top line half hidden. The scrollbar shows the rest.
    widgets["visualizer_text"].yview_moveto(0)


def blink(widget, option, colors, times):
    """Switch widget[option] between two colors, ending on the second one."""
    for number in range(times * 2):
        color = colors[number % 2]
        schedule(number * BLINK_DELAY, lambda color=color: widget.config({option: color}))


# ---------------------------------------------------------------------------
# 9. Button handlers
# ---------------------------------------------------------------------------

def run_code():
    """Run: run the lambda on the level's input and show every step."""
    level = state["level"]
    clear_results()
    source = widgets["lambda_text"].get()
    try:
        outcome = run_solution(level, source, trace=True)
        lines = format_trace(level, outcome, source)
    except Exception:
        # Never show a raw traceback in the game.
        show_feedback(UNEXPECTED_ERROR_MESSAGE, ERROR_TEXT_COLOR)
        state["results_shown"] = True
        return

    set_text(widgets["visualizer_text"], lines)
    state["results_shown"] = True
    animate_trace(level)

    if not outcome["success"]:
        show_feedback(outcome["error"], ERROR_TEXT_COLOR)
    elif outcome["result"] != level["expected_output"]:
        show_feedback("Your output does not match yet. Check the steps above.", ERROR_TEXT_COLOR)
    else:
        show_feedback("Your output matches! Press Submit to check more orders.", SAGE)
        blink(widgets["feedback_label"], "bg", [HONEY_TINT, PANEL_COLOR], times=2)


def submit_code():
    """Submit: check the lambda on the order and on hidden test orders."""
    level = state["level"]
    clear_results()
    state["results_shown"] = True
    try:
        report = check_solution(level, widgets["lambda_text"].get())
    except Exception:
        show_feedback(UNEXPECTED_ERROR_MESSAGE, ERROR_TEXT_COLOR)
        return

    # A failed submit never changes progress. Only the pass count is shown.
    if not report["passed"]:
        show_feedback("Not correct yet. " + report["message"], ERROR_TEXT_COLOR)
        return

    # Every check passed: the stars depend only on the hints used in this attempt.
    level_id = level["id"]
    used = hints_used.get(level_id, 0)
    earned = calculate_stars(used)
    best = record_best_stars(best_stars, level_id, earned)  # keeps the higher rating
    mark_level_completed(completed_levels, level_id)  # a set: counted only once
    refresh_navigation()
    update_progress()

    set_text(widgets["visualizer_text"], submit_summary(level_id, report, used, earned, best))
    show_feedback(submit_message(earned), SAGE)
    blink(widgets["feedback_label"], "bg", [HONEY_TINT, PANEL_COLOR], times=2)
    blink(widgets["stars_label"], "fg", [CREAM, HONEY], times=3)


def all_levels_completed():
    return count_completed(completed_levels, LEVEL_IDS) == len(LEVEL_IDS)


def submit_summary(level_id, report, used, earned, best):
    """Visualizer lines after a correct submit; the hidden test data is never shown."""
    lines = [
        ("Submit results:", "heading"),
        ("Correct solution! " + report["message"], "good"),
        ("Hints used: " + str(used) + "  →  " + star_symbols(earned) + " " + star_text(earned),
         "reward"),
        ("Best rating for this level: " + star_text(best), None),
    ]
    next_id = get_next_level_id(level_id, LEVEL_IDS)
    if all_levels_completed():
        lines.append(("Total stars: " + total_stars_text(), "total"))
    elif next_id is not None:
        lines.append((LEVEL_BY_ID[next_id]["name"] + " is unlocked.", "good"))
    return lines


def submit_message(earned):
    if all_levels_completed():
        return (ALL_COMPLETED_MESSAGE + " You earned " + star_text(earned) + "."
                + " Total: " + total_stars_text() + " stars.")
    message = "Order complete! You earned " + star_text(earned) + "."
    if earned < 3:
        message += " Great job! Try again without hints to improve your best rating."
    return message


def reset_code():
    """Reset: restore the starting lambda and clear the results.

    On a completed level, Reset also starts a fresh attempt without hints.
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


def show_hint():
    """Hint: reveal the next hint in the Chef's Notebook."""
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
