
import tkinter as tk
from profile import show_profile
from tkinter import messagebox
from window_manager import close_session_windows, register_window


def open_home(username: str) -> None:
    """Open a professional Home page as a Toplevel window.

    The Home page uses a clean layout and exposes buttons for:
      - Book Appointment
      - View Appointments
      - Patient Profile
      - Logout

    Each action is implemented as its own function. The page is designed
    to be connected later to `appointment.py` and `view_appointments.py`.
    """
    print("Home opened")
    home = tk.Toplevel()
    home.title("Mahesh Multispeciality Hospital")
    home.geometry("640x420")
    home.resizable(False, False)
    home.configure(bg="#f4f7fb")
    register_window(home)

    # Top header
    header_frame = tk.Frame(home, bg="#1f4e79", height=80)
    header_frame.pack(fill="x")

    hospital_label = tk.Label(
        header_frame,
        text="Welcome to Mahesh Multispeciality Hospital",
        font=("Helvetica", 16, "bold"),
        bg="#1f4e79",
        fg="#ffffff",
        pady=18,
    )
    hospital_label.pack()

    # Sub-header showing logged-in username
    user_frame = tk.Frame(home, bg="#f4f7fb", pady=12)
    user_frame.pack(fill="x")

    user_label = tk.Label(
        user_frame,
        text=f"Logged in as: {username}",
        font=("Arial", 11),
        bg="#f4f7fb",
        fg="#333333",
    )
    user_label.pack(anchor="e", padx=18)

    # Main content frame
    content = tk.Frame(home, bg="#f4f7fb", padx=20, pady=8)
    content.pack(fill="both", expand=True)

    # Left panel: quick actions
    actions = tk.Frame(content, bg="#ffffff", bd=1, relief="flat", padx=16, pady=16)
    actions.place(relx=0.05, rely=0.05, relwidth=0.4, relheight=0.8)

    tk.Label(actions, text="Quick Actions", font=("Arial", 14, "bold"), bg="#ffffff").pack(pady=(0, 12))

    # Button styles
    btn_cfg = {"font": ("Arial", 11), "width": 22, "height": 1, "bd": 0}

    def book_appointment():
        home.destroy()
        """Placeholder for booking an appointment. Connect to `appointment.py` later."""
        try:
            # Try to import a future module if available
            from appointment import open_booking  # type: ignore

            open_booking(username)
        except Exception:
            pass

    def view_appointments():
        """Placeholder to view appointments. Connect to `view_appointments.py` later."""
        try:
            from view_appointments import show_appointments  # type: ignore

            show_appointments(username)
        except Exception:
            messagebox.showinfo("View Appointments", "View Appointments feature not implemented yet.")

    def patient_profile():
        home.destroy()
        show_profile(username)

    def logout():
        """Logout handler: confirm and return to the login window."""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if not confirm:
            return

        close_session_windows(exclude=None)
        if home.winfo_exists():
            home.destroy()

        from login import show_login_window
        show_login_window()

    # Action buttons
    tk.Button(actions, text="Book Appointment", bg="#2e8b57", fg="#ffffff", command=book_appointment, **btn_cfg).pack(pady=8)
    tk.Button(actions, text="View Appointments", bg="#2f80ed", fg="#ffffff", command=view_appointments, **btn_cfg).pack(pady=8)
    tk.Button(actions, text="Patient Profile", bg="#2f80ed", fg="#ffffff", command=patient_profile, **btn_cfg).pack(pady=8)
    tk.Button(actions, text="Logout", bg="#e55353", fg="#ffffff", command=logout, **btn_cfg).pack(pady=14)

    # Right panel: informational area / upcoming appointments placeholder
    info_panel = tk.Frame(content, bg="#ffffff", bd=1, padx=16, pady=16)
    info_panel.place(relx=0.5, rely=0.05, relwidth=0.43, relheight=0.8)

    tk.Label(info_panel, text="Upcoming Appointments", font=("Arial", 13, "bold"), bg="#ffffff").pack(anchor="w")

    upcoming = tk.Label(info_panel, text="No upcoming appointments.", font=("Arial", 11), bg="#ffffff", fg="#666666")
    upcoming.pack(pady=(12, 0), anchor="w")

    # Make sure the Home window is modal-like in behavior until closed
    


