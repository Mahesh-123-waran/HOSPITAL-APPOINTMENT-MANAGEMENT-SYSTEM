"""
profile.py

Patient Profile Module for Mahesh Multispeciality Hospital
Appointment System.

Features:
    - show_profile(username): Fetches and displays a patient's
      profile using their Username.
    - Edit Profile: Allows editing Name, Age and Phone only.
    - Patient_ID and Username remain read-only at all times.
    - Save Changes: Updates the database using parameterized queries.
    - Back button: Returns to the Home screen.
    - Proper error handling for DB connection and query failures.

Requirements:
    pip install mysql-connector-python
"""

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from window_manager import register_window




# ---------------------------------------------------------------------------
# Database Configuration
# ---------------------------------------------------------------------------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",          # <-- change to your MySQL username
    "password": "",          # <-- change to your MySQL password
    "database": "mahesh_multispeciality_hospital"
}


def get_db_connection():
    """
    Creates and returns a new MySQL database connection.
    Raises mysql.connector.Error if connection fails.
    """
    return mysql.connector.connect(**DB_CONFIG)


# ---------------------------------------------------------------------------
# Home Screen Placeholder
# ---------------------------------------------------------------------------



# ---------------------------------------------------------------------------
# Main Profile Function
# ---------------------------------------------------------------------------
def show_profile(username):
    """
    Fetches the patient's profile using the given username and
    displays it in a professional Tkinter window.

    Parameters:
        username (str): The logged-in patient's username.
    """

    # -------------------------------------------------------------
    # Fetch Patient Data
    # -------------------------------------------------------------
    connection = None
    patient_data = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT Patient_ID, Name, Age, Gender, Phone, Username
            FROM Patients
            WHERE Username = %s
        """
        cursor.execute(query, (username,))
        patient_data = cursor.fetchone()
        cursor.close()

    except Error as e:
        messagebox.showerror("Database Error", f"Failed to fetch profile:\n{e}")
        return
    finally:
        if connection is not None and connection.is_connected():
            connection.close()

    if not patient_data:
        messagebox.showerror("Profile Not Found",
                              f"No patient found with username '{username}'.")
        return

    # -------------------------------------------------------------
    # Build the Profile Window
    # -------------------------------------------------------------
    root = tk.Toplevel()
    register_window(root)
    root.title("Patient Profile - Mahesh Multispeciality Hospital")
    root.geometry("480x520")
    root.resizable(False, False)
    root.configure(bg="#f4f7fb")

    # ---- Color / Font constants ----
    HEADER_BG = "#1f4e79"
    HEADER_FG = "#ffffff"
    CARD_BG = "#ffffff"
    LABEL_FG = "#333333"
    FONT_HEADER = ("Segoe UI", 18, "bold")
    FONT_SUB = ("Segoe UI", 10)
    FONT_LABEL = ("Segoe UI", 11, "bold")
    FONT_VALUE = ("Segoe UI", 11)
    FONT_BTN = ("Segoe UI", 10, "bold")

    # ---- Header ----
    header_frame = tk.Frame(root, bg=HEADER_BG, height=90)
    header_frame.pack(fill="x", side="top")

    tk.Label(
        header_frame, text="Patient Profile",
        font=FONT_HEADER, bg=HEADER_BG, fg=HEADER_FG
    ).pack(pady=(15, 0))

    tk.Label(
        header_frame, text="Mahesh Multispeciality Hospital",
        font=FONT_SUB, bg=HEADER_BG, fg="#d9e6f2"
    ).pack()

    # ---- Card container for profile fields ----
    card_frame = tk.Frame(root, bg=CARD_BG, bd=1, relief="solid")
    card_frame.pack(padx=25, pady=25, fill="both", expand=True)

    fields_frame = tk.Frame(card_frame, bg=CARD_BG)
    fields_frame.pack(padx=25, pady=25, fill="both", expand=True)

    # Tkinter variables bound to entry widgets
    var_patient_id = tk.StringVar(value=str(patient_data["Patient_ID"]))
    var_name = tk.StringVar(value=patient_data["Name"])
    var_age = tk.StringVar(value=str(patient_data["Age"]))
    var_gender = tk.StringVar(value=patient_data["Gender"])
    var_phone = tk.StringVar(value=patient_data["Phone"])
    var_username = tk.StringVar(value=patient_data["Username"])

    def make_field_row(row_index, label_text, variable, readonly=True, is_combo=False):
        """Creates a label + entry row inside fields_frame."""
        tk.Label(
            fields_frame, text=label_text, font=FONT_LABEL,
            bg=CARD_BG, fg=LABEL_FG, anchor="w"
        ).grid(row=row_index, column=0, sticky="w", pady=10, padx=(0, 15))

        state = "readonly" if readonly else "normal"

        if is_combo:
            widget = ttk.Combobox(
                fields_frame, textvariable=variable,
                values=["Male", "Female", "Other"],
                font=FONT_VALUE, width=25, state=state
            )
        else:
            widget = tk.Entry(
                fields_frame, textvariable=variable,
                font=FONT_VALUE, width=27,
                state=state, disabledforeground="#000000",
                relief="solid", bd=1
            )
            # Ensure readonly entries look non-editable but readable
            if readonly:
                widget.config(state="readonly", readonlybackground="#f0f0f0")

        widget.grid(row=row_index, column=1, sticky="w", pady=10)
        return widget

    # Create rows - all start read-only
    entry_patient_id = make_field_row(0, "Patient ID:", var_patient_id, readonly=True)
    entry_name = make_field_row(1, "Name:", var_name, readonly=True)
    entry_age = make_field_row(2, "Age:", var_age, readonly=True)
    entry_gender = make_field_row(3, "Gender:", var_gender, readonly=True, is_combo=True)
    entry_phone = make_field_row(4, "Phone:", var_phone, readonly=True)
    entry_username = make_field_row(5, "Username:", var_username, readonly=True)

    # Note: Gender is displayed read-only always (not part of editable fields
    # per requirements: only Name, Age, Phone are editable).

    # ---- Button Frame ----
    button_frame = tk.Frame(root, bg="#f4f7fb")
    button_frame.pack(pady=(0, 20))

    def enable_edit_mode():
        """Enable editing for Name, Age and Phone only."""
        entry_name.config(state="normal")
        entry_age.config(state="normal")
        entry_phone.config(state="normal")

        edit_btn.config(state="disabled")
        save_btn.config(state="normal")

    def validate_inputs():
        """Validates editable fields before saving."""
        name = var_name.get().strip()
        age_str = var_age.get().strip()
        phone = var_phone.get().strip()

        if not name:
            messagebox.showwarning("Validation Error", "Name cannot be empty.")
            return None

        if not age_str.isdigit() or not (0 < int(age_str) < 150):
            messagebox.showwarning("Validation Error", "Please enter a valid age.")
            return None

        if not phone:
            messagebox.showwarning("Validation Error", "Phone number cannot be empty.")
            return None

        return name, int(age_str), phone

    def save_changes():
        """Validates and saves updated Name, Age, Phone to the database."""
        validated = validate_inputs()
        if not validated:
            return

        name, age, phone = validated
        conn = None

        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            update_query = """
                UPDATE Patients
                SET Name = %s, Age = %s, Phone = %s
                WHERE Username = %s
            """
            cursor.execute(update_query, (name, age, phone, username))
            conn.commit()
            cursor.close()

            messagebox.showinfo("Success", "Profile updated successfully.")

            # Return fields to read-only state
            entry_name.config(state="readonly")
            entry_age.config(state="readonly")
            entry_phone.config(state="readonly")

            edit_btn.config(state="normal")
            save_btn.config(state="disabled")

        except Error as e:
            messagebox.showerror("Database Error", f"Failed to update profile:\n{e}")
        finally:
            if conn is not None and conn.is_connected():
                conn.close()

    def go_back():
        from home import open_home
        root.destroy()
        open_home(username)

    edit_btn = tk.Button(
        button_frame, text="Edit Profile", font=FONT_BTN,
        bg="#2f80ed", fg="white", activebackground="#1c5fc4",
        width=14, relief="flat", cursor="hand2",
        command=enable_edit_mode
    )
    edit_btn.grid(row=0, column=0, padx=8)

    save_btn = tk.Button(
        button_frame, text="Save Changes", font=FONT_BTN,
        bg="#2e8b57", fg="white", activebackground="#1f6b40",
        width=14, relief="flat", cursor="hand2",
        state="disabled",
        command=save_changes
    )
    save_btn.grid(row=0, column=1, padx=8)

    back_btn = tk.Button(
        button_frame, text="Back to Home", font=FONT_BTN,
        bg="#6c757d", fg="white", activebackground="#565e64",
        width=14, relief="flat", cursor="hand2",
        command=go_back
    )
    back_btn.grid(row=0, column=2, padx=8)

    


# ---------------------------------------------------------------------------
# Standalone Test Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Replace "test_user" with an actual username from your Patients table
    # to test this module independently.
    show_profile("test_user")