import tkinter as tk

from levels import LEVELS, FUTURE_LEVEL_NAMES

BACKGROUND_COLOR = "#F7F3EA"  # cream
ACCENT_COLOR = "#375B48"  # sage green
WOOD_COLOR = "#E9D1AD"  # warm wood
EDITOR_COLOR = "#25372E"  # dark code editor
PANEL_COLOR = "#FFFDFA"  # soft white
TEXT_COLOR = "#3B2F2A"  # dark brown
EDITOR_TEXT_COLOR = "#F3EFE6"
MUTED_TEXT_COLOR = "#8A7F74"
LIGHT_TEXT_COLOR = "#FFFFFF"
DISABLED_ON_ACCENT_COLOR = "#C9D6CD"

TITLE_FONT = ("Segoe UI", 22, "bold")
SUBTITLE_FONT = ("Segoe UI", 11)
STAR_FONT = ("Segoe UI", 14, "bold")
PANEL_TITLE_FONT = ("Segoe UI", 12, "bold")
BODY_FONT = ("Segoe UI", 11)
QUOTE_FONT = ("Segoe UI", 13, "italic")
BUTTON_FONT = ("Segoe UI", 10, "bold")
CODE_FONT = ("Consolas", 12)
NOTEBOOK_CODE_FONT = ("Consolas", 11)
CARD_NUMBER_FONT = ("Segoe UI", 18, "bold")
CARD_CAPTION_FONT = ("Consolas", 9)

OUTER_PADDING = 12
INNER_PADDING = 8

VISUALIZER_PLACEHOLDER = "Run your code to see each step here."
FEEDBACK_PLACEHOLDER = "Feedback will appear here after you submit."

# Widgets that change when a new level is selected.
# They are stored here when created, so show_level() can update them.
widgets = {}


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

    # Placeholder: stars are not counted yet.
    star_counter = tk.Label(
        header, text="★ 0 / 21", font=STAR_FONT, fg=ACCENT_COLOR, bg=WOOD_COLOR
    )
    star_counter.grid(row=0, column=1, sticky="e")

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
            cursor="hand2",
            command=lambda chosen_level=level: show_level(chosen_level),
        )
        level_button.grid(row=0, column=index, sticky="ew", padx=2)
        navigation.columnconfigure(index, weight=1)
        widgets["level_buttons"][level["id"]] = level_button

    # Future levels are shown but stay disabled.
    for index, level_name in enumerate(FUTURE_LEVEL_NAMES, start=len(LEVELS)):
        future_button = tk.Button(
            navigation,
            text=level_name,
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


def create_panel(parent, title):
    """Return a white panel with a wooden border and a title."""
    panel = tk.Frame(
        parent, bg=PANEL_COLOR, highlightbackground=WOOD_COLOR, highlightthickness=2
    )
    tk.Label(
        panel, text=title, font=PANEL_TITLE_FONT, fg=ACCENT_COLOR, bg=PANEL_COLOR
    ).pack(anchor="w", padx=INNER_PADDING, pady=(INNER_PADDING, 2))
    return panel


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

    # A read-only Text widget with a scrollbar, so long explanations
    # can be scrolled instead of being cut off in small windows.
    notebook_text = tk.Text(
        text_area,
        height=3,
        width=30,
        font=BODY_FONT,
        fg=TEXT_COLOR,
        bg=PANEL_COLOR,
        relief="flat",
        wrap="word",
        state="disabled",
    )
    scrollbar = tk.Scrollbar(text_area, command=notebook_text.yview)
    notebook_text.config(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    notebook_text.pack(side="left", fill="both", expand=True)

    # Text marked with the "code" tag is shown in a code font.
    notebook_text.tag_configure("code", font=NOTEBOOK_CODE_FONT, foreground=ACCENT_COLOR)
    notebook_text.tag_configure("info", foreground=MUTED_TEXT_COLOR)

    widgets["notebook_text"] = notebook_text
    return panel


def create_right_column(parent):
    column = tk.Frame(parent, bg=BACKGROUND_COLOR)
    column.columnconfigure(0, weight=1)

    create_code_editor(column).grid(row=0, column=0, sticky="nsew", pady=(0, INNER_PADDING))
    create_action_buttons(column).grid(row=1, column=0, sticky="ew", pady=(0, INNER_PADDING))
    create_visualizer_panel(column).grid(row=2, column=0, sticky="nsew", pady=(0, INNER_PADDING))
    create_feedback_panel(column).grid(row=3, column=0, sticky="nsew", pady=(0, INNER_PADDING))

    # The editor grows the most, the visualizer a little.
    column.rowconfigure(0, weight=3)
    column.rowconfigure(2, weight=1)
    return column


def create_code_editor(parent):
    panel = create_panel(parent, "Code Editor")
    code_editor = tk.Text(
        panel,
        height=7,
        width=40,
        font=CODE_FONT,
        bg=EDITOR_COLOR,
        fg=EDITOR_TEXT_COLOR,
        insertbackground=EDITOR_TEXT_COLOR,
        relief="flat",
        padx=INNER_PADDING,
        pady=INNER_PADDING,
        wrap="none",
        undo=True,
    )
    code_editor.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))
    widgets["code_editor"] = code_editor
    return panel


