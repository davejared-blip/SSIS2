LIGHT_PALETTE = {
    "bg": "#f4f6f9",
    "panel": "#ffffff",
    "header": "#e8edf3",
    "accent": "#4a7ab8",
    "accent_hover": "#3d689c",
    "gold": "#b8860b",
    "teal": "#3d8f7a",
    "text": "#1a2332",
    "muted": "#5c6778",
    "border": "#d0d7e2",
    "row_even": "#ffffff",
    "row_odd": "#f0f3f8",
    "tab_inactive": "#e8edf3",
    "tab_active": "#ffffff",
    "danger": "#c45c5c",
    "danger_hover": "#a84a4a",
    "success": "#3d8f7a",
    "on_accent": "#ffffff",
}

DARK_PALETTE = {
    "bg": "#0f1218",
    "panel": "#171b24",
    "header": "#1f2530",
    "accent": "#7ba3d4",
    "accent_hover": "#94b8e0",
    "gold": "#c4a35a",
    "teal": "#5eb89a",
    "text": "#e8ecf1",
    "muted": "#8b95a8",
    "border": "#2a3140",
    "row_even": "#141820",
    "row_odd": "#1a1f2a",
    "tab_inactive": "#141820",
    "tab_active": "#1f2530",
    "danger": "#d4736e",
    "danger_hover": "#e88a85",
    "success": "#5eb89a",
    "on_accent": "#0f1218",
}

PALETTE = DARK_PALETTE.copy()


def set_palette(mode):
    global PALETTE
    PALETTE = DARK_PALETTE.copy() if mode == "dark" else LIGHT_PALETTE.copy()


def configure_tree_rows(tree):
    tree.tag_configure("even", background=PALETTE["row_even"], foreground=PALETTE["text"])
    tree.tag_configure("odd", background=PALETTE["row_odd"], foreground=PALETTE["text"])


def configure_ttk_styles(style):
    p = PALETTE
    bg, panel, accent, text, muted, border = p["bg"], p["panel"], p["accent"], p["text"], p["muted"], p["border"]
    on_accent = p["on_accent"]

    style.configure(".", font=("Segoe UI", 10), background=bg, foreground=text)
    style.configure("TNotebook", background=bg, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        padding=(24, 12),
        background=p["tab_inactive"],
        foreground=muted,
        borderwidth=0,
        font=("Segoe UI", 11, "bold"),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", p["tab_active"]), ("active", p["header"])],
        foreground=[("selected", accent), ("active", text)],
    )
    style.configure(
        "Treeview",
        rowheight=32,
        fieldbackground=panel,
        background=panel,
        foreground=text,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 10, "bold"),
        padding=(10, 9),
        background=p["header"],
        foreground=text,
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", accent)],
        foreground=[("selected", on_accent)],
    )
    style.map(
        "Treeview.Heading",
        background=[
            ("active", accent),
            ("pressed", p["accent_hover"]),
        ],
        foreground=[
            ("active", on_accent),
            ("pressed", on_accent),
        ],
        relief=[("active", "flat"), ("pressed", "flat")],
    )
    style.configure(
        "TCombobox",
        padding=(6, 4),
        fieldbackground=panel,
        background=panel,
        foreground=text,
        arrowcolor=muted,
        bordercolor=border,
        lightcolor=panel,
        darkcolor=panel,
        troughcolor=panel,
        insertcolor=text,
    )
    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", panel),
            ("disabled", p["row_odd"]),
            ("!disabled", panel),
        ],
        background=[("readonly", panel), ("active", p["header"])],
        foreground=[("readonly", text), ("disabled", muted)],
        arrowcolor=[("readonly", muted), ("active", text)],
        selectbackground=[("readonly", accent)],
        selectforeground=[("readonly", on_accent)],
    )
    style.configure("TScrollbar", background=border, troughcolor=bg, bordercolor=bg, arrowcolor=muted)
    style.map("TScrollbar", background=[("active", muted)])


