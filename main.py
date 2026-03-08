"""
Employee Management System - Main Application
Tkinter dashboard for managing employees.
"""

import tkinter as tk
from tkinter import ttk, messagebox

import database as db


# Colors and fonts
BG_COLOR = "#1e2a38"
CARD_COLOR = "#2d3e50"
ACCENT = "#3498db"
ACCENT_HOVER = "#2980b9"
TEXT_COLOR = "#ecf0f1"
ENTRY_BG = "#34495e"
FONT_HEAD = ("Segoe UI", 16, "bold")
FONT_NORM = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)


def center_window(window, width=900, height=650):
    """Center the window on screen."""
    window.update_idletasks()
    x = (window.winfo_screenwidth() // 2) - (width // 2)
    y = (window.winfo_screenheight() // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


class EmployeeManagementApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Employee Management System")
        self.root.configure(bg=BG_COLOR)
        self.root.minsize(850, 600)
        center_window(self.root, 900, 650)

        db.init_db()

        self.setup_styles()
        self.build_ui()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            background=ENTRY_BG,
            foreground=TEXT_COLOR,
            fieldbackground=ENTRY_BG,
            rowheight=28,
            font=FONT_SMALL,
        )
        self.style.configure(
            "Treeview.Heading",
            background=ACCENT,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
        )
        self.style.map("Treeview", background=[("selected", ACCENT)])
        self.style.map("Treeview.Heading", background=[("active", ACCENT_HOVER)])

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG_COLOR, pady=15)
        header.pack(fill=tk.X)
        title = tk.Label(
            header,
            text="Employee Management System",
            font=FONT_HEAD,
            fg=TEXT_COLOR,
            bg=BG_COLOR,
        )
        title.pack()

        # Form card
        form_frame = tk.Frame(self.root, bg=CARD_COLOR, padx=20, pady=15)
        form_frame.pack(fill=tk.X, padx=20, pady=(0, 10))

        tk.Label(form_frame, text="Add / Edit Employee", font=("Segoe UI", 11, "bold"), fg=TEXT_COLOR, bg=CARD_COLOR).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        labels = ["Employee ID *", "Employee Name *", "Department", "Email", "Phone", "Position", "Salary", "Join Date"]
        self.entries = {}
        for i, label in enumerate(labels):
            r, c = i // 4, (i % 4) * 2
            tk.Label(form_frame, text=label, font=FONT_SMALL, fg=TEXT_COLOR, bg=CARD_COLOR).grid(row=r + 1, column=c, sticky="w", padx=(0, 8), pady=4)
            entry = tk.Entry(form_frame, font=FONT_NORM, bg=ENTRY_BG, fg=TEXT_COLOR, insertbackground=TEXT_COLOR, width=18, relief=tk.FLAT, bd=0)
            entry.grid(row=r + 1, column=c + 1, sticky="ew", padx=(0, 15), pady=4)
            self.entries[label.split(" *")[0].lower().replace(" ", "_")] = entry

        form_frame.columnconfigure(7, weight=1)

        # Buttons
        btn_frame = tk.Frame(self.root, bg=BG_COLOR, pady=8)
        btn_frame.pack(fill=tk.X)

        def make_btn(text, cmd, col="white"):
            b = tk.Button(
                btn_frame,
                text=text,
                font=FONT_NORM,
                bg=ACCENT,
                fg=col,
                activebackground=ACCENT_HOVER,
                activeforeground=col,
                relief=tk.FLAT,
                padx=16,
                pady=6,
                cursor="hand2",
                command=cmd,
            )
            b.pack(side=tk.LEFT, padx=4)
            return b

        make_btn("Add Employee", self.add_employee)
        make_btn("Update", self.update_employee)
        make_btn("Clear", self.clear_form)
        make_btn("Delete", self.delete_employee)
        make_btn("Refresh", self.refresh_list)

        # Search
        search_frame = tk.Frame(self.root, bg=BG_COLOR, pady=5)
        search_frame.pack(fill=tk.X)
        tk.Label(search_frame, text="Search:", font=FONT_SMALL, fg=TEXT_COLOR, bg=BG_COLOR).pack(side=tk.LEFT, padx=(20, 8))
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.refresh_list())
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=FONT_NORM,
            bg=ENTRY_BG,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            width=30,
            relief=tk.FLAT,
        )
        search_entry.pack(side=tk.LEFT, padx=4)

        # Table
        table_frame = tk.Frame(self.root, bg=BG_COLOR, padx=20, pady=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("emp_id", "emp_name", "department", "email", "phone", "position", "salary", "join_date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12, selectmode="browse")
        for col in columns:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=100, minwidth=80)
        self.tree.column("emp_name", width=120)
        self.tree.column("email", width=140)
        scroll_y = ttk.Scrollbar(table_frame)
        self.tree.configure(yscrollcommand=scroll_y.set)
        scroll_y.configure(command=self.tree.yview)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Double-1>", lambda e: self.fill_form_from_selection())

        self.refresh_list()

    def get_form_data(self):
        return {
            "emp_id": self.entries["employee_id"].get().strip(),
            "emp_name": self.entries["employee_name"].get().strip(),
            "department": self.entries["department"].get().strip(),
            "email": self.entries["email"].get().strip(),
            "phone": self.entries["phone"].get().strip(),
            "position": self.entries["position"].get().strip(),
            "salary": self.entries["salary"].get().strip(),
            "join_date": self.entries["join_date"].get().strip(),
        }

    def clear_form(self):
        for key, entry in self.entries.items():
            entry.delete(0, tk.END)
        self.tree.selection_remove(self.tree.selection())

    def add_employee(self):
        data = self.get_form_data()
        if not data["emp_id"] or not data["emp_name"]:
            messagebox.showwarning("Validation", "Employee ID and Employee Name are required.")
            return
        if db.add_employee(
            data["emp_id"],
            data["emp_name"],
            data["department"],
            data["email"],
            data["phone"],
            data["position"],
            data["salary"],
            data["join_date"],
        ):
            messagebox.showinfo("Success", "Employee added successfully.")
            self.clear_form()
            self.refresh_list()
        else:
            messagebox.showerror("Error", f"Employee ID '{data['emp_id']}' already exists.")

    def update_employee(self):
        data = self.get_form_data()
        if not data["emp_id"] or not data["emp_name"]:
            messagebox.showwarning("Validation", "Employee ID and Employee Name are required.")
            return
        if db.update_employee(
            data["emp_id"],
            data["emp_name"],
            data["department"],
            data["email"],
            data["phone"],
            data["position"],
            data["salary"],
            data["join_date"],
        ):
            messagebox.showinfo("Success", "Employee updated successfully.")
            self.clear_form()
            self.refresh_list()
        else:
            messagebox.showerror("Error", f"No employee found with ID '{data['emp_id']}'.")

    def delete_employee(self):
        emp_id = self.entries["employee_id"].get().strip()
        if not emp_id:
            messagebox.showwarning("Validation", "Enter Employee ID or select a row to delete.")
            return
        if messagebox.askyesno("Confirm", f"Delete employee '{emp_id}'?"):
            if db.delete_employee(emp_id):
                messagebox.showinfo("Success", "Employee deleted.")
                self.clear_form()
                self.refresh_list()
            else:
                messagebox.showerror("Error", f"No employee found with ID '{emp_id}'.")

    def on_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        item = self.tree.item(sel[0])
        vals = item["values"]
        keys = ["employee_id", "employee_name", "department", "email", "phone", "position", "salary", "join_date"]
        for k, e in self.entries.items():
            idx = keys.index(k) if k in keys else -1
            e.delete(0, tk.END)
            if idx >= 0 and idx < len(vals) and vals[idx] is not None:
                e.insert(0, str(vals[idx]))

    def fill_form_from_selection(self):
        self.on_select(None)

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        q = self.search_var.get().strip()
        rows = db.search_employees(q) if q else db.get_all_employees()
        for r in rows:
            self.tree.insert("", tk.END, values=(
                r.get("emp_id", ""),
                r.get("emp_name", ""),
                r.get("department") or "",
                r.get("email") or "",
                r.get("phone") or "",
                r.get("position") or "",
                r.get("salary") or "",
                r.get("join_date") or "",
            ))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = EmployeeManagementApp()
    app.run()