def create_action_buttons(parent):
    button_row = tk.Frame(parent, bg=BACKGROUND_COLOR)

    # (text, background, disabled text color)
    button_styles = [
        ("Reset", WOOD_COLOR, MUTED_TEXT_COLOR),
        ("Hint", WOOD_COLOR, MUTED_TEXT_COLOR),
        ("Run", ACCENT_COLOR, DISABLED_ON_ACCENT_COLOR),
        ("Submit", ACCENT_COLOR, DISABLED_ON_ACCENT_COLOR),
    ]
    for index, (text, background, disabled_color) in enumerate(button_styles):
        # Disabled until the button's feature is implemented.
        action_button = tk.Button(
            button_row,
            text=text,
            font=BUTTON_FONT,
            bg=background,
            disabledforeground=disabled_color,
            relief="flat",
            pady=4,
            state="disabled",
        )
        action_button.grid(row=0, column=index, sticky="ew", padx=2)
        button_row.columnconfigure(index, weight=1)

    return button_row


def create_visualizer_panel(parent):
    panel = create_panel(parent, "Execution Visualizer")
    visualizer_label = tk.Label(panel, font=BODY_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR)
    visualizer_label.pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    widgets["visualizer_label"] = visualizer_label
    return panel


def create_feedback_panel(parent):
    panel = create_panel(parent, "Feedback")
    feedback_label = tk.Label(panel, font=BODY_FONT, fg=MUTED_TEXT_COLOR, bg=PANEL_COLOR)
    feedback_label.pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    widgets["feedback_label"] = feedback_label
    return panel


def show_level(level):
    """Fill every panel with the data of the selected level."""
    highlight_level_button(level["id"])

    widgets["order_label"].config(text='"' + level["customer_order"] + '"')

    # A single number is called "quantity", a list is called "ingredients".
    if isinstance(level["input_data"], list):
        variable_name = "ingredients"
    else:
        variable_name = "quantity"

    input_text = variable_name + " = " + str(level["input_data"])
    if "serving_count" in level:
        input_text += "\nserving_count = " + str(level["serving_count"])
    widgets["input_label"].config(text=input_text)

    show_counter_cards(level["input_data"])

    # str() shows a number as 6 and a list as [6, 9, 12].
    widgets["expected_label"].config(text=str(level["expected_output"]))

    code_editor = widgets["code_editor"]
    code_editor.delete("1.0", "end")
    code_editor.insert("1.0", level["starter_code"])
    code_editor.edit_reset()  # Undo should not go back to the previous level.

    show_notebook(level)

    widgets["visualizer_label"].config(text=VISUALIZER_PLACEHOLDER)
    widgets["feedback_label"].config(text=FEEDBACK_PLACEHOLDER)


def highlight_level_button(selected_id):
    for level_id, button in widgets["level_buttons"].items():
        if level_id == selected_id:
            button.config(bg=ACCENT_COLOR, fg=LIGHT_TEXT_COLOR,
                          activebackground=ACCENT_COLOR, activeforeground=LIGHT_TEXT_COLOR)
        else:
            button.config(bg=WOOD_COLOR, fg=TEXT_COLOR,
                          activebackground=WOOD_COLOR, activeforeground=TEXT_COLOR)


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
    notebook_text = widgets["notebook_text"]

    # The widget is read-only, so it is enabled briefly to change its text.
    notebook_text.config(state="normal")
    notebook_text.delete("1.0", "end")
    level_info = "Topic: " + level["topic"] + "  |  Difficulty: " + level["difficulty"]
    notebook_text.insert("end", level_info + "\n", "info")
    notebook_text.insert("end", level["explanation"] + "\n\nExample:\n")
    notebook_text.insert("end", level["example"], "code")
    notebook_text.config(state="disabled")
