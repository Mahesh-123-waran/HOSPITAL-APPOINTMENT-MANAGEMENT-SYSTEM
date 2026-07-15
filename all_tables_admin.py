"""
all_tables_admin.py
--------------------
Admin feature: shows EVERY table from `mahesh_multispeciality_hospital`
DB, each in its own tab (Notebook page), with a "Download CSV" button
on each tab that exports that table's currently loaded rows.

USAGE (from admin_home.py):
    from all_tables_admin import open_all_tables_window
    open_all_tables_window(parent)   # parent = your admin_home Tk/Toplevel window

Requires: mysql-connector-python (same as rest of project)
"""

import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import mysql.connector


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "mahesh_multispeciality_hospital",
}


def get_connection():
    # Fresh connection per call — matches existing project pattern
    return mysql.connector.connect(**DB_CONFIG)


def get_all_table_names():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return tables


def fetch_table_data(table_name):
    conn = get_connection()
    cursor = conn.cursor()
    # table names come only from SHOW TABLES (trusted, not user input) — safe to format
    cursor.execute(f"SELECT * FROM `{table_name}`")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    cursor.close()
    conn.close()
    return columns, rows


def download_table_csv(table_name, columns, rows):
    if not rows:
        messagebox.showinfo("No Data", f"'{table_name}' table la data illa.")
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        initialfile=f"{table_name}.csv",
        filetypes=[("CSV files", "*.csv")],
        title=f"Save {table_name} as CSV",
    )
    if not file_path:
        return  # user cancelled

    try:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)
        messagebox.showinfo("Downloaded", f"'{table_name}' saved:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed:\n{e}")


def build_table_tab(notebook, table_name):
    tab = tk.Frame(notebook, bg="#f4f7fb")
    notebook.add(tab, text=table_name)

    columns, rows = fetch_table_data(table_name)

    # --- Treeview with scrollbars ---
    tree_frame = tk.Frame(tab, bg="#f4f7fb")
    tree_frame.pack(fill="both", expand=True, padx=10, pady=(10, 5))

    tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="w")

    for row in rows:
        tree.insert("", "end", values=row)

    vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    # --- Download button (bottom of this tab) ---
    btn_frame = tk.Frame(tab, bg="#f4f7fb")
    btn_frame.pack(fill="x", padx=10, pady=(0, 10))

    download_btn = tk.Button(
        btn_frame,
        text=f"Download {table_name} (CSV)",
        bg="#2f80ed",
        fg="white",
        relief="flat",
        cursor="hand2",
        command=lambda: download_table_csv(table_name, columns, rows),
    )
    download_btn.pack(side="right")


def open_all_tables_window(parent):
    win = tk.Toplevel(parent)
    win.title("All Tables — Mahesh Multispeciality Hospital")
    win.geometry("900x550")
    win.configure(bg="#f4f7fb")

    header = tk.Label(
        win,
        text="All Database Tables",
        bg="#1f4e79",
        fg="white",
        font=("Arial", 14, "bold"),
        pady=10,
    )
    header.pack(fill="x")

    notebook = ttk.Notebook(win)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    try:
        tables = get_all_table_names()
    except Exception as e:
        messagebox.showerror("DB Error", f"Tables load aagala:\n{e}")
        win.destroy()
        return

    if not tables:
        messagebox.showinfo("Empty", "Database la tables edhuvum illa.")
        win.destroy()
        return

    for table_name in tables:
        build_table_tab(notebook, table_name)
