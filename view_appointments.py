import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
import mysql.connector

from home import open_home
from window_manager import register_window


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital",
}


def connect_db():
    """Create and return a MySQL database connection."""
    return mysql.connector.connect(**DB_CONFIG)


def fetch_patient_id(cursor, username):
    """Return the Patient_ID for the given username using a parameterized query."""
    cursor.execute("SELECT Patient_ID FROM Patients WHERE Username=%s", (username,))
    result = cursor.fetchone()
    if not result:
        return None
    if isinstance(result, dict):
        return result.get("Patient_ID")
    return result[0]


def fetch_patient_appointments(patient_id):
    """Fetch all appointments for the given patient with doctor details."""
    query = """
        SELECT
            a.Appointment_ID,
            d.Doctor_Name,
            d.Department,
            a.Appointment_Date,
            a.Time_Slot,
            a.Status
        FROM Appointments AS a
        INNER JOIN Doctors AS d
            ON a.Doctor_ID = d.Doctor_ID
        WHERE a.Patient_ID = %s
        ORDER BY a.Appointment_Date, a.Time_Slot
    """
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(query, (patient_id,))
        rows = cursor.fetchall()
        return rows
    except mysql.connector.Error as err:
        raise RuntimeError(f"Unable to load appointments: {err}") from err
    finally:
        cursor.close()
        conn.close()


def parse_time_slots(raw_slots):
    """Convert a semicolon/comma separated availability string into a clean list."""
    if not raw_slots:
        return []
    return [slot.strip() for slot in str(raw_slots).replace(";", ",").split(",") if slot.strip()]


def populate_treeview(tree, username):
    """Populate the Treeview with appointments for the logged-in patient."""
    for item in tree.get_children():
        tree.delete(item)

    if not username or not username.strip():
        messagebox.showwarning("Validation Error", "Username is missing.")
        return

    try:
        conn = connect_db()
        cursor = conn.cursor()

        patient_id = fetch_patient_id(cursor, username.strip())
        if patient_id is None:
            messagebox.showerror("Error", "Patient not found for the current username.")
            cursor.close()
            conn.close()
            return

        cursor.execute(
            """
            SELECT
                a.Appointment_ID,
                d.Doctor_Name,
                d.Department,
                a.Appointment_Date,
                a.Time_Slot,
                a.Status
            FROM Appointments AS a
            INNER JOIN Doctors AS d
                ON a.Doctor_ID = d.Doctor_ID
            WHERE a.Patient_ID = %s
            ORDER BY a.Appointment_Date, a.Time_Slot
            """,
            (patient_id,),
        )
        rows = cursor.fetchall()

        for row in rows:
            tree.insert("", "end", values=row)

    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Unable to load appointments: {err}")
    finally:
        if "cursor" in locals():
            cursor.close()
        if "conn" in locals():
            conn.close()


def get_selected_appointment(tree):
    """Return the selected appointment ID or None if nothing is selected."""
    selected_items = tree.selection()
    if not selected_items:
        messagebox.showwarning("Selection Required", "Please select an appointment first.")
        return None

    values = tree.item(selected_items[0], "values")
    if not values:
        return None
    return values[0]


def cancel_selected_appointment(tree, username, root):
    """Cancel the selected appointment after confirmation."""
    appointment_id = get_selected_appointment(tree)
    if appointment_id is None:
        return

    try:
        conn = connect_db()
        cursor = conn.cursor(dictionary=True)

        patient_id = fetch_patient_id(cursor, username.strip())
        if patient_id is None:
            messagebox.showerror("Error", "Patient not found for the current username.")
            return

        cursor.execute(
            """
            SELECT Appointment_ID, Doctor_ID, Appointment_Date, Time_Slot, Status
            FROM Appointments
            WHERE Appointment_ID = %s AND Patient_ID = %s
            """,
            (appointment_id, patient_id),
        )
        appointment = cursor.fetchone()

        if not appointment:
            messagebox.showerror("Error", "The selected appointment could not be found.")
            return

        if appointment["Status"] == "Cancelled":
            messagebox.showinfo("Already Cancelled", "This appointment is already cancelled.")
            return

        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            f"Cancel appointment on {appointment['Appointment_Date']} at {appointment['Time_Slot']}?",
        )
        if not confirm:
            return

        cursor.execute(
            "UPDATE Appointments SET Status = %s WHERE Appointment_ID = %s AND Patient_ID = %s",
            ("Cancelled", appointment_id, patient_id),
        )
        conn.commit()
        messagebox.showinfo("Success", "Appointment cancelled successfully.")
        populate_treeview(tree, username)

    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Unable to cancel appointment: {err}")
    finally:
        if "cursor" in locals():
            cursor.close()
        if "conn" in locals():
            conn.close()


