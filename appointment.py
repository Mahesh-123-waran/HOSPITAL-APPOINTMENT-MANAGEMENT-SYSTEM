import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from window_manager import register_window
from view_appointments import show_appointments

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital",
}


def connect_db():
    return mysql.connector.connect(**DB_CONFIG)


def open_booking(username):
    print("Username:", username)
    root = tk.Toplevel()
    register_window(root)
    root.title("Hospital Appointment Booking")
    root.geometry("650x500")
    root.resizable(False, False)
    root.configure(bg="#f4f7fb")

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TLabel", font=("Segoe UI", 10), background="#f4f7fb")
    style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), background="#f4f7fb")
    style.configure("TButton", font=("Segoe UI", 10, "bold"))
    style.configure("TCombobox", font=("Segoe UI", 10))

    main_frame = ttk.Frame(root, padding=24)
    main_frame.pack(fill="both", expand=True)

    ttk.Label(main_frame, text="Book an Appointment", style="Title.TLabel").grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 20)
    )

    ttk.Label(main_frame, text="Patient Username:").grid(row=1, column=0, sticky="w", pady=8)
    patient_var = tk.StringVar(value=username)
    ttk.Entry(main_frame, textvariable=patient_var, state="readonly", width=35).grid(
        row=1, column=1, sticky="w", pady=8
    )

    ttk.Label(main_frame, text="Select Doctor:").grid(row=2, column=0, sticky="w", pady=8)
    doctor_var = tk.StringVar()
    doctor_combo = ttk.Combobox(main_frame, textvariable=doctor_var, state="readonly", width=32)
    doctor_combo.grid(row=2, column=1, sticky="w", pady=8)

    ttk.Label(main_frame, text="Department:").grid(row=3, column=0, sticky="w", pady=8)
    dept_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=dept_var, state="readonly", width=35).grid(
        row=3, column=1, sticky="w", pady=8
    )

    ttk.Label(main_frame, text="Available Time:").grid(row=4, column=0, sticky="w", pady=8)
    available_time_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=available_time_var, state="readonly", width=35).grid(
        row=4, column=1, sticky="w", pady=8
    )

    ttk.Label(main_frame, text="Appointment Date:").grid(row=5, column=0, sticky="w", pady=8)
    date_var = tk.StringVar()
    ttk.Entry(main_frame, textvariable=date_var, width=35).grid(row=5, column=1, sticky="w", pady=8)

    ttk.Label(main_frame, text="Time Slot:").grid(row=6, column=0, sticky="w", pady=8)
    time_slot_var = tk.StringVar()
    time_slot_combo = ttk.Combobox(main_frame, textvariable=time_slot_var, state="readonly", width=32)
    time_slot_combo.grid(row=6, column=1, sticky="w", pady=8)

    selected_doctor_id = None

    def load_doctors():
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute("SELECT Doctor_Name FROM Doctors ORDER BY Doctor_Name")
            doctors = [row[0] for row in cursor.fetchall()]
            doctor_combo["values"] = doctors
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Unable to load doctors: {err}")

    def on_doctor_selected(event=None):
        print("Doctor Selected:", doctor_var.get())
        nonlocal selected_doctor_id
        selected_doctor = doctor_var.get().strip()
        if not selected_doctor:
            dept_var.set("")
            available_time_var.set("")
            time_slot_combo["values"] = []
            time_slot_var.set("")
            selected_doctor_id = None
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT Doctor_ID, Department, Available_Time FROM Doctors WHERE Doctor_Name=%s",
                (selected_doctor,),
            )
            result = cursor.fetchone()
            print("Database Result:", result) 
            if result:
                selected_doctor_id = result[0]
                dept_var.set(result[1] or "")
                available_time_value = result[2] or ""
                available_time_var.set(available_time_value)

                if available_time_value:
                    slots = [slot.strip() for slot in str(available_time_value).replace(";", ",").split(",") if slot.strip()]
                    time_slot_combo["values"] = slots
                else:
                    time_slot_combo["values"] = []
                time_slot_var.set("")
            else:
                selected_doctor_id = None
                dept_var.set("")
                available_time_var.set("")
                time_slot_combo["values"] = []
                time_slot_var.set("")
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Unable to load doctor details: {err}")

    def book_appointment():
        if not username.strip():
            messagebox.showwarning("Validation Error", "Username is missing.")
            return

        if not doctor_var.get().strip():
            messagebox.showwarning("Validation Error", "Please select a doctor.")
            return

        if not date_var.get().strip():
            messagebox.showwarning("Validation Error", "Please enter an appointment date.")
            return

        if not time_slot_var.get().strip():
            messagebox.showwarning("Validation Error", "Please select a time slot.")
            return

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT Patient_ID FROM Patients WHERE Username=%s",
                (username,),
            )
            patient_result = cursor.fetchone()

            if not patient_result:
                messagebox.showerror("Error", "Patient not found for the logged-in username.")
                cursor.close()
                conn.close()
                return

            patient_id = patient_result[0]

            cursor.execute(
                "INSERT INTO Appointments (Patient_ID, Doctor_ID, Appointment_Date, Time_Slot, Status) VALUES (%s, %s, %s, %s, %s)",
                (patient_id, selected_doctor_id, date_var.get().strip(), time_slot_var.get().strip(), "Booked"),
            )
            conn.commit()

            messagebox.showinfo("Success", "Appointment booked successfully!")

            cursor.close()
            conn.close()

            root.destroy()
            show_appointments(username)
            
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Unable to book appointment: {err}")

    doctor_combo.bind("<<ComboboxSelected>>", on_doctor_selected)
    load_doctors()

    style.configure("Green.TButton", font=("Segoe UI", 10, "bold"), background="#2e8b57", foreground="white")
    style.map("Green.TButton", background=[("active", "#1f6b40")])

    ttk.Button(
        main_frame,
        text="Book Appointment",
        command=book_appointment,
        width=22,
        style="Green.TButton",
    ).grid(row=7, column=0, columnspan=2, pady=(24, 0))
   


if __name__ == "__main__":
    open_booking("demo_user")
