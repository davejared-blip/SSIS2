import re
import tkinter as tk
from tkinter import ttk, messagebox
import agent
from models.student_model import resolve_status_and_year
from ui.theme import configure_tree_rows
from ui.themed_combobox import ThemedCombobox


class StudentView:
    SORT_FIELDS = {
        "ID": "id",
        "First Name": "firstname",
        "Last Name": "lastname",
        "Program": "course"
    }
    ID_PATTERN = re.compile(r"^\d{4}-\d{4}$")
    NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'-]*$")
    STATUS_CHOICES = ["Regular", "Irregular"]

    def __init__(self, parent):
        self.frame = tk.Frame(parent)
        self.page = 1
        self.page_size = 50
        self.total_pages = 1
        self.sort_dir = "asc"
        self.selected_id = None
        self.form_mode = None
        self.advanced_visible = False

        controls = tk.Frame(self.frame)
        controls.pack(fill="x", padx=10, pady=8)

        self.search_var = tk.StringVar()
        controls.columnconfigure(1, weight=1)
        tk.Label(controls, text="Search:").grid(row=0, column=0, sticky="w", padx=(0, 4), pady=2)
        tk.Entry(controls, textvariable=self.search_var).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=2)
        tk.Button(controls, text="Search", command=self.search).grid(row=0, column=2, sticky="w", padx=(0, 4), pady=2)
        tk.Button(controls, text="Refresh", command=self.refresh).grid(row=0, column=3, sticky="w", padx=(0, 4), pady=2)
        self.advanced_button = tk.Button(controls, text="Advanced Search", command=self.toggle_advanced_search)
        self.advanced_button.grid(row=0, column=4, sticky="w", pady=2)

        tk.Label(controls, text="Sort by:").grid(row=1, column=0, sticky="w", padx=(0, 4), pady=2)
        self.sort_var = tk.StringVar(value="ID")
        self.sort_combo = ThemedCombobox(
            controls,
            textvariable=self.sort_var,
            values=list(self.SORT_FIELDS.keys()),
            width=14,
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

        action_frame = tk.Frame(self.frame)
        action_frame.pack(fill="x", padx=10, pady=(0, 8))
        tk.Button(action_frame, text="Add Student", command=self.start_add_student).grid(row=0, column=0, sticky="w", padx=(0, 4), pady=2)
        tk.Button(action_frame, text="Edit Selected", command=self.start_edit_student).grid(row=0, column=1, sticky="w", padx=4, pady=2)
        tk.Button(action_frame, text="Delete Selected", command=self.delete_student).grid(row=0, column=2, sticky="w", padx=4, pady=2)

        self.advanced_frame = tk.LabelFrame(self.frame, text="Advanced Search")

        self.first_name_search_var = tk.StringVar()
        self.last_name_search_var = tk.StringVar()
        self.college_search_var = tk.StringVar()
        self.program_search_var = tk.StringVar()

        self.advanced_frame.columnconfigure(1, weight=1)
        self.advanced_frame.columnconfigure(3, weight=1)
        self.advanced_frame.columnconfigure(5, weight=1)
        tk.Label(self.advanced_frame, text="First Name").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        tk.Entry(self.advanced_frame, textvariable=self.first_name_search_var).grid(row=0, column=1, padx=4, pady=4, sticky="ew")
        tk.Label(self.advanced_frame, text="Last Name").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        tk.Entry(self.advanced_frame, textvariable=self.last_name_search_var).grid(row=0, column=3, padx=4, pady=4, sticky="ew")
        tk.Label(self.advanced_frame, text="College").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        self.college_search_combo = ThemedCombobox(self.advanced_frame, textvariable=self.college_search_var, state="readonly")
        self.college_search_combo.grid(row=1, column=1, padx=4, pady=4, sticky="ew")
        self.college_search_combo.bind("<<ComboboxSelected>>", self.on_college_filter_change)
        tk.Label(self.advanced_frame, text="Program").grid(row=1, column=2, padx=4, pady=4, sticky="w")
        self.program_search_combo = ThemedCombobox(self.advanced_frame, textvariable=self.program_search_var, state="readonly")
        self.program_search_combo.grid(row=1, column=3, padx=4, pady=4, sticky="ew")
        tk.Button(self.advanced_frame, text="Apply", command=self.search).grid(row=1, column=4, padx=4, pady=4)
        tk.Button(self.advanced_frame, text="Clear Search", command=self.clear_search).grid(row=1, column=5, padx=4, pady=4, sticky="w")

        self.form_frame = tk.LabelFrame(self.frame, text="Student Details")

        self.id_var = tk.StringVar()
        self.fn_var = tk.StringVar()
        self.ln_var = tk.StringVar()
        self.program_var = tk.StringVar()
        self.year_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Regular")
        self.gender_var = tk.StringVar(value="Male")
        self._suppress_sync = False

        self.form_frame.columnconfigure(1, weight=1)
        self.form_frame.columnconfigure(3, weight=1)
        self.id_var.trace_add("write", self._sync_from_id)
        self.status_var.trace_add("write", self._sync_from_id)

        tk.Label(self.form_frame, text="ID").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        self.id_entry = tk.Entry(self.form_frame, textvariable=self.id_var, width=12)
        self.id_entry.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="First Name").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        tk.Entry(self.form_frame, textvariable=self.fn_var, width=18).grid(row=0, column=3, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Last Name").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        tk.Entry(self.form_frame, textvariable=self.ln_var, width=18).grid(row=1, column=1, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Program").grid(row=1, column=2, padx=4, pady=4, sticky="w")
        self.program_combo = ThemedCombobox(self.form_frame, textvariable=self.program_var, width=20, state="normal")
        self.program_combo.grid(row=1, column=3, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Year").grid(row=2, column=0, padx=4, pady=4, sticky="w")
        self.year_entry = tk.Entry(self.form_frame, textvariable=self.year_var, width=12, state="readonly")
        self.year_entry.grid(row=2, column=1, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Status").grid(row=2, column=2, padx=4, pady=4, sticky="w")
        self.status_combo = ThemedCombobox(
            self.form_frame,
            textvariable=self.status_var,
            values=self.STATUS_CHOICES,
            width=14,
            state="readonly",
        )
        self.status_combo.grid(row=2, column=3, padx=4, pady=4, sticky="ew")

        tk.Label(self.form_frame, text="Gender").grid(row=3, column=0, padx=4, pady=4, sticky="w")
        self.gender_combo = ThemedCombobox(
            self.form_frame,
            textvariable=self.gender_var,
            values=["Male", "Female"],
            width=14,
            state="readonly",
        )
        self.gender_combo.grid(row=3, column=1, padx=4, pady=4, sticky="ew")

        button_frame = tk.Frame(self.form_frame)
        button_frame.grid(row=4, column=0, columnspan=4, pady=8)
        self.save_button = tk.Button(button_frame, text="Save", command=self.save_student)
        self.save_button.pack(side="left", padx=4)
        tk.Button(button_frame, text="Cancel", command=self.hide_form).pack(side="left", padx=4)

        self.tree_frame = tk.Frame(self.frame)
        self.tree_frame.pack(fill="both", expand=True, padx=10, pady=8)
        self.tree_frame.rowconfigure(0, weight=1)
        self.tree_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self.tree_frame,
            columns=("ID", "First Name", "Last Name", "Program", "Year", "Status", "Gender"),
            show="headings",
            selectmode="browse"
        )
        for col in ("ID", "First Name", "Last Name", "Program", "Year", "Status", "Gender"):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130 if col == "Program" else 95, minwidth=70, anchor="center", stretch=True)
        configure_tree_rows(self.tree)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        y_scroll = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

        page_frame = tk.Frame(self.frame)
        page_frame.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(page_frame, text="Previous", command=self.previous_page).pack(side="left")
        tk.Button(page_frame, text="Next", command=self.next_page).pack(side="left", padx=4)
        self.page_label = tk.Label(page_frame, text="Page 1")
        self.page_label.pack(side="left", padx=10)

        self.refresh_program_options()
        self.refresh_search_options()
        self.load_data()

    def on_show(self):
        self.refresh_program_options()
        self.refresh_search_options()
        self.load_data()

    def refresh_program_options(self):
        programs = agent.list_program_options()
        self.program_combo["values"] = [p["code"] for p in programs]

    def refresh_search_options(self):
        colleges = agent.list_college_options()
        self.college_search_combo["values"] = [""] + [c["code"] for c in colleges]
        self.update_program_search_options()

    def update_program_search_options(self):
        college = self.college_search_var.get()
        programs = agent.list_program_options()
        if college:
            programs = [p for p in programs if p["college"] == college]
        values = [""] + [p["code"] for p in programs]
        self.program_search_combo["values"] = values
        if self.program_search_var.get() not in values:
            self.program_search_var.set("")

    def on_college_filter_change(self, event=None):
        self.update_program_search_options()

    def toggle_advanced_search(self):
        if self.advanced_visible:
            self.advanced_frame.pack_forget()
            self.advanced_button.config(text="Advanced Search")
            self.advanced_visible = False
            return

        self.advanced_frame.pack(fill="x", padx=10, pady=(0, 8), before=self.tree_frame)
        self.advanced_button.config(text="Hide Advanced")
        self.advanced_visible = True

    def search(self):
        self.page = 1
        self.load_data()

    def refresh(self):
        self.refresh_program_options()
        self.load_data()

    def clear_search(self):
        self.search_var.set("")
        self.first_name_search_var.set("")
        self.last_name_search_var.set("")
        self.college_search_var.set("")
        self.program_search_var.set("")
        self.update_program_search_options()
        self.page = 1
        self.load_data()

    def toggle_sort(self):
        self.sort_dir = "desc" if self.sort_dir == "asc" else "asc"
        self.load_data()

    def change_page_size(self, event=None):
        self.page_size = int(self.page_size_var.get())
        self.page = 1
        self.load_data()

    def show_form(self, mode):
        self.form_mode = mode
        title = "Add Student" if mode == "add" else "Edit Student"
        self.form_frame.config(text=title)
        self.save_button.config(text="Add Student" if mode == "add" else "Save Changes")
        self.form_frame.pack(fill="x", padx=10, pady=(0, 8), before=self.tree_frame)

    def hide_form(self):
        self.form_frame.pack_forget()
        self.form_mode = None
        self.clear_form()

    def start_add_student(self):
        self.clear_form()
        self.id_entry.config(state="normal")
        self.show_form("add")

    def start_edit_student(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Edit", "Please select a student to edit.")
            return

        self.fill_form_from_selection(selection[0])
        self.id_entry.config(state="normal")
        self.show_form("edit")

    def load_data(self):
        query = {
            "search": self.search_var.get(),
            "first_name": self.first_name_search_var.get(),
            "last_name": self.last_name_search_var.get(),
            "college": self.college_search_var.get(),
            "program": self.program_search_var.get(),
            "sort_by": self.SORT_FIELDS.get(self.sort_var.get(), "student.id"),
            "sort_dir": self.sort_dir,
            "page": self.page,
            "page_size": self.page_size
        }
        result = agent.list_students(query)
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

        for index, student in enumerate(rows):
            self.tree.insert(
                "",
                "end",
                tags=("even" if index % 2 == 0 else "odd",),
                values=(
                    student["id"],
                    student["firstname"],
                    student["lastname"],
                    student.get("program_display_name", student.get("program_code", "")),
                    student.get("year_display", student.get("year", "")),
                    student.get("status", "Regular"),
                    student.get("gender", "")
                )
            )

        self.page_label.config(text=f"Page {self.page} of {pages} ({total})")

    def on_row_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], "values")
        self.selected_id = values[0]
        if self.form_mode == "edit":
            self.fill_form_from_selection(selection[0])

    def fill_form_from_selection(self, item_id):
        values = self.tree.item(item_id, "values")
        student = agent.get_student(values[0])
        if not student:
            return

        self.selected_id = student["id"]
        self.id_var.set(student["id"])
        self.fn_var.set(student["firstname"])
        self.ln_var.set(student["lastname"])
        self.program_var.set(student["course"])
        self.status_var.set(student.get("status") or "Regular")
        self._sync_from_id()
        self.gender_var.set(student["gender"])
        self.id_entry.config(state="normal")

    def _sync_from_id(self, *_args):
        if self._suppress_sync:
            return
        student_id = self.id_var.get().strip()
        if not self.ID_PATTERN.match(student_id):
            return
        status = self.status_var.get().strip() or "Regular"
        year_val = self.year_var.get().strip()
        year_input = int(year_val) if year_val.isdigit() else None
        try:
            status, year = resolve_status_and_year(student_id, status, year_input)
        except ValueError:
            return
        self._suppress_sync = True
        self.status_var.set(status)
        self.year_var.set(str(year))
        self._suppress_sync = False

    def clear_form(self):
        self.selected_id = None
        self.id_var.set("")
        self.fn_var.set("")
        self.ln_var.set("")
        self.program_var.set("")
        self.year_var.set("")
        self.status_var.set("Regular")
        self.gender_var.set("Male")
        self.id_entry.config(state="normal")

    def save_student(self):
        data = {
            "id": self.id_var.get().strip(),
            "firstname": self.fn_var.get().strip(),
            "lastname": self.ln_var.get().strip(),
            "program": self.program_var.get().strip().upper(),
            "year": self.year_var.get().strip(),
            "status": self.status_var.get().strip(),
            "gender": self.gender_var.get().strip(),
        }
        if not data["id"] or not data["firstname"] or not data["lastname"] or not data["program"]:
            messagebox.showwarning("Validation", "ID, first name, last name, and program are required.")
            return
        if not self.ID_PATTERN.match(data["id"]):
            messagebox.showwarning("Validation", "Student ID must use the format YYYY-NNNN.")
            return
        if self.form_mode not in ("add", "edit"):
            messagebox.showwarning("Student Form", "Choose Add Student or Edit Selected first.")
            return
        if not self.NAME_PATTERN.match(data["firstname"]) or not self.NAME_PATTERN.match(data["lastname"]):
            messagebox.showwarning("Validation", "First name and last name can only contain letters, spaces, apostrophes, periods, and hyphens.")
            return
        if data["status"].title() not in self.STATUS_CHOICES:
            messagebox.showwarning("Validation", "Status must be Regular or Irregular.")
            return
        if not data["year"].isdigit():
            messagebox.showwarning("Validation", "Year is required (auto-filled from ID).")
            return

        try:
            if self.form_mode == "add" and agent.get_student(data["id"]):
                messagebox.showwarning("Validation", "A student with this ID already exists. Use Edit Selected to update an existing student.")
                return
            if self.form_mode == "edit" and not self.selected_id:
                messagebox.showwarning("Edit", "Please select a student to edit.")
                return
            if self.form_mode == "edit" and data["id"] != self.selected_id and agent.get_student(data["id"]):
                messagebox.showwarning("Validation", "A student with this ID already exists.")
                return

            original_id = self.selected_id if self.form_mode == "edit" else None
            agent.save_student(data, original_id=original_id)
            messagebox.showinfo("Saved", "Student saved successfully.")
            self.hide_form()
            self.load_data()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete_student(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Delete", "Please select a student to delete.")
            return

        student_id = self.tree.item(selection[0], "values")[0]
        if messagebox.askyesno("Confirm", f"Delete student {student_id}?"):
            try:
                agent.delete_student(student_id)
                messagebox.showinfo("Deleted", "Student deleted successfully.")
                self.hide_form()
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
