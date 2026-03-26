import customtkinter as ctk


class StatusBar(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, height=40, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_propagate(False)

        self.status_label = ctk.CTkLabel(
            self, text="Hazir", anchor="w", font=ctk.CTkFont(size=12)
        )
        self.status_label.grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.progress_bar = ctk.CTkProgressBar(self, width=200, height=15)
        self.progress_bar.grid(row=0, column=1, padx=10, pady=5, sticky="e")
        self.progress_bar.set(0)
        self.progress_bar.grid_remove()

    def update_progress(self, current: int, total: int, message: str = ""):
        if total <= 0:
            return
        progress = current / total
        self.progress_bar.grid()
        self.progress_bar.set(progress)
        if message:
            self.status_label.configure(text=message)
        else:
            self.status_label.configure(text=f"{current}/{total} donusturuluyor...")

    def set_status(self, message: str):
        self.status_label.configure(text=message)

    def set_indeterminate(self, message: str = "Isleniyor..."):
        self.progress_bar.grid()
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()
        self.status_label.configure(text=message)

    def reset(self, message: str = "Hazir"):
        self.progress_bar.stop()
        self.progress_bar.configure(mode="determinate")
        self.progress_bar.set(0)
        self.progress_bar.grid_remove()
        self.status_label.configure(text=message)
