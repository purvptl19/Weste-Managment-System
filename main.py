import tkinter as tk
from tkinter import ttk, messagebox
import oracledb

import dao

APP_TITLE = "Waste Management System - Oracle DB (ORCL)"

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE + " | Login")
        self.geometry("400x280")
        self.resizable(False, False)
        self.configure(bg="#1e293b")

        tk.Label(self, text="Waste Management System", font=("Segoe UI", 16, "bold"),
                 bg="#1e293b", fg="white").pack(pady=(30, 5))
        tk.Label(self, text="Sign in to continue", font=("Segoe UI", 10),
                 bg="#1e293b", fg="#94a3b8").pack(pady=(0, 20))

        form = tk.Frame(self, bg="#1e293b")
        form.pack()

        tk.Label(form, text="Username", bg="#1e293b", fg="white").grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(form, width=28)
        self.username_entry.grid(row=0, column=1, pady=5, padx=10)

        tk.Label(form, text="Password", bg="#1e293b", fg="white").grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(form, width=28, show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=10)

        ttk.Button(self, text="Login", command=self.attempt_login).pack(pady=20)

        tk.Label(self, text="Demo: admin / admin123", bg="#1e293b", fg="#64748b",
                 font=("Segoe UI", 8)).pack(side="bottom", pady=10)

        self.bind("<Return>", lambda e: self.attempt_login())
        self.username_entry.focus_set()

    def attempt_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showwarning("Missing info", "Please enter both username and password.")
            return
        try:
            result = dao.verify_login(username, password)
        except oracledb.Error as e:
            messagebox.showerror("Database Error", f"Could not connect to Oracle DB:\n{e}")
            return

        if result is None:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return

        user_id, full_name, role = result
        self.destroy()
        app = MainApp(user_id, full_name, role)
        app.mainloop()

class MainApp(tk.Tk):
    def __init__(self, user_id, full_name, role):
        super().__init__()
        self.user_id = user_id
        self.full_name = full_name
        self.role = role

        self.title(APP_TITLE)
        self.geometry("1050x650")
        self.minsize(950, 600)

        self._build_header()
        self._build_tabs()

    def _build_header(self):
        header = tk.Frame(self, bg="#0f172a", height=60)
        header.pack(fill="x")
        tk.Label(header, text="🗑  Waste Management System", font=("Segoe UI", 14, "bold"),
                 bg="#0f172a", fg="white").pack(side="left", padx=20, pady=15)
        tk.Label(header, text=f"{self.full_name}  ({self.role})", font=("Segoe UI", 10),
                 bg="#0f172a", fg="#cbd5e1").pack(side="right", padx=20)

    def _build_tabs(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.dashboard_tab = DashboardTab(notebook)
        self.collection_tab = CollectionTab(notebook)
        self.disposal_tab = DisposalTab(notebook)
        self.waste_types_tab = WasteTypesTab(notebook)
        self.vehicles_tab = VehiclesTab(notebook)

        notebook.add(self.dashboard_tab, text="  Dashboard  ")
        notebook.add(self.collection_tab, text="  Collection Records  ")
        notebook.add(self.disposal_tab, text="  Disposal Records  ")
        notebook.add(self.waste_types_tab, text="  Waste Types  ")
        notebook.add(self.vehicles_tab, text="  Vehicles  ")

        # Refresh dashboard whenever it's clicked
        notebook.bind("<<NotebookTabChanged>>", lambda e: self._on_tab_changed(notebook))

    def _on_tab_changed(self, notebook):
        current = notebook.nametowidget(notebook.select())
        if hasattr(current, "refresh"):
            current.refresh()

class DashboardTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.stat_labels = {}
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        cards = tk.Frame(self)
        cards.pack(fill="x", padx=10, pady=20)

        self.card_records = self._make_card(cards, "Total Collection Records", "0")
        self.card_qty = self._make_card(cards, "Total Waste Collected (kg)", "0")
        self.card_disposed = self._make_card(cards, "Disposed Records", "0")
        self.card_vehicles = self._make_card(cards, "Active Vehicles", "0")

        tk.Label(self, text="Waste Collected by Category (kg)", font=("Segoe UI", 11, "bold")).pack(
            anchor="w", padx=15, pady=(10, 5))

        columns = ("category", "total_kg")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=8)
        self.tree.heading("category", text="Category")
        self.tree.heading("total_kg", text="Total (kg)")
        self.tree.pack(fill="both", expand=True, padx=15, pady=5)

        ttk.Button(self, text="Refresh", command=self.refresh).pack(pady=10)

    def _make_card(self, parent, title, value):
        frame = tk.Frame(parent, bg="#f1f5f9", bd=1, relief="solid")
        frame.pack(side="left", expand=True, fill="both", padx=8)
        tk.Label(frame, text=title, bg="#f1f5f9", fg="#475569", font=("Segoe UI", 9)).pack(pady=(12, 2))
        val_label = tk.Label(frame, text=value, bg="#f1f5f9", fg="#0f172a", font=("Segoe UI", 18, "bold"))
        val_label.pack(pady=(0, 12))
        return val_label

    def refresh(self):
        try:
            stats = dao.get_summary_stats()
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        self.card_records.config(text=str(stats["total_records"]))
        self.card_qty.config(text=f"{stats['total_qty']:.1f}")
        self.card_disposed.config(text=str(stats["disposed"]))
        self.card_vehicles.config(text=str(stats["active_vehicles"]))

        for row in self.tree.get_children():
            self.tree.delete(row)
        for category, total_kg in stats["by_category"]:
            self.tree.insert("", "end", values=(category, f"{total_kg:.1f}"))

class CollectionTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        form = ttk.LabelFrame(self, text="New Collection Record")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Waste Type").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.waste_combo = ttk.Combobox(form, state="readonly", width=25)
        self.waste_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Vehicle").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.vehicle_combo = ttk.Combobox(form, state="readonly", width=20)
        self.vehicle_combo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Location").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.location_entry = ttk.Entry(form, width=28)
        self.location_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text="Quantity (kg)").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.quantity_entry = ttk.Entry(form, width=22)
        self.quantity_entry.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(form, text="Status").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.status_combo = ttk.Combobox(form, state="readonly", width=25,
                                          values=["SCHEDULED", "COLLECTED", "DISPOSED"])
        self.status_combo.set("COLLECTED")
        self.status_combo.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form, text="Remarks").grid(row=2, column=2, padx=5, pady=5, sticky="w")
        self.remarks_entry = ttk.Entry(form, width=22)
        self.remarks_entry.grid(row=2, column=3, padx=5, pady=5)

        ttk.Button(form, text="Add Record", command=self.add_record).grid(row=3, column=0, columnspan=4, pady=10)

        # Table
        table_frame = ttk.LabelFrame(self, text="Collection Records")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "waste", "vehicle", "location", "qty", "date", "status", "remarks")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = ["ID", "Waste Type", "Vehicle", "Location", "Qty (kg)", "Date", "Status", "Remarks"]
        widths = [40, 130, 90, 150, 70, 100, 90, 150]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w)
        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btn_frame, text="Mark Selected as Disposed", command=self.mark_disposed).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_record).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Refresh", command=self.refresh).pack(side="left", padx=5)

    def refresh(self):
        try:
            self.waste_types = dao.get_waste_types()
            self.vehicles = dao.get_vehicles()
            records = dao.get_collection_records()
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        self.waste_combo["values"] = [f"{w[0]} - {w[1]}" for w in self.waste_types]
        self.vehicle_combo["values"] = [f"{v[0]} - {v[1]}" for v in self.vehicles]

        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in records:
            record_id, waste_name, vehicle_no, location, qty, date, status, remarks = r
            self.tree.insert("", "end", iid=record_id, values=(
                record_id, waste_name, vehicle_no or "-", location, f"{qty:.1f}",
                date.strftime("%Y-%m-%d") if date else "-", status, remarks or ""
            ))

    def add_record(self):
        if not self.waste_combo.get() or not self.location_entry.get() or not self.quantity_entry.get():
            messagebox.showwarning("Missing info", "Waste Type, Location and Quantity are required.")
            return
        try:
            waste_id = int(self.waste_combo.get().split(" - ")[0])
            vehicle_id = int(self.vehicle_combo.get().split(" - ")[0]) if self.vehicle_combo.get() else None
            quantity = float(self.quantity_entry.get())
        except ValueError:
            messagebox.showerror("Invalid input", "Quantity must be a number.")
            return

        try:
            dao.add_collection_record(
                waste_id, vehicle_id, self.location_entry.get().strip(),
                quantity, self.status_combo.get(), self.remarks_entry.get().strip()
            )
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        messagebox.showinfo("Success", "Collection record added.")
        self.location_entry.delete(0, "end")
        self.quantity_entry.delete(0, "end")
        self.remarks_entry.delete(0, "end")
        self.refresh()

    def mark_disposed(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select a record first.")
            return
        try:
            dao.update_collection_status(int(selected[0]), "DISPOSED")
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.refresh()

    def delete_record(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Select a record first.")
            return
        if not messagebox.askyesno("Confirm", "Delete this collection record (and any disposal record)?"):
            return
        try:
            dao.delete_collection_record(int(selected[0]))
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.refresh()

class DisposalTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        form = ttk.LabelFrame(self, text="New Disposal Record")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Collection Record").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.record_combo = ttk.Combobox(form, state="readonly", width=35)
        self.record_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Disposal Method").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.method_combo = ttk.Combobox(form, state="readonly", width=22,
                                          values=["Landfill", "Recycling", "Incineration", "Composting"])
        self.method_combo.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Disposal Site").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.site_entry = ttk.Entry(form, width=35)
        self.site_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(form, text="Add Disposal Record", command=self.add_record).grid(
            row=2, column=0, columnspan=4, pady=10)

        table_frame = ttk.LabelFrame(self, text="Disposal Records")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "record_id", "waste", "method", "site", "date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = ["ID", "Collection Record ID", "Waste Type", "Method", "Site", "Date"]
        widths = [40, 130, 130, 100, 180, 100]
        for col, head, w in zip(columns, headings, widths):
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w)
        self.tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        ttk.Button(self, text="Refresh", command=self.refresh).pack(pady=5)

    def refresh(self):
        try:
            self.collection_records = dao.get_collection_records()
            disposals = dao.get_disposal_records()
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        # Only offer records not yet disposed
        pending = [r for r in self.collection_records if r[6] != "DISPOSED"]
        self.record_combo["values"] = [f"{r[0]} - {r[1]} ({r[3]})" for r in pending]

        for row in self.tree.get_children():
            self.tree.delete(row)
        for d in disposals:
            disposal_id, record_id, waste_name, method, site, date = d
            self.tree.insert("", "end", values=(
                disposal_id, record_id, waste_name, method, site or "-",
                date.strftime("%Y-%m-%d") if date else "-"
            ))

    def add_record(self):
        if not self.record_combo.get() or not self.method_combo.get():
            messagebox.showwarning("Missing info", "Select a collection record and disposal method.")
            return
        record_id = int(self.record_combo.get().split(" - ")[0])
        try:
            dao.add_disposal_record(record_id, self.method_combo.get(), self.site_entry.get().strip())
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        messagebox.showinfo("Success", "Disposal record added.")
        self.site_entry.delete(0, "end")
        self.refresh()

class WasteTypesTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_id = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        form = ttk.LabelFrame(self, text="Waste Type")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Name").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_entry = ttk.Entry(form, width=25)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Category").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.category_entry = ttk.Entry(form, width=20)
        self.category_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Hazard Level").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.hazard_combo = ttk.Combobox(form, state="readonly", width=10, values=["LOW", "MEDIUM", "HIGH"])
        self.hazard_combo.set("LOW")
        self.hazard_combo.grid(row=0, column=5, padx=5, pady=5)

        btns = tk.Frame(form)
        btns.grid(row=1, column=0, columnspan=6, pady=10)
        ttk.Button(btns, text="Add", command=self.add).pack(side="left", padx=5)
        ttk.Button(btns, text="Update Selected", command=self.update).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected", command=self.delete).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        table_frame = ttk.LabelFrame(self, text="Waste Types")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "name", "category", "hazard")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col, head in zip(columns, ["ID", "Name", "Category", "Hazard Level"]):
            self.tree.heading(col, text=head)
        self.tree.pack(fill="both", expand=True, side="left")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def refresh(self):
        try:
            rows = dao.get_waste_types()
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in rows:
            self.tree.insert("", "end", iid=r[0], values=r)

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        self.selected_id = int(selected[0])
        values = self.tree.item(selected[0])["values"]
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, values[1])
        self.category_entry.delete(0, "end")
        self.category_entry.insert(0, values[2])
        self.hazard_combo.set(values[3])

    def clear_form(self):
        self.selected_id = None
        self.name_entry.delete(0, "end")
        self.category_entry.delete(0, "end")
        self.hazard_combo.set("LOW")

    def add(self):
        if not self.name_entry.get() or not self.category_entry.get():
            messagebox.showwarning("Missing info", "Name and Category are required.")
            return
        try:
            dao.add_waste_type(self.name_entry.get().strip(), self.category_entry.get().strip(),
                                self.hazard_combo.get())
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.clear_form()
        self.refresh()

    def update(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Select a waste type first.")
            return
        try:
            dao.update_waste_type(self.selected_id, self.name_entry.get().strip(),
                                   self.category_entry.get().strip(), self.hazard_combo.get())
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.clear_form()
        self.refresh()

    def delete(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Select a waste type first.")
            return
        if not messagebox.askyesno("Confirm", "Delete this waste type?"):
            return
        try:
            dao.delete_waste_type(self.selected_id)
        except oracledb.Error as e:
            messagebox.showerror("Database Error", "Cannot delete - it may be referenced by existing records.\n" + str(e))
            return
        self.clear_form()
        self.refresh()

class VehiclesTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.selected_id = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        form = ttk.LabelFrame(self, text="Vehicle")
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Vehicle No").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.vehicle_no_entry = ttk.Entry(form, width=18)
        self.vehicle_no_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Driver Name").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.driver_entry = ttk.Entry(form, width=20)
        self.driver_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Capacity (kg)").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.capacity_entry = ttk.Entry(form, width=12)
        self.capacity_entry.grid(row=0, column=5, padx=5, pady=5)

        ttk.Label(form, text="Status").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.status_combo = ttk.Combobox(form, state="readonly", width=16,
                                          values=["ACTIVE", "MAINTENANCE", "INACTIVE"])
        self.status_combo.set("ACTIVE")
        self.status_combo.grid(row=1, column=1, padx=5, pady=5)

        btns = tk.Frame(form)
        btns.grid(row=2, column=0, columnspan=6, pady=10)
        ttk.Button(btns, text="Add", command=self.add).pack(side="left", padx=5)
        ttk.Button(btns, text="Update Selected", command=self.update).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected", command=self.delete).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear", command=self.clear_form).pack(side="left", padx=5)

        table_frame = ttk.LabelFrame(self, text="Vehicles")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "vehicle_no", "driver", "capacity", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col, head in zip(columns, ["ID", "Vehicle No", "Driver", "Capacity (kg)", "Status"]):
            self.tree.heading(col, text=head)
        self.tree.pack(fill="both", expand=True, side="left")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def refresh(self):
        try:
            rows = dao.get_vehicles()
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        for row in self.tree.get_children():
            self.tree.delete(row)
        for r in rows:
            self.tree.insert("", "end", iid=r[0], values=r)

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        self.selected_id = int(selected[0])
        values = self.tree.item(selected[0])["values"]
        self.vehicle_no_entry.delete(0, "end")
        self.vehicle_no_entry.insert(0, values[1])
        self.driver_entry.delete(0, "end")
        self.driver_entry.insert(0, values[2])
        self.capacity_entry.delete(0, "end")
        self.capacity_entry.insert(0, values[3])
        self.status_combo.set(values[4])

    def clear_form(self):
        self.selected_id = None
        self.vehicle_no_entry.delete(0, "end")
        self.driver_entry.delete(0, "end")
        self.capacity_entry.delete(0, "end")
        self.status_combo.set("ACTIVE")

    def add(self):
        if not self.vehicle_no_entry.get() or not self.driver_entry.get() or not self.capacity_entry.get():
            messagebox.showwarning("Missing info", "All fields are required.")
            return
        try:
            capacity = float(self.capacity_entry.get())
        except ValueError:
            messagebox.showerror("Invalid input", "Capacity must be a number.")
            return
        try:
            dao.add_vehicle(self.vehicle_no_entry.get().strip(), self.driver_entry.get().strip(),
                             capacity, self.status_combo.get())
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.clear_form()
        self.refresh()

    def update(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Select a vehicle first.")
            return
        try:
            capacity = float(self.capacity_entry.get())
        except ValueError:
            messagebox.showerror("Invalid input", "Capacity must be a number.")
            return
        try:
            dao.update_vehicle(self.selected_id, self.vehicle_no_entry.get().strip(),
                                self.driver_entry.get().strip(), capacity, self.status_combo.get())
        except oracledb.Error as e:
            messagebox.showerror("Database Error", str(e))
            return
        self.clear_form()
        self.refresh()

    def delete(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection", "Select a vehicle first.")
            return
        if not messagebox.askyesno("Confirm", "Delete this vehicle?"):
            return
        try:
            dao.delete_vehicle(self.selected_id)
        except oracledb.Error as e:
            messagebox.showerror("Database Error", "Cannot delete - it may be referenced by existing records.\n" + str(e))
            return
        self.clear_form()
        self.refresh()

if __name__ == "__main__":
    login = LoginWindow()
    login.mainloop()
