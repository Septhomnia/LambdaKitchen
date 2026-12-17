import tkinter as tk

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
CARD_NUMBER_FONT = ("Segoe UI", 18, "bold")
CARD_CAPTION_FONT = ("Consolas", 9)

OUTER_PADDING = 12
INNER_PADDING = 8

LEVEL_NAMES = [
    "Lambda Basics",
    "Map",
    "Filter",
    "Reduce",
    "Closures",
    "Debugging",
    "Final Challenge",
]
CURRENT_LEVEL = "Map"

# Static sample content for the Map level.
SAMPLE_ORDER = "â€œThree times everything, please!â€"
SAMPLE_INGREDIENTS = [2, 3, 4]
SAMPLE_EXPECTED_OUTPUT = "[6, 9, 12]"
CODE_TEMPLATE = (
    "result = list(map(\n"
    "    # Write your lambda here\n"
    ", ingredients))"
)
NOTEBOOK_TEXT = (
    "map(function, items) calls the function on every item, one by one. "
    "It returns a map object, so we wrap it in list() to see the results.\n\n"
    "Example: list(map(lambda x: x + 1, [1, 2])) gives [2, 3]."
)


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
        header, text="â˜… 0 / 21", font=STAR_FONT, fg=ACCENT_COLOR, bg=WOOD_COLOR
    )
    star_counter.grid(row=0, column=1, sticky="e")

    return header


def create_level_navigation(parent):
    navigation = tk.Frame(parent, bg=BACKGROUND_COLOR)

    for index, level_name in enumerate(LEVEL_NAMES):
        if level_name == CURRENT_LEVEL:
            background, foreground = ACCENT_COLOR, LIGHT_TEXT_COLOR
        else:
            background, foreground = WOOD_COLOR, TEXT_COLOR

        # Disabled until level switching is implemented.
        # disabledforeground keeps the text readable while disabled.
        level_button = tk.Button(
            navigation,
            text=level_name,
            font=BUTTON_FONT,
            bg=background,
            disabledforeground=foreground,
            relief="flat",
            pady=4,
            state="disabled",
        )
        level_button.grid(row=0, column=index, sticky="ew", padx=2)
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
    tk.Label(
        panel, text=SAMPLE_ORDER, font=QUOTE_FONT, fg=TEXT_COLOR, bg=PANEL_COLOR
    ).pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    return panel


def create_counter_panel(parent):
    panel = create_panel(parent, "Kitchen Counter")
    tk.Label(
        panel,
        text="ingredients = " + str(SAMPLE_INGREDIENTS),
        font=CODE_FONT,
        fg=TEXT_COLOR,
        bg=PANEL_COLOR,
    ).pack(anchor="w", padx=INNER_PADDING)

    card_row = tk.Frame(panel, bg=PANEL_COLOR)
    card_row.pack(anchor="w", padx=INNER_PADDING, pady=INNER_PADDING)

    # One wooden card per ingredient quantity (placeholders for images).
    for index, quantity in enumerate(SAMPLE_INGREDIENTS):
        card = tk.Frame(card_row, bg=WOOD_COLOR, padx=14, pady=4)
        card.pack(side="left", padx=(0, INNER_PADDING))
        tk.Label(
            card, text=str(quantity), font=CARD_NUMBER_FONT, fg=TEXT_COLOR, bg=WOOD_COLOR
        ).pack()
        tk.Label(
            card,
            text="ingredients[" + str(index) + "]",
            font=CARD_CAPTION_FONT,
            fg=TEXT_COLOR,
            bg=WOOD_COLOR,
        ).pack()

    return panel


def create_expected_output_panel(parent):
    panel = create_panel(parent, "Expected Output")
    tk.Label(
        panel, text=SAMPLE_EXPECTED_OUTPUT, font=CODE_FONT, fg=ACCENT_COLOR, bg=PANEL_COLOR
    ).pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    return panel


def create_notebook_panel(parent):
    panel = create_panel(parent, "Chef's Notebook")
    notebook_label = tk.Label(
        panel,
        text=NOTEBOOK_TEXT,
        font=BODY_FONT,
        fg=TEXT_COLOR,
        bg=PANEL_COLOR,
        justify="left",
        anchor="nw",
    )
    notebook_label.pack(fill="both", expand=True, padx=INNER_PADDING, pady=(0, INNER_PADDING))

    # Re-wrap the text whenever the panel changes width.
    panel.bind(
        "<Configure>",
        lambda event: notebook_label.config(wraplength=event.width - 4 * INNER_PADDING),
    )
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
        height=6,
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
    code_editor.insert("1.0", CODE_TEMPLATE)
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
    tk.Label(
        panel,
        text="Run your code to see each step here.",
        font=BODY_FONT,
        fg=MUTED_TEXT_COLOR,
        bg=PANEL_COLOR,
    ).pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    return panel


def create_feedback_panel(parent):
    panel = create_panel(parent, "Feedback")
    tk.Label(
        panel,
        text="Feedback will appear here after you submit.",
        font=BODY_FONT,
        fg=MUTED_TEXT_COLOR,
        bg=PANEL_COLOR,
    ).pack(anchor="w", padx=INNER_PADDING, pady=(0, INNER_PADDING))
    return panel
