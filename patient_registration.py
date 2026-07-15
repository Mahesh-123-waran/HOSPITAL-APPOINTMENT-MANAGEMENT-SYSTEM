import tkinter as tk
from tkinter import messagebox
import mysql.connector
from window_manager import register_window

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital"
}


def open_registration():
    root = tk.Toplevel()
    register_window(root)
    root.title("Patient Registration")
    root.geometry("420x460")
    root.resizable(False, False)
    root.configure(bg="#f4f7fb")

    form_frame = tk.Frame(root, bg="#ffffff", padx=16, pady=16)
    form_frame.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(form_frame, text="Patient Registration", font=("Arial", 16, "bold"), bg="#ffffff").grid(
        row=0, column=0, columnspan=2, pady=(0, 14)
    )

    tk.Label(form_frame, text="Name", font=("Arial", 11), bg="#ffffff").grid(row=1, column=0, sticky="w", pady=6)
    name_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
    name_entry.grid(row=1, column=1, pady=6)

    tk.Label(form_frame, text="Age", font=("Arial", 11), bg="#ffffff").grid(row=2, column=0, sticky="w", pady=6)
    age_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
    age_entry.grid(row=2, column=1, pady=6)

    tk.Label(form_frame, text="Gender", font=("Arial", 11), bg="#ffffff").grid(row=3, column=0, sticky="w", pady=6)
    gender_var = tk.StringVar(value="Select")
    gender_menu = tk.OptionMenu(form_frame, gender_var, "Male", "Female", "Other")
    gender_menu.config(width=28, font=("Arial", 11))
    gender_menu.grid(row=3, column=1, pady=6)

    tk.Label(form_frame, text="Phone", font=("Arial", 11), bg="#ffffff").grid(row=4, column=0, sticky="w", pady=6)
    phone_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
    phone_entry.grid(row=4, column=1, pady=6)

    tk.Label(form_frame, text="Username", font=("Arial", 11), bg="#ffffff").grid(row=5, column=0, sticky="w", pady=6)
    username_entry = tk.Entry(form_frame, width=30, font=("Arial", 11))
    username_entry.grid(row=5, column=1, pady=6)

    tk.Label(form_frame, text="Password", font=("Arial", 11), bg="#ffffff").grid(row=6, column=0, sticky="w", pady=6)
    password_entry = tk.Entry(form_frame, width=30, font=("Arial", 11), show="*")
    password_entry.grid(row=6, column=1, pady=6)

    def clear_fields():
        name_entry.delete(0, tk.END)
        age_entry.delete(0, tk.END)
        gender_var.set("Select")
        phone_entry.delete(0, tk.END)
        username_entry.delete(0, tk.END)
        password_entry.delete(0, tk.END)

    def go_back_to_login():
        root.destroy()
        from login import show_login_window
        show_login_window()

    def register_patient():
        name = name_entry.get().strip()
        age = age_entry.get().strip()
        gender = gender_var.get().strip()
        phone = phone_entry.get().strip()
        username = username_entry.get().strip()
        password = password_entry.get().strip()

        if not all([name, age, gender, phone, username, password]) or gender == "Select":
            messagebox.showwarning("Validation Error", "Please fill in all fields.")
            return

        if not age.isdigit() or int(age) <= 0:
            messagebox.showwarning("Validation Error", "Please enter a valid age.")
            return

        connection = None
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            cursor = connection.cursor()

            insert_query = (
                "INSERT INTO Patients (Name, Age, Gender, Phone, Username, Password) "
                "VALUES (%s, %s, %s, %s, %s, %s)"
            )
            cursor.execute(insert_query, (name, int(age), gender, phone, username, password))
            connection.commit()
            cursor.close()

            messagebox.showinfo("Success", "Patient registered successfully. You can now login.")
            clear_fields()
            go_back_to_login()

        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if connection is not None and connection.is_connected():
                connection.close()

    register_button = tk.Button(
        form_frame, text="Register", font=("Arial", 12, "bold"),
        bg="#2e8b57", fg="#ffffff", width=26,
        relief="flat", cursor="hand2", command=register_patient,
    )
    register_button.grid(row=7, column=0, columnspan=2, pady=(18, 8))

    back_button = tk.Button(
        form_frame, text="Back to Login", font=("Arial", 10),
        bg="#6c757d", fg="#ffffff", width=26,
        relief="flat", cursor="hand2", command=go_back_to_login,
    )
    back_button.grid(row=8, column=0, columnspan=2)


if __name__ == "__main__":
    _test_root = tk.Tk()
    _test_root.withdraw()
    open_registration()
    _test_root.mainloop()
