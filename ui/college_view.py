import re
import tkinter as tk
from tkinter import ttk, messagebox
import agent
from ui.theme import configure_tree_rows
from ui.themed_combobox import ThemedCombobox


class CollegeView:
    SORT_FIELDS = {
        "Code": "code",
        "Name": "name"
    }
    CODE_PATTERN = re.compile(r"^[A-Z]+$")

    def __init__(self, parent):
        self.frame = tk.Frame(parent)
        self.page = 1
        self.page_size = 20
        self.total_pages = 1
        self.sort_dir = "asc"
        self.selected_code = None
        self.form_mode = None

        controls = tk.Frame(self.frame)
        controls.pack(fill="x", padx=10, pady=8)

        self.search_var = tk.StringVar()
        tk.Label(controls, text="Search:").pack(side="left")
        tk.Entry(controls, textvariable=self.search_var, width=28).pack(side="left", padx=(4, 8))
        tk.Button(controls, text="Search", command=self.search).pack(side="left")

        tk.Label(controls, text="Sort by:").pack(side="left", padx=(16, 4))
        self.sort_var = tk.StringVar(value="Code")
        self.sort_combo = ThemedCombobox(
            controls,
            textvariable=self.sort_var,
            values=list(self.SORT_FIELDS.keys()),
            width=12,
            state="readonly"
        )
        self.sort_combo.pack(side="left")
        tk.Button(controls, text="Toggle Dir", command=self.toggle_sort).pack(side="left", padx=4)

        action_frame = tk.Frame(self.frame)
        action_frame.pack(fill="x", padx=10, pady=(0, 8))
        tk.Button(action_frame, text="Add College", command=self.start_add_college).grid(row=0, column=0, sticky="w", padx=(0, 4), pady=2)
        tk.Button(action_frame, text="Edit Selected", command=self.start_edit_college).grid(row=0, column=1, sticky="w", padx=4, pady=2)
        tk.Button(action_frame, text="Delete Selected", command=self.delete_college).grid(row=0, column=2, sticky="w", padx=4, pady=2)

        self.form_frame = tk.LabelFrame(self.frame, text="College Details")

        self.code_var = tk.StringVar()
        self.name_var = tk.StringVar()

        tk.Label(self.form_frame, text="Code").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        self.code_entry = tk.Entry(self.form_frame, textvariable=self.code_var, width=18)
        self.code_entry.grid(row=0, column=1, padx=4, pady=4)

        tk.Label(self.form_frame, text="Name").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        tk.Entry(self.form_frame, textvariable=self.name_var, width=40).grid(row=0, column=3, padx=4, pady=4)

        button_frame = tk.Frame(self.form_frame)
        button_frame.grid(row=1, column=0, columnspan=4, pady=8)
        self.save_button = tk.Button(button_frame, text="Save", command=self.save_college)
        self.save_button.pack(side="left", padx=4)
        tk.Button(button_frame, text="Cancel", command=self.hide_form).pack(side="left", padx=4)

        self.tree_frame = tk.Frame(self.frame)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=8)

        self.tree = ttk.Treeview(
            self.tree_frame,
            columns=("Code", "Name"),
            show="headings",
            selectmode="browse"
        )
        for col in ("Code", "Name"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=180 if col == "Code" else 380, anchor="center")
        configure_tree_rows(self.tree)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        y_scroll = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.pack(fill="both", expand=True, side="left")
        y_scroll.pack(fill="y", side="right")
        x_scroll.pack(fill="x", side="bottom")

        page_frame = tk.Frame(self.frame)
        page_frame.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(page_frame, text="Previous", command=self.previous_page).pack(side="left")
        tk.Button(page_frame, text="Next", command=self.next_page).pack(side="left", padx=4)
        self.page_label = tk.Label(page_frame, text="Page 1")
        self.page_label.pack(side="left", padx=10)

        self.load_data()

    def on_show(self):
        self.load_data()

    def search(self):
        self.page = 1
        self.load_data()

    def toggle_sort(self):
        self.sort_dir = "desc" if self.sort_dir == "asc" else "asc"
        self.load_data()

    def load_data(self):
        query = {
            "search": self.search_var.get(),
            "sort_by": self.SORT_FIELDS.get(self.sort_var.get(), "code"),
            "sort_dir": self.sort_dir,
            "page": self.page,
            "page_size": self.page_size
        }
        result = agent.list_colleges(query)
        rows = result["rows"]
        total = result["total"]
        pages = max(1, (total + self.page_size - 1) // self.page_size)
        if self.page > pages:
            self.page = pages
            self.load_data()
            return
        self.total_pages = pages

        for row in self.tree.get_children():
            self.tree.delete(row)

        for index, college in enumerate(rows):
            self.tree.insert(
                "",
                "end",
                tags=("even" if index % 2 == 0 else "odd",),
                values=(college["code"], college["name"])
            )

        self.page_label.config(text=f"Page {self.page} of {pages} ({total})")

    def on_row_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], "values")
        self.selected_code = values[0]

        if self.form_mode == "edit":
            self.fill_form_from_selection(selection[0])

    def show_form(self, mode):
        self.form_mode = mode
        title = "Add College" if mode == "add" else "Edit College"
        self.form_frame.config(text=title)
        self.save_button.config(text="Add College" if mode == "add" else "Save Changes")
        self.form_frame.pack(fill="x", padx=10, pady=(0, 8), before=self.tree_frame)

    def hide_form(self):
        self.form_frame.pack_forget()
        self.form_mode = None
        self.clear_form()

    def start_add_college(self):
        self.clear_form()
        self.show_form("add")

    def start_edit_college(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Edit", "Please select a college to edit.")
            return

        self.fill_form_from_selection(selection[0])
        self.show_form("edit")

    def fill_form_from_selection(self, item_id):
        values = self.tree.item(item_id, "values")
        self.selected_code = values[0]
        self.code_var.set(values[0])
        self.name_var.set(values[1])
        self.code_entry.config(state="normal")

    def clear_form(self):
        self.selected_code = None
        self.code_var.set("")
        self.name_var.set("")
        self.code_entry.config(state="normal")

    def save_college(self):
        data = {
            "code": self.code_var.get().strip(),
            "name": self.name_var.get().strip()
        }
        if not data["code"] or not data["name"]:
            messagebox.showwarning("Validation", "Code and name are required.")
            return
        if self.form_mode not in ("add", "edit"):
            messagebox.showwarning("College Form", "Choose Add College or Edit Selected first.")
            return
        if not self.CODE_PATTERN.match(data["code"]):
            messagebox.showwarning("Validation", "College code must contain uppercase letters only.")
            return

        try:
            if self.form_mode == "add" and agent.get_college(data["code"]):
                messagebox.showwarning("Validation", "A college with this code already exists.")
                return
            if self.form_mode == "edit" and not self.selected_code:
                messagebox.showwarning("Edit", "Please select a college to edit.")
                return
            if self.form_mode == "edit" and data["code"] != self.selected_code and agent.get_college(data["code"]):
                messagebox.showwarning("Validation", "A college with this code already exists.")
                return

            original_code = self.selected_code if self.form_mode == "edit" else None
            agent.save_college(data, original_code)
            messagebox.showinfo("Saved", "College saved successfully.")
            self.hide_form()
            self.load_data()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete_college(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Delete", "Please select a college to delete.")
            return

        college_code = self.tree.item(selection[0], "values")[0]
        if messagebox.askyesno("Confirm", f"Delete college {college_code}?"):
            try:
                agent.delete_college(college_code)
                messagebox.showinfo("Deleted", "College deleted successfully.")
                self.clear_form()
                self.load_data()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

    def previous_page(self):
        if self.page > 1:
            self.page -= 1
            self.load_data()

    def next_page(self):
        if self.page < self.total_pages:
            self.page += 1
            self.load_data()
