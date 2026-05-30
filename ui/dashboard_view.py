import tkinter as tk
from tkinter import ttk
import agent
from ui.theme import PALETTE


class DashboardView:
    def __init__(self, parent):
        self.frame = tk.Frame(parent, bg=PALETTE["bg"])

        header = tk.Frame(self.frame, bg=PALETTE["bg"])
        header.pack(fill="x", padx=24, pady=(20, 10))
        tk.Label(
            header,
            text="Academic Dashboard",
            bg=PALETTE["bg"],
            fg=PALETTE["text"],
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")
        tk.Button(header, text="Refresh", command=self.load_data).pack(side="right")

        self.cards_frame = tk.Frame(self.frame, bg=PALETTE["bg"])
        self.cards_frame.pack(fill="x", padx=24, pady=(4, 16))
        for col in range(3):
            self.cards_frame.columnconfigure(col, weight=1)

        self.student_count_var = tk.StringVar()
        self.program_count_var = tk.StringVar()
        self.college_count_var = tk.StringVar()
        self.build_card(0, "Students", self.student_count_var, "ST", PALETTE["accent"])
        self.build_card(1, "Programs", self.program_count_var, "PR", PALETTE["success"])
        self.build_card(2, "Colleges", self.college_count_var, "CO", PALETTE["gold"])

        body = tk.Frame(self.frame, bg=PALETTE["bg"])
        body.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        body.columnconfigure(0, weight=2)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        chart_panel = self.panel(body, "Enrollment Overview")
        chart_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.chart_canvas = tk.Canvas(chart_panel, bg=PALETTE["panel"], highlightthickness=0, height=240)
        self.chart_canvas.pack(fill="both", expand=True, padx=18, pady=18)

        activity_panel = self.panel(body, "Recent Activity")
        activity_panel.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        self.activity_list = tk.Frame(activity_panel, bg=PALETTE["panel"])
        self.activity_list.pack(fill="both", expand=True, padx=18, pady=12)

        self.load_data()

    def panel(self, parent, title):
        return tk.LabelFrame(
            parent,
            text=title,
            bg=PALETTE["panel"],
            fg=PALETTE["muted"],
            font=("Segoe UI", 10, "bold"),
            bd=1,
            relief="solid",
            highlightbackground=PALETTE["border"],
            padx=8,
            pady=8,
        )

    def build_card(self, column, label, variable, icon, color):
        card = tk.Frame(
            self.cards_frame,
            bg=PALETTE["panel"],
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
            bd=0,
        )
        card.grid(row=0, column=column, sticky="ew", padx=8, ipady=14)
        card.columnconfigure(1, weight=1)

        badge = tk.Label(
            card,
            text=icon,
            bg=color,
            fg=PALETTE["on_accent"],
            font=("Segoe UI", 10, "bold"),
            width=4,
            height=2,
        )
        badge.grid(row=0, column=0, rowspan=2, padx=16, pady=10)

        tk.Label(card, text=label, bg=PALETTE["panel"], fg=PALETTE["muted"], font=("Segoe UI", 10)).grid(
            row=0, column=1, sticky="w", pady=(10, 0)
        )
        tk.Label(card, textvariable=variable, bg=PALETTE["panel"], fg=PALETTE["text"], font=("Segoe UI", 22, "bold")).grid(
            row=1, column=1, sticky="w", pady=(0, 10)
        )

    def draw_chart(self, rows):
        self.chart_canvas.delete("all")
        self.chart_canvas.configure(bg=PALETTE["panel"])
        width = max(self.chart_canvas.winfo_width(), 540)
        max_count = max([row["student_count"] for row in rows] or [1])
        bar_height = 22
        gap = 14
        x0 = 160
        y = 18

        for row in rows[:8]:
            label = row.get("display_name") or row.get("code", "")
            count = row["student_count"]
            bar_width = int((width - x0 - 70) * (count / max_count))
            self.chart_canvas.create_text(12, y + 11, text=label[:22], anchor="w", fill=PALETTE["muted"], font=("Segoe UI", 9))
            self.chart_canvas.create_rectangle(x0, y, x0 + bar_width, y + bar_height, fill=PALETTE["accent"], outline="")
            self.chart_canvas.create_text(
                x0 + bar_width + 10, y + 11, text=str(count), anchor="w", fill=PALETTE["text"], font=("Segoe UI", 9, "bold")
            )
            y += bar_height + gap

    def load_activity(self, rows):
        for child in self.activity_list.winfo_children():
            child.destroy()

        items = [
            f"{self.student_count_var.get()} students currently registered",
            f"{self.program_count_var.get()} active academic programs",
            f"{self.college_count_var.get()} colleges configured",
        ]
        items.extend([f"{row['code']} leads enrollment with {row['student_count']} students" for row in rows[:3]])

        for item in items:
            row = tk.Frame(self.activity_list, bg=PALETTE["panel"])
            row.pack(fill="x", pady=7)
            tk.Label(row, text="•", bg=PALETTE["panel"], fg=PALETTE["accent"], font=("Segoe UI", 14, "bold")).pack(
                side="left", padx=(0, 8)
            )
            tk.Label(
                row, text=item, bg=PALETTE["panel"], fg=PALETTE["text"], anchor="w", justify="left", wraplength=260
            ).pack(side="left", fill="x", expand=True)

    def on_show(self):
        self.load_data()

    def load_data(self):
        self.student_count_var.set(str(agent.count_students()))
        self.program_count_var.set(str(agent.count_programs()))
        self.college_count_var.set(str(agent.count_colleges()))
        rows = agent.top_program_counts(limit=8)
        self.frame.after(80, lambda: self.draw_chart(rows))
        self.load_activity(rows)