def reschedule_selected_appointment(tree, username, root):
    """Open a dialog to reschedule the selected appointment."""
    appointment_id = get_selected_appointment(tree)
    if appointment_id is None:
        return

    try:
        conn = connect_db()
        cursor = conn.cursor(dictionary=True)

        patient_id = fetch_patient_id(cursor, username.strip())
        if patient_id is None:
            messagebox.showerror("Error", "Patient not found for the current username.")
            return

        cursor.execute(
            """
            SELECT a.Appointment_ID, a.Appointment_Date, a.Time_Slot, a.Status,
                   d.Doctor_Name, d.Department, d.Available_Time
            FROM Appointments AS a
            INNER JOIN Doctors AS d ON a.Doctor_ID = d.Doctor_ID
            WHERE a.Appointment_ID = %s AND a.Patient_ID = %s
            """,
            (appointment_id, patient_id),
        )
        appointment = cursor.fetchone()

        if not appointment:
            messagebox.showerror("Error", "The selected appointment could not be found.")
            return

        if appointment["Status"] == "Cancelled":
            messagebox.showinfo("Already Cancelled", "This appointment is already cancelled.")
            return

        available_slots = parse_time_slots(appointment.get("Available_Time"))
        if not available_slots:
            messagebox.showwarning("No Time Slots", "No available time slots were found for this doctor.")
            return

        dialog = tk.Toplevel(root)
        dialog.title("Reschedule Appointment")
        
        dialog.resizable(False, False)
        dialog.transient(root)
        dialog.grab_set()
        dialog.configure(bg="#f4f7fb")

        tk.Label(
            dialog,
            text="Reschedule Appointment",
            font=("Segoe UI", 16, "bold"),
            bg="#f4f7fb",
            fg="#1f4e79",
        ).pack(pady=(16, 8))

        detail_text = (
            f"Doctor: {appointment['Doctor_Name']}\n"
            f"Department: {appointment['Department']}\n"
            f"Current date: {appointment['Appointment_Date']}\n"
            f"Current slot: {appointment['Time_Slot']}"
        )
        tk.Label(dialog, text=detail_text, justify="left", bg="#f4f7fb", fg="#333333").pack(pady=8)

        form_frame = ttk.Frame(dialog, padding=10)
        form_frame.pack(fill="x", padx=16, pady=8)

        ttk.Label(form_frame, text="New Date (YYYY-MM-DD):").grid(row=0, column=0, sticky="w", pady=6)
        date_var = tk.StringVar(value=appointment["Appointment_Date"])
        ttk.Entry(form_frame, textvariable=date_var, width=24).grid(row=0, column=1, sticky="w", pady=6)

        ttk.Label(form_frame, text="New Time Slot:").grid(row=1, column=0, sticky="w", pady=6)
        slot_var = tk.StringVar(value=appointment["Time_Slot"])
        slot_combo = ttk.Combobox(form_frame, textvariable=slot_var, values=available_slots, state="readonly", width=22)
        slot_combo.grid(row=1, column=1, sticky="w", pady=6)

        def save_reschedule():
            new_date = date_var.get().strip()
            new_slot = slot_var.get().strip()

            if not new_date:
                messagebox.showwarning("Validation Error", "Please enter a new appointment date.", parent=dialog)
                return

            if not new_slot:
                messagebox.showwarning("Validation Error", "Please select a new time slot.", parent=dialog)
                return

            try:
                datetime.strptime(new_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Validation Error", "Please enter the date in YYYY-MM-DD format.", parent=dialog)
                return
            dialog.grab_release()
            confirm = messagebox.askyesno(
                "Confirm Reschedule",
                f"Reschedule this appointment to {new_date} at {new_slot}?",
                parent=dialog,
            )
            dialog.grab_set()

            if not confirm:
                return    

            

            save_conn = None
            try:
                save_conn = connect_db()
                save_cursor = save_conn.cursor()
                save_cursor.execute(
                    """
                    UPDATE Appointments
                    SET Appointment_Date = %s, Time_Slot = %s, Status = %s
                    WHERE Appointment_ID = %s AND Patient_ID = %s
                    """,
                    (new_date, new_slot, "Rescheduled", appointment_id, patient_id),
                )
                save_conn.commit()
                save_cursor.close()
                messagebox.showinfo("Success", "Appointment rescheduled successfully.", parent=dialog)
                populate_treeview(tree, username)
                dialog.destroy()
            except mysql.connector.Error as db_err:
                messagebox.showerror("Database Error", f"Unable to reschedule appointment: {db_err}", parent=dialog)
            finally:
                if save_conn is not None and save_conn.is_connected():
                    save_conn.close()
        ttk.Button(dialog, text="Save Changes", command=save_reschedule, width=16, style="Green.TButton").pack(pady=(10, 16))
        dialog.update_idletasks()
        req_width = dialog.winfo_reqwidth()
        req_height = dialog.winfo_reqheight()
        dialog.geometry(f"{req_width}x{req_height}")

    finally:
        if "cursor" in locals() and cursor is not None:
            cursor.close()
        if "conn" in locals() and conn is not None:
            conn.close()

def show_appointments(username):
    """Open a professional window to display the logged-in patient's appointments."""
    if not username or not username.strip():
        messagebox.showwarning("Validation Error", "Username is missing.")
        return

    root = tk.Toplevel()
    register_window(root)
    root.title("View Appointments")
    root.geometry("980x520")
    root.minsize(900, 480)
    root.configure(bg="#f4f7fb")

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), background="#f4f7fb")
    style.configure("Header.TLabel", font=("Segoe UI", 11, "bold"), background="#f4f7fb")
    style.configure("TButton", font=("Segoe UI", 10, "bold"))
    style.configure("Treeview", font=("Segoe UI", 10), rowheight=24)
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    style.configure("Blue.TButton", font=("Segoe UI", 10, "bold"), background="#2f80ed", foreground="white")
    style.map("Blue.TButton", background=[("active", "#1c5fc4")])
    style.configure("Red.TButton", font=("Segoe UI", 10, "bold"), background="#e55353", foreground="white")
    style.map("Red.TButton", background=[("active", "#c94444")])
    style.configure("Green.TButton", font=("Segoe UI", 10, "bold"), background="#2e8b57", foreground="white")
    style.map("Green.TButton", background=[("active", "#1f6b40")])
    style.configure("Gray.TButton", font=("Segoe UI", 10, "bold"), background="#6c757d", foreground="white")
    style.map("Gray.TButton", background=[("active", "#565e64")])

    main_frame = ttk.Frame(root, padding=20)
    main_frame.pack(fill="both", expand=True)

    ttk.Label(main_frame, text="My Appointments", style="Title.TLabel").grid(
        row=0, column=0, columnspan=4, sticky="w", pady=(0, 10)
    )

    ttk.Label(
        main_frame,
        text=f"Viewing appointments for: {username}",
        style="Header.TLabel",
    ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 12))

    columns = (
        "Appointment ID",
        "Doctor Name",
        "Department",
        "Appointment Date",
        "Time Slot",
        "Status",
    )

    tree = ttk.Treeview(main_frame, columns=columns, show="headings", height=14)
    tree.grid(row=2, column=0, columnspan=4, sticky="nsew", pady=(0, 12))

    for col in columns:
        tree.heading(col, text=col)

    tree.column("Appointment ID", width=110, anchor="center")
    tree.column("Doctor Name", width=180, anchor="w")
    tree.column("Department", width=170, anchor="w")
    tree.column("Appointment Date", width=140, anchor="center")
    tree.column("Time Slot", width=120, anchor="center")
    tree.column("Status", width=120, anchor="center")

    scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=tree.yview)
    scrollbar.grid(row=2, column=4, sticky="ns")
    tree.configure(yscrollcommand=scrollbar.set)

    button_frame = ttk.Frame(main_frame)
    button_frame.grid(row=3, column=0, columnspan=4, sticky="e", pady=(4, 0))

    ttk.Button(button_frame, text="Refresh", command=lambda: populate_treeview(tree, username), width=14, style="Blue.TButton").pack(side="left", padx=(0, 10))
    ttk.Button(button_frame, text="Cancel Appointment", command=lambda: cancel_selected_appointment(tree, username, root), width=20, style="Red.TButton").pack(side="left", padx=(0, 10))
    ttk.Button(button_frame, text="Reschedule Appointment", command=lambda: reschedule_selected_appointment(tree, username, root), width=22, style="Green.TButton").pack(side="left")
    ttk.Button(button_frame, text="Back", command=lambda: [root.destroy(), open_home(username)], width=14, style="Gray.TButton").pack(side="left", padx=(10, 0))
    main_frame.columnconfigure(0, weight=1)
    main_frame.rowconfigure(2, weight=1)

    populate_treeview(tree, username)
    


if __name__ == "__main__":
    show_appointments("demo_user")
