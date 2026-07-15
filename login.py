import tkinter as tk
from tkinter import messagebox
import mysql.connector
from home import open_home
from window_manager import close_session_windows, register_window

# ---------------- DATABASE ----------------

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital"
}


def connect_db():
    return mysql.connector.connect(**DB_CONFIG)


def verify_credentials(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    query = """
    SELECT * FROM Patients
    WHERE Username=%s AND Password=%s
    """

    cursor.execute(query, (username, password))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result

def verify_admin_credentials(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    query = """
    SELECT * FROM Admins
    WHERE Username=%s AND Password=%s
    """

    cursor.execute(query, (username, password))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result


# ---------------- HOME ----------------


def show_login_window():
    """Create or recreate the login window and reset the form."""
    global root

    close_session_windows()
    if root is not None and root.winfo_exists():
        root.destroy()

    root = tk.Tk()
    root.title("Hospital Login")
    root.geometry("400x400")
    root.resizable(False, False)
    root.configure(bg="#f4f7fb")

    tk.Label(
        root,
        text="Hospital Login",
        font=("Arial", 18, "bold"),
        bg="#f4f7fb",
        fg="#1f4e79"
    ).pack(pady=20)

    tk.Label(root, text="Username", bg="#f4f7fb", fg="#1f4e79").pack()

    global username_entry, password_entry
    username_entry = tk.Entry(root, width=30)
    username_entry.pack(pady=5)

    tk.Label(root, text="Password", bg="#f4f7fb", fg="#1f4e79").pack()

    password_entry = tk.Entry(root, show="*", width=30)
    password_entry.pack(pady=5)

    def go_to_register():
        root.withdraw()
        from register import open_registration
        open_registration()

    tk.Label(root, text="Not registered yet?", bg="#f4f7fb", font=("Arial", 9)).pack(pady=(8, 0))
    tk.Button(
        root, text="Register here", font=("Arial", 9, "underline"),
        bg="#f4f7fb", fg="#2f80ed", bd=0, cursor="hand2",
        activebackground="#f4f7fb", command=go_to_register
    ).pack()

    tk.Button(
        root,
        text="Login",
        width=15,
        bg="#2e8b57",
        fg="white",
        activebackground="#1f6b40",
        relief="flat",
        cursor="hand2",
        command=login
    ).pack(pady=20)

    global admin_var
    admin_var = tk.BooleanVar(master=root, value=False)
    tk.Checkbutton(root, text="Login as Admin", variable=admin_var, bg="#f4f7fb", fg="#1f4e79").pack(pady=(0, 10))

    register_window(root)
    root.mainloop()


# ---------------- LOGIN ----------------

def login():

    username = username_entry.get().strip()
    password = password_entry.get().strip()

    if username == "" or password == "":
        messagebox.showwarning(
            "Warning",
            "Enter Username and Password"
        )
        return

    try:
        if admin_var.get():
            result = verify_admin_credentials(username, password)

            if result:
                messagebox.showinfo("Success", "Admin Login Successful")
                root.withdraw()
                from admin_home import open_admin_home
                open_admin_home(username)
            else:
                messagebox.showerror("Error", "Invalid Admin Username or Password")
            return

        result = verify_credentials(username, password)

        if result:
            messagebox.showinfo(
                "Success",
                "Login Successful"
            )
            root.withdraw()
            open_home(username)

        else:
            messagebox.showerror(
                "Error",
                "Invalid Username or Password"
            )

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            str(err)
        )

# ---------------- UI ----------------

root = None
username_entry = None
password_entry = None

if __name__ == "__main__":
    show_login_window()


