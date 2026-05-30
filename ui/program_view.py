import re
import tkinter as tk
from tkinter import ttk, messagebox
import agent
from ui.theme import configure_tree_rows
from ui.themed_combobox import ThemedCombobox


class ProgramView:
    SORT_FIELDS = {
        "Code": "code",
        "Name": "name",
        "College": "college"
    }
    CODE_PATTERN = re.compile(r"^[A-Z]+$")

    def __init__(self, parent):
        self.frame = tk.Frame(parent)
        self.program_tabs = ttk.Notebook(self.frame)
        self.program_tabs.pack(fill="both", expand=True)
        self.all_programs_tab = tk.Frame(self.program_tabs)
        self.by_college_tab = tk.Frame(self.program_tabs)
        self.program_tabs.add(self.all_programs_tab, text="All Programs")
        self.program_tabs.add(self.by_college_tab, text="Programs by College")

        self.page = 1
        self.page_size = 20
        self.total_pages = 1
        self.sort_dir = "asc"
        self.selected_code = None
        self.selected_college_code = None
        self.form_mode = None

        controls = tk.Frame(self.all_programs_tab)
        controls.pack(fill="x", padx=10, pady=8)

        self.search_var = tk.StringVar()
        tk.Label(controls, text="Search:").grid(row=0, column=0, sticky="w", padx=(0, 4), pady=2)
        tk.Entry(controls, textvariable=self.search_var, width=24).grid(row=0, column=1, sticky="w", padx=(0, 8), pady=2)
        tk.Button(controls, text="Search", command=self.search).grid(row=0, column=2, sticky="w", padx=(0, 4), pady=2)
        tk.Button(controls, text="Refresh", command=self.refresh).grid(row=0, column=3, sticky="w", pady=2)

        tk.Label(controls, text="Sort by:").grid(row=1, column=0, sticky="w", padx=(0, 4), pady=2)
        self.sort_var = tk.StringVar(value="Code")
        self.sort_combo = ThemedCombobox(
            controls,
            textvariable=self.sort_var,
            values=list(self.SORT_FIELDS.keys()),
            width=12,
            state="readonly"
        )
        self.sort_combo.grid(row=1, column=1, sticky="w", pady=2)
        tk.Button(controls, text="Toggle Dir", command=self.toggle_sort).grid(row=1, column=2, sticky="w", padx=(0, 4), pady=2)

        tk.Label(controls, text="Rows/page:").grid(row=1, column=3, sticky="e", padx=(0, 4), pady=2)
        self.page_size_var = tk.StringVar(value=str(self.page_size))
        self.page_size_combo = ThemedCombobox(
            controls,
            textvariable=self.page_size_var,
            values=["20", "50", "100"],
            width=5,
            state="readonly"
        )
        self.page_size_combo.grid(row=1, column=4, sticky="w", pady=2)
        self.page_size_combo.bind("<<ComboboxSelected>>", self.change_page_size)

        action_frame = tk.Frame(self.all_programs_tab)
        action_frame.pack(fill="x", padx=10, pady=(0, 8))
        tk.Button(action_frame, text="Add Program", command=self.start_add_program).grid(row=0, column=0, sticky="w", padx=(0, 4), pady=2)
        tk.Button(action_frame, text="Edit Selected", command=self.start_edit_program).grid(row=0, column=1, sticky="w", padx=4, pady=2)
        tk.Button(action_frame, text="Delete Selected", command=self.delete_program).grid(row=0, column=2, sticky="w", padx=4, pady=2)

        self.form_frame = tk.LabelFrame(self.all_programs_tab, text="Program Details")

        self.code_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.college_var = tk.StringVar()

        self.form_frame.columnconfigure(1, weight=1)
        self.form_frame.columnconfigure(3, weight=1)

        tk.Label(self.form_frame, text="Code").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        self.code_entry = tk.Entry(self.form_frame, textvariable=self.code_var, width=18)
        self.code_entry.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Name").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        tk.Entry(self.form_frame, textvariable=self.name_var, width=28).grid(row=0, column=3, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="College").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        self.college_combo = ThemedCombobox(self.form_frame, textvariable=self.college_var, width=10, state="readonly")
        self.college_combo.grid(row=1, column=1, padx=4, pady=4, sticky="ew")

        button_frame = tk.Frame(self.form_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=8)
        self.save_button = tk.Button(button_frame, text="Save", command=self.save_program)
        self.save_button.pack(side="left", padx=4)
        tk.Button(button_frame, text="Cancel", command=self.hide_form).pack(side="left", padx=4)

        self.tree_frame = tk.Frame(self.all_programs_tab)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=8)
        self.tree_frame.rowconfigure(0, weight=1)
        self.tree_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self.tree_frame,
            columns=("Code", "Name", "College"),
            show="headings",
            selectmode="browse"
        )
        self.tree.heading("Code", text="Code")
        self.tree.heading("Name", text="Name")
        self.tree.heading("College", text="College")
        self.tree.column("Code", width=110, minwidth=80, anchor="center", stretch=False)
        self.tree.column("Name", width=520, minwidth=260, anchor="w", stretch=False)
        self.tree.column("College", width=120, minwidth=90, anchor="center", stretch=False)
        configure_tree_rows(self.tree)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        y_scroll = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        page_frame = tk.Frame(self.all_programs_tab)
        page_frame.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(page_frame, text="Previous", command=self.previous_page).pack(side="left")
        tk.Button(page_frame, text="Next", command=self.next_page).pack(side="left", padx=4)
        self.page_label = tk.Label(page_frame, text="Page 1")
        self.page_label.pack(side="left", padx=10)

        self.build_college_browser()
        self.refresh_college_options()
        self.load_data()
        self.load_college_browser()

    def on_show(self):
        self.refresh_college_options()
        self.load_data()
        self.load_college_browser()

    def refresh_college_options(self):
        colleges = agent.list_college_options()
        self.college_combo["values"] = [college["code"] for college in colleges]

    def build_college_browser(self):
        self.by_college_tab.rowconfigure(0, weight=1)
        self.by_college_tab.columnconfigure(0, weight=1)

        browser = tk.Frame(self.by_college_tab)
        browser.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        browser.rowconfigure(0, weight=1)
        browser.columnconfigure(0, weight=1, minsize=180)
        browser.columnconfigure(1, weight=2, minsize=260)

        college_frame = tk.LabelFrame(browser, text="Colleges")
        program_frame = tk.LabelFrame(browser, text="Programs in Selected College")
        college_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        program_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        college_frame.rowconfigure(0, weight=1)
        college_frame.columnconfigure(0, weight=1)
        program_frame.rowconfigure(1, weight=1)
        program_frame.columnconfigure(0, weight=1)

        self.college_browser_tree = ttk.Treeview(
            college_frame,
            columns=("Code", "Name"),
            show="headings",
            selectmode="browse"
        )
        self.college_browser_tree.heading("Code", text="Code")
        self.college_browser_tree.heading("Name", text="College")
        self.college_browser_tree.column("Code", width=80, minwidth=60, anchor="center", stretch=False)
        self.college_browser_tree.column("Name", width=300, minwidth=180, anchor="w", stretch=False)
        self.college_browser_tree.bind("<<TreeviewSelect>>", self.on_college_select)
        self.college_browser_tree.bind("<Enter>", lambda event: self.college_browser_tree.focus_set())

        college_scroll = ttk.Scrollbar(college_frame, orient="vertical", command=self.college_browser_tree.yview)
        college_x_scroll = ttk.Scrollbar(college_frame, orient="horizontal", command=self.college_browser_tree.xview)
        self.college_browser_tree.configure(yscrollcommand=college_scroll.set, xscrollcommand=college_x_scroll.set)
        self.college_browser_tree.grid(row=0, column=0, sticky="nsew", padx=(8, 0), pady=8)
        college_scroll.grid(row=0, column=1, sticky="ns", pady=8)
        college_x_scroll.grid(row=1, column=0, sticky="ew", padx=(8, 0))

        self.college_program_label = tk.StringVar(value="Select a college to view its programs.")
        self.college_program_heading = tk.Label(
            program_frame,
            textvariable=self.college_program_label,
            font=(None, 10, "bold"),
            anchor="w",
            justify="left"
        )
        self.college_program_heading.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=(8, 0))
        program_frame.bind(
            "<Configure>",
            lambda event: self.college_program_heading.config(wraplength=max(event.width - 24, 120))
        )

        self.college_program_tree = ttk.Treeview(
            program_frame,
            columns=("Code", "Name"),
            show="headings"
        )
        self.college_program_tree.heading("Code", text="Code")
        self.college_program_tree.heading("Name", text="Program")
        self.college_program_tree.column("Code", width=100, minwidth=70, anchor="center", stretch=False)
        self.college_program_tree.column("Name", width=560, minwidth=260, anchor="w", stretch=False)
        configure_tree_rows(self.college_program_tree)
        self.college_program_tree.bind("<Enter>", lambda event: self.college_program_tree.focus_set())
        self.college_program_tree.bind("<<TreeviewSelect>>", self.on_college_program_select)

        program_scroll = ttk.Scrollbar(program_frame, orient="vertical", command=self.college_program_tree.yview)
        program_x_scroll = ttk.Scrollbar(program_frame, orient="horizontal", command=self.college_program_tree.xview)
        self.college_program_tree.configure(yscrollcommand=program_scroll.set, xscrollcommand=program_x_scroll.set)
        self.college_program_tree.grid(row=1, column=0, sticky="nsew", padx=(8, 0), pady=8)
        program_scroll.grid(row=1, column=1, sticky="ns", pady=8)
        program_x_scroll.grid(row=2, column=0, sticky="ew", padx=(8, 0))

        college_action_frame = tk.Frame(program_frame)
        college_action_frame.grid(row=3, column=0, columnspan=2, sticky="w", padx=8, pady=(0, 8))
        tk.Button(college_action_frame, text="Add Program", command=self.start_add_program_for_college).grid(row=0, column=0, sticky="w", padx=(0, 4))
        tk.Button(college_action_frame, text="Edit Selected", command=self.start_edit_college_program).grid(row=0, column=1, sticky="w", padx=4)
        tk.Button(college_action_frame, text="Delete Selected", command=self.delete_college_program).grid(row=0, column=2, sticky="w", padx=4)

    def load_college_browser(self):
        colleges = agent.list_college_options()
        for item in self.college_browser_tree.get_children():
            self.college_browser_tree.delete(item)

        for college in colleges:
            self.college_browser_tree.insert("", "end", values=(college["code"], college["name"]))

        selection = self.college_browser_tree.selection()
        if selection:
            self.on_college_select(None)
        else:
            self.clear_college_programs()

    def clear_college_programs(self):
        self.college_program_label.set("Select a college to view its programs.")
        for item in self.college_program_tree.get_children():
            self.college_program_tree.delete(item)

    def on_college_select(self, event):
        selection = self.college_browser_tree.selection()
        if not selection:
            self.clear_college_programs()
            return

        values = self.college_browser_tree.item(selection[0], "values")
        college_code = values[0]
        college_name = values[1]
        self.selected_college_code = college_code
        result = agent.list_programs({
            "college": college_code,
            "sort_by": "code",
            "sort_dir": "asc",
            "page": 1,
            "page_size": 500
        })

        self.college_program_label.set(f"{college_code} - {college_name} ({result['total']} programs)")
        for item in self.college_program_tree.get_children():
            self.college_program_tree.delete(item)

        for index, program in enumerate(result["rows"]):
            self.college_program_tree.insert(
                "",
                "end",
                tags=("even" if index % 2 == 0 else "odd",),
                values=(program["code"], program["display_name"])
            )

    def on_college_program_select(self, event):
        selection = self.college_program_tree.selection()
        if selection:
            self.selected_code = self.college_program_tree.item(selection[0], "values")[0]

    def search(self):
        self.page = 1
        self.load_data()

    def refresh(self):
        self.refresh_college_options()
        self.load_data()
        self.load_college_browser()

    def toggle_sort(self):
        self.sort_dir = "desc" if self.sort_dir == "asc" else "asc"
        self.load_data()

    def change_page_size(self, event=None):
        self.page_size = int(self.page_size_var.get())
        self.page = 1
        self.load_data()

    def show_form(self, mode):
        self.form_mode = mode
        title = "Add Program" if mode == "add" else "Edit Program"
        self.form_frame.config(text=title)
        self.save_button.config(text="Add Program" if mode == "add" else "Save Changes")
        self.form_frame.pack(fill="x", padx=10, pady=(0, 8), before=self.tree_frame)

    def hide_form(self):
        self.form_frame.pack_forget()
        self.form_mode = None
        self.clear_form()

    def start_add_program(self):
        self.clear_form()
        self.code_entry.config(state="normal")
        self.show_form("add")

    def start_add_program_for_college(self):
        if not self.selected_college_code:
            messagebox.showwarning("Add", "Please select a college first.")
            return

        self.program_tabs.select(self.all_programs_tab)
        self.clear_form()
        self.college_var.set(self.selected_college_code)
        self.code_entry.config(state="normal")
        self.show_form("add")

    def start_edit_program(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Edit", "Please select a program to edit.")
            return

        self.fill_form_from_selection(selection[0])
        self.code_entry.config(state="normal")
        self.show_form("edit")

    def start_edit_college_program(self):
        selection = self.college_program_tree.selection()
        if not selection:
            messagebox.showwarning("Edit", "Please select a program to edit.")
            return

        values = self.college_program_tree.item(selection[0], "values")
        program = agent.get_program(values[0])
        if not program:
            messagebox.showerror("Error", "Selected program no longer exists.")
            self.load_college_browser()
            return

        self.program_tabs.select(self.all_programs_tab)
        self.selected_code = program["code"]
        self.code_var.set(program["code"])
        self.name_var.set(program["name"])
        self.college_var.set(program["college"])
        self.code_entry.config(state="normal")
        self.show_form("edit")

    def load_data(self):
        query = {
            "search": self.search_var.get(),
            "sort_by": self.SORT_FIELDS.get(self.sort_var.get(), "code"),
            "sort_dir": self.sort_dir,
            "page": self.page,
            "page_size": self.page_size
        }
        result = agent.list_programs(query)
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

        for index, program in enumerate(rows):
            self.tree.insert(
                "",
                "end",
                tags=("even" if index % 2 == 0 else "odd",),
                values=(
                    program["code"],
                    program["display_name"],
                    program.get("college_code", "")
                )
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

    def fill_form_from_selection(self, item_id):
        values = self.tree.item(item_id, "values")
        program = agent.get_program(values[0])
        if not program:
            return

        self.selected_code = program["code"]
        self.code_var.set(program["code"])
        self.name_var.set(program["name"])
        self.college_var.set(program["college"])
        self.code_entry.config(state="normal")

    def clear_form(self):
        self.selected_code = None
        self.code_var.set("")
        self.name_var.set("")
        self.college_var.set("")
        self.code_entry.config(state="normal")

    def save_program(self):
        data = {
            "code": self.code_var.get().strip(),
            "name": self.name_var.get().strip(),
            "college": self.college_var.get().strip()
        }
        if not data["code"] or not data["name"] or not data["college"]:
            messagebox.showwarning("Validation", "Code, name, and college are required.")
            return
        if self.form_mode not in ("add", "edit"):
            messagebox.showwarning("Program Form", "Choose Add Program or Edit Selected first.")
            return
        if not self.CODE_PATTERN.match(data["code"]):
            messagebox.showwarning("Validation", "Program code must contain uppercase letters only.")
            return
        if not any(char.isalpha() for char in data["name"]):
            messagebox.showwarning("Validation", "Program name must contain letters.")
            return

        try:
            if self.form_mode == "add" and agent.get_program(data["code"]):
                messagebox.showwarning("Validation", "A program with this code already exists. Use Edit Selected to update an existing program.")
                return
            if self.form_mode == "edit" and not self.selected_code:
                messagebox.showwarning("Edit", "Please select a program to edit.")
                return
            if self.form_mode == "edit" and data["code"] != self.selected_code and agent.get_program(data["code"]):
                messagebox.showwarning("Validation", "A program with this code already exists.")
                return

            original_code = self.selected_code if self.form_mode == "edit" else None
            agent.save_program(data, original_code)
            messagebox.showinfo("Saved", "Program saved successfully.")
            self.hide_form()
            self.refresh_college_options()
            self.load_data()
            self.load_college_browser()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete_program(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Delete", "Please select a program to delete.")
            return

        program_code = self.tree.item(selection[0], "values")[0]
        if messagebox.askyesno("Confirm", f"Delete program {program_code}?"):
            try:
                agent.delete_program(program_code)
                messagebox.showinfo("Deleted", "Program deleted successfully.")
                self.hide_form()
                self.load_data()
            except Exception as exc:
                messagebox.showerror("Error", str(exc))

    def delete_college_program(self):
        selection = self.college_program_tree.selection()
        if not selection:
            messagebox.showwarning("Delete", "Please select a program to delete.")
            return

        program_code = self.college_program_tree.item(selection[0], "values")[0]
        if messagebox.askyesno("Confirm", f"Delete program {program_code}?"):
            try:
                agent.delete_program(program_code)
                messagebox.showinfo("Deleted", "Program deleted successfully.")
                self.hide_form()
                self.load_data()
                self.load_college_browser()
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
