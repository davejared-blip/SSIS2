import tkinter as tk

from ui.theme import PALETTE

SELECT_EVENT = "<<ComboboxSelected>>"


class ThemedCombobox(tk.Frame):
    """Themed dropdown; avoids native Windows ttk popdown (cannot be styled)."""

    def __init__(self, parent, textvariable=None, values=None, width=20, state="readonly", **kwargs):
        kwargs.pop("state", None)
        super().__init__(parent, highlightthickness=0)
        self._values = list(values or [])
        self._state = state
        self._var = textvariable or tk.StringVar()
        self._popup = None
        self._outside_bind_id = None

        self._entry = tk.Entry(self, textvariable=self._var, width=width, relief="flat", bd=0)
        self._entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0), pady=4)

        self._arrow = tk.Label(self, text="\u25be", font=("Segoe UI", 11), width=2, cursor="hand2")
        self._arrow.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 2))

        self._arrow.bind("<Button-1>", self._on_click)
        self._entry.bind("<KeyPress-Down>", self._open_popup)
        self._entry.bind("<KeyPress-Up>", self._open_popup)
        self._entry.bind("<KeyPress-space>", self._open_popup)

        self.configure_state(state)
        if self._state == "readonly" and self._values and not self._var.get():
            self._var.set(self._values[0])
        self.apply_theme()

    def apply_theme(self):
        p = PALETTE
        self.configure(bg=p["panel"], highlightbackground=p["border"], highlightthickness=1)
        entry_state = self._entry.cget("state")
        self._entry.configure(
            bg=p["panel"],
            fg=p["text"],
            readonlybackground=p["panel"],
            disabledbackground=p["row_odd"],
            disabledforeground=p["muted"],
            insertbackground=p["text"],
            highlightthickness=0,
        )
        if entry_state != "disabled":
            self._entry.configure(state=entry_state)
        self._arrow.configure(
            bg=p["header"],
            fg=p["text"],
            activebackground=p["accent"],
            activeforeground=p["on_accent"],
        )

    def configure_state(self, state):
        self._state = state
        self._entry.unbind("<Button-1>")
        self._entry.unbind("<KeyRelease>")
        if state == "disabled":
            self._entry.configure(state="disabled")
            self._arrow.configure(cursor="arrow")
        elif state == "readonly":
            self._entry.configure(state="readonly")
            self._entry.bind("<Button-1>", self._on_click)
            self._arrow.configure(cursor="hand2")
        else:
            self._entry.configure(state="normal")
            self._entry.bind("<KeyRelease>", self._on_key_release)
            self._arrow.configure(cursor="hand2")

    def set_values(self, values):
        self._values = list(values)
        if self._state == "readonly" and self._values and self._var.get() not in self._values:
            self._var.set(self._values[0])

    def configure(self, cnf=None, **kwargs):
        if cnf:
            kwargs = {**cnf, **kwargs}
        if "values" in kwargs:
            self.set_values(kwargs.pop("values"))
        if "state" in kwargs:
            self.configure_state(kwargs.pop("state"))
        if "textvariable" in kwargs:
            self._var = kwargs.pop("textvariable")
            self._entry.configure(textvariable=self._var)
        if "width" in kwargs:
            self._entry.configure(width=kwargs.pop("width"))
        if kwargs:
            super().configure(**kwargs)

    config = configure

    def cget(self, key):
        if key == "values":
            return tuple(self._values)
        if key == "state":
            return self._state
        if key == "textvariable":
            return self._var
        return self._entry.cget(key)

    __getitem__ = cget

    def __setitem__(self, key, value):
        if key == "values":
            self.set_values(value)
        else:
            self.configure(**{key: value})

    def _filtered_values(self):
        query = self._var.get().strip().lower()
        if self._state != "normal" or not query:
            return self._values
        return [value for value in self._values if query in value.lower()]

    def _on_key_release(self, event):
        if self._state != "normal":
            return
        if event.keysym in ("Up", "Down", "Left", "Right", "Escape", "Tab", "Return", "Shift_L", "Shift_R"):
            return
        filtered = self._filtered_values()
        if filtered:
            self._open_popup(values=filtered)
        else:
            self._close_popup()

    def _on_click(self, _event):
        if self._state != "disabled":
            self._toggle_popup()

    def _toggle_popup(self):
        if self._popup and self._popup.winfo_exists():
            self._close_popup()
        else:
            self._open_popup()

    def _open_popup(self, _event=None, values=None):
        if self._state == "disabled":
            return "break" if _event else None

        display_values = list(values) if values is not None else self._filtered_values()
        if not display_values:
            return "break" if _event else None

        self._close_popup()
        p = PALETTE
        self._popup = tk.Toplevel(self)
        self._popup.wm_overrideredirect(True)
        self._popup.configure(bg=p["border"])

        shell = tk.Frame(self._popup, bg=p["border"], highlightthickness=1, highlightbackground=p["border"])
        shell.pack(fill=tk.BOTH, expand=True)

        height = min(len(display_values), 10)
        listbox = tk.Listbox(
            shell,
            height=height,
            width=max(self._entry.cget("width"), 8),
            font=("Segoe UI", 10),
            bg=p["panel"],
            fg=p["text"],
            selectbackground=p["accent"],
            selectforeground=p["on_accent"],
            activestyle="none",
            highlightthickness=0,
            relief="flat",
            bd=0,
        )
        listbox.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        for value in display_values:
            listbox.insert(tk.END, value)

        current = self._var.get()
        if current in display_values:
            index = display_values.index(current)
            listbox.selection_set(index)
            listbox.see(index)

        def on_pick(_event=None):
            selection = listbox.curselection()
            if selection:
                self._var.set(display_values[selection[0]])
                self.event_generate(SELECT_EVENT)
            self._close_popup()

        listbox.bind("<ButtonRelease-1>", on_pick)
        listbox.bind("<Return>", on_pick)
        self._popup.bind("<Escape>", lambda _e: self._close_popup())
        listbox.focus_set()

        self.update_idletasks()
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        self._popup.geometry(f"+{x}+{y}")

        root = self.winfo_toplevel()

        def on_outside_click(event):
            if not self._popup or not self._popup.winfo_exists():
                return
            widget = event.widget
            if self._contains_widget(widget, self) or self._contains_widget(widget, self._popup):
                return
            self._close_popup()

        self._outside_bind_id = root.bind("<Button-1>", on_outside_click, add="+")

    @staticmethod
    def _contains_widget(widget, ancestor):
        while widget:
            if widget == ancestor:
                return True
            widget = widget.master
        return False

    def _close_popup(self):
        if self._popup and self._popup.winfo_exists():
            self._popup.destroy()
        self._popup = None
        if self._outside_bind_id:
            try:
                self.winfo_toplevel().unbind("<Button-1>", self._outside_bind_id)
            except tk.TclError:
                pass
            self._outside_bind_id = None
