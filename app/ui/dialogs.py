import customtkinter as ctk


def show_error(parent, title: str, message: str):
    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.geometry("400x150")
    dialog.resizable(False, False)
    dialog.grab_set()
    dialog.transient(parent)

    ctk.CTkLabel(
        dialog, text=title,
        font=ctk.CTkFont(size=14, weight="bold"), text_color="#e74c3c"
    ).pack(padx=20, pady=(20, 5))

    ctk.CTkLabel(
        dialog, text=message, font=ctk.CTkFont(size=12),
        wraplength=350, justify="center"
    ).pack(padx=20, pady=5)

    ctk.CTkButton(
        dialog, text="Tamam", command=dialog.destroy, width=100
    ).pack(pady=10)


def show_success(parent, title: str, message: str):
    dialog = ctk.CTkToplevel(parent)
    dialog.title(title)
    dialog.geometry("400x150")
    dialog.resizable(False, False)
    dialog.grab_set()
    dialog.transient(parent)

    ctk.CTkLabel(
        dialog, text=title,
        font=ctk.CTkFont(size=14, weight="bold"), text_color="#27ae60"
    ).pack(padx=20, pady=(20, 5))

    ctk.CTkLabel(
        dialog, text=message, font=ctk.CTkFont(size=12),
        wraplength=350, justify="center"
    ).pack(padx=20, pady=5)

    ctk.CTkButton(
        dialog, text="Tamam", command=dialog.destroy, width=100
    ).pack(pady=10)
