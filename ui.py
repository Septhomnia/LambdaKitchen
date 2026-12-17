import tkinter as tk

BACKGROUND_COLOR = "#F7F3EA"  # cream
TITLE_COLOR = "#5C4033"  # warm wooden brown
SUBTITLE_COLOR = "#7A9A7E"  # sage green


def create_main_window(root):
    root.title("Lambda Kitchen")
    root.geometry("1200x800")
    root.minsize(900, 650)
    root.resizable(True, True)
    root.configure(bg=BACKGROUND_COLOR)

    # The main frame fills the whole window and will hold all later panels.
    main_frame = tk.Frame(root, bg=BACKGROUND_COLOR)
    main_frame.pack(fill="both", expand=True)

    title_label = tk.Label(
        main_frame,
        text="Lambda Kitchen",
        font=("Segoe UI", 36, "bold"),
        fg=TITLE_COLOR,
        bg=BACKGROUND_COLOR,
    )
    title_label.pack(pady=(40, 5))

    subtitle_label = tk.Label(
        main_frame,
        text="Learn Functional Programming Through Cooking",
        font=("Segoe UI", 16),
        fg=SUBTITLE_COLOR,
        bg=BACKGROUND_COLOR,
    )
    subtitle_label.pack()
