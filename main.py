import sys
import time
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def show_splash():
    """Show a splash screen while the app loads."""
    splash = tk.Tk()
    splash.overrideredirect(True)

    # Center on screen
    w, h = 500, 300
    sx = (splash.winfo_screenwidth() - w) // 2
    sy = (splash.winfo_screenheight() - h) // 2
    splash.geometry(f"{w}x{h}+{sx}+{sy}")

    splash.configure(bg="#1e1e1e")
    splash.attributes("-topmost", True)

    # Try to load splash image
    splash_img = None
    img_path = Path(__file__).parent / "app" / "assets" / "splash.png"
    if img_path.exists():
        try:
            splash_img = tk.PhotoImage(file=str(img_path))
            label = tk.Label(splash, image=splash_img, bg="#1e1e1e", bd=0)
            label.image = splash_img
            label.pack(expand=True, fill="both")
        except Exception:
            splash_img = None

    if splash_img is None:
        # Fallback: text-based splash
        tk.Label(
            splash, text="Convrr", font=("Arial", 36, "bold"),
            fg="white", bg="#1e1e1e"
        ).pack(expand=True)
        tk.Label(
            splash, text="Jupyter Notebook to PDF Converter",
            font=("Arial", 12), fg="#999999", bg="#1e1e1e"
        ).pack()
        tk.Label(
            splash, text="Yukleniyor...", font=("Arial", 10),
            fg="#666666", bg="#1e1e1e"
        ).pack(pady=20)

    splash.update()
    return splash


def main():
    splash = show_splash()

    # Import after splash is shown (heavy imports)
    from app.application import Application

    splash.destroy()

    app = Application()
    app.mainloop()


if __name__ == "__main__":
    main()
