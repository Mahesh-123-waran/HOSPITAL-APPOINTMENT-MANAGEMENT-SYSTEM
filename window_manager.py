import tkinter as tk

_registered_windows = []


def register_window(window: tk.Tk | tk.Toplevel) -> None:
    """Track a child window so it can be closed during logout."""
    if window is not None and window not in _registered_windows:
        _registered_windows.append(window)


def close_session_windows(exclude=None) -> None:
    """Destroy all tracked child windows except the provided one."""
    for window in list(_registered_windows):
        if window is exclude:
            continue
        if window is not None and window.winfo_exists():
            window.destroy()
    _registered_windows[:] = [w for w in _registered_windows if w is exclude or not (w is not None and w.winfo_exists())]
