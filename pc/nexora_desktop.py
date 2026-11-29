import platform
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from pathlib import Path

VERSION = "0.1.0"
BG = "#080808"
PANEL = "#171717"
PANEL_2 = "#202020"
BORDER = "#303030"
TEXT = "#e7e7e7"
MUTED = "#a0a0a0"
GREEN = "#22c55e"


class NexoraDesktop:
    def __init__(self, root):
        self.root = root
        self.root.title("NEXORA Desktop")
        self.root.configure(bg=BG)
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda _event: self.show_exit_hint())
        self.root.protocol("WM_DELETE_WINDOW", self.exit_desktop)

        self.workspace = Path.home() / "NEXORA"
        self.workspace.mkdir(exist_ok=True)

        self.build_topbar()
        self.build_desktop()
        self.build_bottom_panel()
        self.open_terminal()
        self.update_clock()

    def build_topbar(self):
        bar = tk.Frame(self.root, bg=PANEL, height=42,
                       highlightbackground=BORDER, highlightthickness=1)
        bar.pack(side="top", fill="x")
        bar.pack_propagate(False)

        controls = tk.Frame(bar, bg=PANEL)
        controls.pack(side="left", padx=(12, 16))
        for color, command in [
            ("#ef4444", self.exit_desktop),
            ("#eab308", self.minimize),
            ("#22c55e", self.toggle_fullscreen),
        ]:
            dot = tk.Canvas(controls, width=16, height=16, bg=PANEL,
                            highlightthickness=0)
            dot.pack(side="left", padx=4, pady=12)
            dot.create_oval(2, 2, 14, 14, fill=color, outline=color)
            dot.bind("<Button-1>", lambda _event, fn=command: fn())

        self.top_button(bar, "NEXORA", self.show_home, bold=True)
        self.top_button(bar, "Applications ▾", self.show_apps)
        self.top_button(bar, "Places ▾", self.show_places)
        self.top_button(bar, "Terminal ▾", self.open_terminal)

        right = tk.Frame(bar, bg=PANEL)
        right.pack(side="right", padx=16)
        tk.Label(right, text="●  Wi-Fi     ◖  Sound     ▰  Battery",
                 bg=PANEL, fg=TEXT, font=("Segoe UI", 9)).pack(side="left", padx=12)
        self.clock = tk.Label(right, text="", bg=PANEL, fg=TEXT,
                              font=("Segoe UI", 9))
        self.clock.pack(side="left")

    def top_button(self, parent, label, command, bold=False):
        tk.Button(parent, text=label, command=command, bg=PANEL, fg=TEXT,
                  activebackground=PANEL_2, activeforeground="white",
                  relief="flat", bd=0, padx=10,
                  font=("Segoe UI", 10, "bold" if bold else "normal")
                  ).pack(side="left", fill="y")

    def build_desktop(self):
        wallpaper = tk.Frame(self.root, bg=BG)
        wallpaper.pack(fill="both", expand=True)

        tk.Label(wallpaper, text="N E X O R A", bg=BG, fg="#c9c9c9",
                 font=("Georgia", 38)).place(relx=0.60, rely=0.20, anchor="center")
        tk.Label(wallpaper,
                 text="E X P L O R E   •   M A N A G E   •   C O N T R O L",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)
                 ).place(relx=0.60, rely=0.265, anchor="center")

        dock = tk.Frame(wallpaper, bg=BG)
        dock.place(x=18, y=24)
        items = [
            ("▣", "Home", self.show_home),
            (">_", "Terminal", self.open_terminal),
            ("▤", "Files", self.open_files),
            ("◷", "System Monitor", self.open_system),
            ("◎", "Network", self.open_network),
            ("⚙", "Settings", self.open_settings),
        ]
        for symbol, name, action in items:
            item = tk.Frame(dock, bg=BG)
            item.pack(anchor="w", pady=7)
            tk.Button(item, text=symbol, command=action, bg=BG, fg="#d8d8d8",
                      activebackground=PANEL_2, activeforeground="white",
                      relief="flat", font=("Segoe UI Symbol", 19), width=3).pack()
            tk.Label(item, text=name, bg=BG, fg=TEXT,
                     font=("Segoe UI", 8)).pack()

        self.window_area = tk.Frame(wallpaper, bg=BG)
        self.window_area.place(relx=0.60, rely=0.58, anchor="center",
                               relwidth=0.67, relheight=0.57)

    def build_bottom_panel(self):
        panel = tk.Frame(self.root, bg=PANEL, height=42,
                         highlightbackground=BORDER, highlightthickness=1)
        panel.pack(side="bottom", fill="x")
        panel.pack_propagate(False)
        tk.Label(panel, text="  NEXORA", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=12)
        tk.Label(panel, text="1     2", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left", padx=20)
        tk.Label(panel, text="NEXORA Desktop Environment",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(side="right", padx=16)

    def make_window(self, title):
        for child in self.window_area.winfo_children():
            child.destroy()
        frame = tk.Frame(self.window_area, bg="#0b0b0b",
                         highlightbackground="#414141", highlightthickness=1)
        frame.pack(fill="both", expand=True)
        titlebar = tk.Frame(frame, bg=PANEL, height=36)
        titlebar.pack(fill="x")
        titlebar.pack_propagate(False)
        tk.Label(titlebar, text="  " + title, bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 10)).pack(side="left", fill="y")
        tk.Button(titlebar, text="×", command=frame.destroy, bg=PANEL, fg=TEXT,
                  activebackground="#7f1d1d", relief="flat", width=4).pack(side="right")
        body = tk.Frame(frame, bg="#0b0b0b")
        body.pack(fill="both", expand=True, padx=14, pady=12)
        return body

    def open_terminal(self):
        body = self.make_window("NEXORA Terminal")
        output = tk.Text(body, bg="#050505", fg="#dddddd", insertbackground=TEXT,
                         relief="flat", font=("Consolas", 11), wrap="word")
        output.pack(fill="both", expand=True)
        output.insert("end", f"NEXORA {VERSION}\nType 'help' to see available commands.\n\n")
        output.configure(state="disabled")
        row = tk.Frame(body, bg="#050505")
        row.pack(fill="x")
        tk.Label(row, text="nex@NEXORA:~$ ", bg="#050505", fg=GREEN,
                 font=("Consolas", 11)).pack(side="left")
        entry = tk.Entry(row, bg="#050505", fg=TEXT, insertbackground=TEXT,
                         relief="flat", font=("Consolas", 11))
        entry.pack(side="left", fill="x", expand=True)

        def write(text):
            output.configure(state="normal")
            output.insert("end", text + "\n")
            output.see("end")
            output.configure(state="disabled")

        def execute(_event=None):
            command = entry.get().strip()
            entry.delete(0, "end")
            if not command:
                return
            write(f"nex@NEXORA:~$ {command}")
            cmd = command.lower()
            if cmd == "help":
                write("Commands: help, clear, date, version, system, files, go out")
            elif cmd == "clear":
                output.configure(state="normal")
                output.delete("1.0", "end")
                output.configure(state="disabled")
            elif cmd == "date":
                write(datetime.now().strftime("%A, %d %B %Y  %H:%M:%S"))
            elif cmd == "version":
                write("NEXORA Desktop " + VERSION)
            elif cmd == "system":
                write(f"Operating system: {platform.system()} {platform.release()}")
                write(f"Machine: {platform.machine()}")
                write(f"Python: {platform.python_version()}")
            elif cmd == "files":
                self.open_files()
                return
            elif cmd == "go out":
                self.exit_desktop()
                return
            else:
                write(f"Command not found: {command}")
                write("Type 'help' for available commands.")
            entry.focus_set()

        entry.bind("<Return>", execute)
        entry.focus_set()

    def show_home(self):
        body = self.make_window("NEXORA Home")
        tk.Label(body, text="Welcome to NEXORA", bg="#0b0b0b", fg=TEXT,
                 font=("Segoe UI", 22)).pack(anchor="w", pady=(8, 4))
        tk.Label(body, text="Explore  •  Manage  •  Control", bg="#0b0b0b",
                 fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(body, text="This is the first desktop prototype. Use the left dock "
                 "or Applications menu to open tools.", bg="#0b0b0b", fg=TEXT,
                 font=("Segoe UI", 10), wraplength=650, justify="left"
                 ).pack(anchor="w", pady=24)

    def show_apps(self):
        body = self.make_window("Applications")
        for label, action in [
            ("Terminal", self.open_terminal), ("Files", self.open_files),
            ("System Monitor", self.open_system), ("Network", self.open_network),
            ("Settings", self.open_settings),
        ]:
            tk.Button(body, text=label, command=action, anchor="w", bg=PANEL_2,
                      fg=TEXT, activebackground="#333333", relief="flat",
                      padx=14, pady=9).pack(fill="x", pady=4)

    def show_places(self):
        self.open_files()

    def open_files(self):
        body = self.make_window("Files — NEXORA Home")
        tk.Label(body, text=f"Workspace: {self.workspace}", bg="#0b0b0b",
                 fg=GREEN, font=("Consolas", 10)).pack(anchor="w")
        listing = tk.Listbox(body, bg="#111111", fg=TEXT,
                             selectbackground="#254b35", relief="flat",
                             font=("Segoe UI", 10))
        listing.pack(fill="both", expand=True, pady=10)
        try:
            for item in sorted(self.workspace.iterdir(), key=lambda p: p.name.lower()):
                listing.insert("end", ("[DIR] " if item.is_dir() else "[FILE] ") + item.name)
        except OSError as exc:
            listing.insert("end", str(exc))
        tk.Label(body, text="Prototype view: file operations will be added later.",
                 bg="#0b0b0b", fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

    def open_system(self):
        body = self.make_window("System Monitor")
        lines = [
            "SYSTEM INFORMATION",
            f"Operating system: {platform.system()} {platform.release()}",
            f"Architecture: {platform.machine()}",
            f"Processor: {platform.processor() or 'Not reported by Windows'}",
            f"Python runtime: {platform.python_version()}",
            "",
            "Live CPU and memory graphs are planned for a later version.",
        ]
        for line in lines:
            tk.Label(body, text=line, bg="#0b0b0b", fg=TEXT,
                     font=("Consolas", 11)).pack(anchor="w", pady=3)

    def open_network(self):
        body = self.make_window("Network")
        tk.Label(body, text="NETWORK TOOLS", bg="#0b0b0b", fg=GREEN,
                 font=("Consolas", 12, "bold")).pack(anchor="w", pady=6)
        tk.Label(body, text="Network diagnostics will be added in a later version.",
                 bg="#0b0b0b", fg=TEXT, font=("Segoe UI", 10)).pack(anchor="w")

    def open_settings(self):
        body = self.make_window("Settings")
        tk.Label(body, text="NEXORA Desktop Settings", bg="#0b0b0b", fg=TEXT,
                 font=("Segoe UI", 18)).pack(anchor="w", pady=8)
        tk.Label(body, text=f"Theme: Dark (fixed in v0.1.0)\nWorkspace: {self.workspace}",
                 bg="#0b0b0b", fg=MUTED, justify="left",
                 font=("Segoe UI", 10)).pack(anchor="w")

    def update_clock(self):
        self.clock.config(text=datetime.now().strftime("%a, %b %d  %H:%M"))
        self.root.after(1000, self.update_clock)

    def show_exit_hint(self):
        messagebox.showinfo("NEXORA", "Type 'go out' in the NEXORA Terminal to exit.")

    def minimize(self):
        self.root.attributes("-fullscreen", False)
        self.root.iconify()

    def toggle_fullscreen(self):
        current = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not current)

    def exit_desktop(self):
        if messagebox.askyesno("Exit NEXORA", "Return to Windows desktop?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    NexoraDesktop(root)
    root.mainloop()


if __name__ == "__main__":
    main()
