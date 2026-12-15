import tkinter as tk
import os

class StickyNoteOverlay:
    def __init__(self, file_path="note.txt", bg="#E6AAF9", topbg = "#D98AF3", fontbg="#1F1F1F", topfontbg="#333333"):
        self.file_path = file_path
        self.last_modified = None
        self.BG = bg
        self.TOPBG = topbg
        self.FONTBG = fontbg
        self.TOPFONTBG = topfontbg

        self.root = tk.Tk()
        self.root.title("Sticky Note")            # Title shown on the taskbar
        self.root.overrideredirect(True)           # Borderless window
        self.root.attributes("-topmost", True)     # Always on top
        self.root.attributes("-alpha", 0.92)       # Slight transparency
        self.root.configure(bg=self.BG)       

        # Sticky-note yellow

        # --- Dynamic Top-Right Positioning ---
        width, height = 270, 270
        margin_right, margin_top = 15, 320
        screen_width = self.root.winfo_screenwidth()
        start_x = screen_width - width - margin_right
        start_y = margin_top
        self.root.geometry(f"{width}x{height}+{start_x}+{start_y}")

        # --- Top Header Bar (Drag, Minimize & Close) ---
        header = tk.Frame(self.root, bg=self.TOPBG, height=24)
        header.pack(fill="x", side="top")

        title = tk.Label(
            header, text=" 📌 Sticky Note", bg=self.TOPBG, fg=self.TOPFONTBG,
            font=("Segoe UI", 9, "bold")
        )
        title.pack(side="left", padx=4)

        close_btn = tk.Label(
            header, text="✕", bg=self.TOPBG, fg=self.TOPFONTBG,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        close_btn.pack(side="right", padx=6)
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())

        min_btn = tk.Label(
            header, text="—", bg=self.TOPBG, fg=self.TOPFONTBG,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        min_btn.pack(side="right", padx=4)
        min_btn.bind("<Button-1>", self.minimize_to_taskbar)

        # Re-apply borderless overlay when restored from taskbar
        self.root.bind("<Map>", self.restore_from_taskbar)

        for widget in (header, title):
            widget.bind("<ButtonPress-1>", self.start_move)
            widget.bind("<B1-Motion>", self.do_move)

        # --- Bottom Status / Resize Grip Bar ---
        bottom_bar = tk.Frame(self.root, bg=self.BG, height=16)
        bottom_bar.pack(fill="x", side="bottom")

        resize_grip = tk.Label(
            bottom_bar, text="◢", bg=self.BG, fg="#B5AD1B",
            font=("Segoe UI", 9), cursor="size_nw_se"
        )
        resize_grip.pack(side="right", padx=2)
        resize_grip.bind("<ButtonPress-1>", self.start_resize)
        resize_grip.bind("<B1-Motion>", self.do_resize)

        # --- Text Display Area ---
        self.text_area = tk.Text(
            self.root,
            bg=self.BG,
            fg=self.FONTBG,
            font=("Segoe UI", 11),
            bd=0,
            padx=12,
            pady=8,
            wrap="word",
            highlightthickness=0
        )
        self.text_area.pack(expand=True, fill="both")
        self.text_area.config(state="disabled")

        if not os.path.exists(self.file_path):
            with open(self.file_path, "w", encoding="utf-8") as f:
                f.write("Edit note.txt to update this sticky note!\n\n- Task 1\n- Task 2")

        self.watch_file()
        self.root.mainloop()

    # --- Minimize & Restore Logic ---
    def minimize_to_taskbar(self, event=None):
        self.root.overrideredirect(False)  # Temporarily allow OS window management
        self.root.iconify()                # Minimize to taskbar

    def restore_from_taskbar(self, event=None):
        if self.root.state() == "normal":
            self.root.overrideredirect(True)       # Re-hide title bar & borders
            self.root.attributes("-topmost", True) # Keep pinned on top

    # --- File Watcher ---
    def watch_file(self):
        try:
            current_mtime = os.path.getmtime(self.file_path)
            if current_mtime != self.last_modified:
                self.last_modified = current_mtime
                with open(self.file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                self.text_area.config(state="normal")
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert("1.0", content)
                self.text_area.config(state="disabled")
        except Exception as e:
            self.text_area.config(state="normal")
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", f"Error reading file:\n{e}")
            self.text_area.config(state="disabled")

        self.root.after(1000, self.watch_file)

    # --- Drag Window ---
    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        x = self.root.winfo_x() + (event.x - self.x)
        y = self.root.winfo_y() + (event.y - self.y)
        self.root.geometry(f"+{x}+{y}")

    # --- Resize Window ---
    def start_resize(self, event):
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.start_width = self.root.winfo_width()
        self.start_height = self.root.winfo_height()

    def do_resize(self, event):
        new_width = max(160, self.start_width + (event.x_root - self.start_x))
        new_height = max(120, self.start_height + (event.y_root - self.start_y))
        self.root.geometry(f"{new_width}x{new_height}")

if __name__ == "__main__":
    StickyNoteOverlay("note.txt")
