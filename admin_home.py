import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import mysql.connector
from window_manager import register_window, close_session_windows
from all_tables_admin import open_all_tables_window


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital",
}


def connect_db():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all_appointments():
    query = """
        SELECT
            a.Appointment_ID,
            p.Name AS Patient_Name,
            d.Doctor_Name,
            d.Department,
            a.Appointment_Date,
            a.Time_Slot,
            a.Status
        FROM Appointments AS a
        INNER JOIN Patients AS p ON a.Patient_ID = p.Patient_ID
        INNER JOIN Doctors AS d ON a.Doctor_ID = d.Doctor_ID
        ORDER BY a.Appointment_Date, a.Time_Slot
    """
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
from tkinter import filedialog
import csv


def download_appointments_csv(tree):
    rows = [tree.item(item)["values"] for item in tree.get_children()]
    if not rows:
        messagebox.showinfo("No Data", "Download panna appointments illa.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        initialfile="appointments.csv",
        filetypes=[("CSV files", "*.csv")],
        title="Save Appointments as CSV",
    )
    if not file_path:
        return

    columns = ("Appointment ID", "Patient Name", "Doctor Name", "Department", "Appointment Date", "Time Slot", "Status")

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)
        messagebox.showinfo("Downloaded", f"Appointments saved:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed:\n{e}")


def populate_treeview(tree):
    for item in tree.get_children():
        tree.delete(item)
    try:
        rows = fetch_all_appointments()
        for row in rows:
            tree.insert("", "end", values=row)
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Unable to load appointments: {err}")


def open_admin_home(admin_username):
    root = tk.Toplevel()
    register_window(root)
    root.title("Admin Dashboard - All Appointments")
    root.geometry("1000x540")
    root.minsize(900, 480)
    root.configure(bg="#f4f7fb")

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), background="#f4f7fb")
    style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"), background="#f4f7fb")
    style.configure("Treeview", font=("Segoe UI", 10), rowheight=24)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    header_frame = tk.Frame(root, bg="#1f4e79", height=70)
    header_frame.pack(fill="x")
    tk.Label(
        header_frame, text="Admin Dashboard",
        font=("Segoe UI", 16, "bold"), bg="#1f4e79", fg="#ffffff", pady=16,
    ).pack()

    main_frame = ttk.Frame(root, padding=20)
    main_frame.pack(fill="both", expand=True)

    ttk.Label(main_frame, text="All Appointments", style="Title.TLabel").grid(
        row=0, column=0, columnspan=4, sticky="w", pady=(0, 10)
    )
    ttk.Label(
        main_frame,
        text=f"Logged in as Admin: {admin_username}",
        style="Header.TLabel",
    ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 12))

    columns = ("Appointment ID", "Patient Name", "Doctor Name", "Department", "Appointment Date", "Time Slot", "Status")
    tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=16)
    tree.grid(row=2, column=0, columnspan=4, sticky="nsew", pady=(0, 12))

    for col in columns:
        tree.heading(col, text=col)

    tree.column("Appointment ID", width=100, anchor="center")
    tree.column("Patient Name", width=150, anchor="w")
    tree.column("Doctor Name", width=150, anchor="w")
    tree.column("Department", width=140, anchor="w")
    tree.column("Appointment Date", width=130, anchor="center")
    tree.column("Time Slot", width=120, anchor="center")
    tree.column("Status", width=110, anchor="center")

    scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=tree.yview)
    scrollbar.grid(row=2, column=4, sticky="ns")
    tree.configure(yscrollcommand=scrollbar.set)

    button_frame = ttk.Frame(main_frame)
    button_frame.grid(row=3, column=0, columnspan=4, sticky="e", pady=(4, 0))

    def logout():
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if not confirm:
            return
        close_session_windows(exclude=None)
        if root.winfo_exists():
            root.destroy()
        from login import show_login_window
        show_login_window()

    tk.Button(
        button_frame, text="View All Tables", command=lambda: open_all_tables_window(root), width=16,
        bg="#2e8b57", fg="white", activebackground="#256d45", relief="flat", cursor="hand2"
    ).pack(side="left", padx=(0, 10))

    tk.Button(
        button_frame, text="Refresh", command=lambda: populate_treeview(tree), width=14,
        bg="#2f80ed", fg="white", activebackground="#1c5fc4", relief="flat", cursor="hand2"
    ).pack(side="left", padx=(0, 10))

    tk.Button(
    button_frame, text="Download Appointments", command=lambda: download_appointments_csv(tree), width=18,
    bg="#2e8b57", fg="white", activebackground="#256d45", relief="flat", cursor="hand2"
    ).pack(side="left", padx=(0, 10))

    tk.Button(
        button_frame, text="Logout", command=logout, width=14,
        bg="#e55353", fg="white", activebackground="#c94444", relief="flat", cursor="hand2"
    ).pack(side="left")
    main_frame.columnconfigure(0, weight=1)
    main_frame.rowconfigure(2, weight=1)

    populate_treeview(tree)


if __name__ == "__main__":
    open_admin_home("admin")