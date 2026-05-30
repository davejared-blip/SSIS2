import tkinter as tk
from tkinter import ttk
from ui.dashboard_view import DashboardView
from ui.student_view import StudentView
from ui.program_view import ProgramView
from ui.college_view import CollegeView
from ui.theme import PALETTE, configure_tree_rows, configure_ttk_styles, set_palette
from ui.themed_combobox import ThemedCombobox


def configure_style(root, mode="light"):
    set_palette(mode)
    bg = PALETTE["bg"]
    panel = PALETTE["panel"]
    accent = PALETTE["accent"]
    accent_hover = PALETTE["accent_hover"]
    text = PALETTE["text"]
    muted = PALETTE["muted"]
    border = PALETTE["border"]

    root.configure(bg=bg)
    root.option_add("*Font", "{Segoe UI} 10")
    root.option_add("*Foreground", text)
    root.option_add("*Label.Background", bg)
    root.option_add("*Frame.Background", bg)
    root.option_add("*Labelframe.Background", panel)
    root.option_add("*Labelframe.Foreground", muted)
    root.option_add("*Entry.Background", panel)
    root.option_add("*Entry.Relief", "solid")
    root.option_add("*Entry.BorderWidth", 1)
    root.option_add("*Button.Font", "{Segoe UI} 10")
    root.option_add("*Button.Relief", "flat")
    root.option_add("*Button.BorderWidth", 0)
    root.option_add("*Button.Padx", 10)
    root.option_add("*Button.Pady", 5)
    root.option_add("*Button.Background", accent)
    on_accent = PALETTE["on_accent"]
    root.option_add("*Button.Foreground", on_accent)
    root.option_add("*Button.ActiveBackground", accent_hover)
    root.option_add("*Button.ActiveForeground", on_accent)

    style = ttk.Style(root)
    style.theme_use("clam")
    configure_ttk_styles(style)


def polish_widgets(widget):
    for child in widget.winfo_children():
        cls = child.winfo_class()
        if cls in {"Frame", "Labelframe"}:
            is_panel = cls == "Labelframe" or str(child.cget("highlightthickness")) != "0"
            child.configure(bg=PALETTE["panel"] if is_panel else PALETTE["bg"])
            if cls == "Labelframe":
                child.configure(
                    fg=PALETTE["muted"],
                    bd=1,
                    relief="solid",
                    highlightbackground=PALETTE["border"],
                    highlightcolor=PALETTE["border"],
                    padx=8,
                    pady=8,
                )
        elif cls == "Label":
            child.configure(bg=child.master.cget("bg"), fg=PALETTE["text"])
        elif cls == "Button":
            is_danger = "delete" in child.cget("text").lower()
            bg = PALETTE["danger"] if is_danger else PALETTE["accent"]
            hover = PALETTE["danger_hover"] if is_danger else PALETTE["accent_hover"]
            child.configure(
                bg=bg,
                fg=PALETTE["on_accent"],
                activebackground=hover,
                activeforeground=PALETTE["on_accent"],
                relief="flat",
                bd=0,
                padx=12,
                pady=6,
                cursor="hand2",
                highlightthickness=0,
            )
            child.bind("<Enter>", lambda event, color=hover: event.widget.configure(bg=color))
            child.bind("<Leave>", lambda event, color=bg: event.widget.configure(bg=color))
        elif cls == "Treeview":
            configure_tree_rows(child)
        elif cls == "Entry":
            child.configure(
                bg=PALETTE["panel"],
                fg=PALETTE["text"],
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightbackground=PALETTE["border"],
                highlightcolor=PALETTE["accent"],
                insertbackground=PALETTE["text"],
            )
        elif isinstance(child, ThemedCombobox):
            child.apply_theme()
        polish_widgets(child)


def apply_theme(root, mode):
    configure_style(root, mode)
    polish_widgets(root)
    root.theme_mode = mode
    if hasattr(root, "theme_button"):
        root.theme_button.configure(text="Light Mode" if mode == "dark" else "Dark Mode")


def ensure_db_schema():
    from db.connection import get_db
    from db.init_db import migrate_student_status

    conn = get_db()
    cursor = conn.cursor()
    try:
        migrate_student_status(cursor)
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def run_app():
    ensure_db_schema()
    root = tk.Tk()
    root.title("Student Management System")
    root.geometry("1100x740")
    configure_style(root, "dark")
    root.theme_mode = "dark"
    root.toggle_theme = lambda: apply_theme(root, "dark" if root.theme_mode == "light" else "light")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    dashboard_tab = DashboardView(notebook)
    student_tab = StudentView(notebook)
    program_tab = ProgramView(notebook)
    college_tab = CollegeView(notebook)
    polish_widgets(root)

    notebook.add(dashboard_tab.frame, text="Dashboard")
    notebook.add(student_tab.frame, text="Students")
    notebook.add(program_tab.frame, text="Programs")
    notebook.add(college_tab.frame, text="Colleges")

    def on_tab_changed(event):
        selected = event.widget.nametowidget(event.widget.select())
        if selected == dashboard_tab.frame and hasattr(dashboard_tab, "on_show"):
            dashboard_tab.on_show()
        elif selected == student_tab.frame and hasattr(student_tab, "on_show"):
            student_tab.on_show()
        elif selected == program_tab.frame and hasattr(program_tab, "on_show"):
            program_tab.on_show()
        elif selected == college_tab.frame and hasattr(college_tab, "on_show"):
            college_tab.on_show()

    notebook.bind("<<NotebookTabChanged>>", on_tab_changed)

    root.mainloop()
