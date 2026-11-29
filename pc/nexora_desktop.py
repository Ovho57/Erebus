import os
import platform
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
from datetime import datetime
from pathlib import Path

VERSION = "0.2.0"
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
        self.cwd = self.workspace
        self.windows_shortcuts = []
        self.wallpaper_color = BG
        self.desktop = None
        self.build_topbar()
        self.build_desktop()
        self.update_clock()
        self.refresh_shortcuts()
        self.open_terminal()

    def is_wsl(self):
        try:
            return "microsoft" in Path("/proc/version").read_text().lower()
        except OSError:
            return False

    def run_windows(self, args):
        if not self.is_wsl():
            messagebox.showinfo("Windows integration", "Windows app launching is available when NEXORA runs inside WSL.")
            return
        try:
            subprocess.Popen(["cmd.exe", "/c", *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as exc:
            messagebox.showerror("Windows integration", str(exc))

    def windows_path(self, path):
        result = subprocess.run(["wslpath", "-w", str(path)], capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or "Could not convert Windows path.")
        return result.stdout.strip()

    def launch_path(self, path):
        path = Path(path)
        if path.suffix.lower() == ".lnk" or self.is_wsl():
            try:
                win_path = self.windows_path(path)
                self.run_windows(["start", "", win_path])
                return
            except Exception as exc:
                messagebox.showerror("Cannot open item", str(exc))
                return
        try:
            if path.is_dir():
                subprocess.Popen(["xdg-open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except OSError as exc:
            messagebox.showerror("Cannot open item", str(exc))

    def build_topbar(self):
        bar = tk.Frame(self.root, bg=PANEL, height=42, highlightbackground=BORDER, highlightthickness=1)
        bar.pack(side="top", fill="x")
        bar.pack_propagate(False)
        controls = tk.Frame(bar, bg=PANEL)
        controls.pack(side="left", padx=(12, 16))
        for color, command in [("#ef4444", self.exit_desktop), ("#eab308", self.minimize), ("#22c55e", self.toggle_fullscreen)]:
            dot = tk.Canvas(controls, width=16, height=16, bg=PANEL, highlightthickness=0)
            dot.pack(side="left", padx=4, pady=12)
            dot.create_oval(2, 2, 14, 14, fill=color, outline=color)
            dot.bind("<Button-1>", lambda _event, fn=command: fn())
        self.top_button(bar, "NEXORA", self.show_home, True)
        self.top_button(bar, "Applications ▾", self.show_apps)
        self.top_button(bar, "Places ▾", self.open_files)
        self.top_button(bar, "Terminal ▾", self.open_terminal)
        right = tk.Frame(bar, bg=PANEL)
        right.pack(side="right", padx=12)
        self.top_button(right, "● Wi-Fi", self.wifi_popup)
        self.top_button(right, "◖ Sound", self.sound_popup)
        self.top_button(right, "▰ Battery", self.battery_popup)
        self.clock = tk.Label(right, text="", bg=PANEL, fg=TEXT, font=("Segoe UI", 9))
        self.clock.pack(side="left", padx=8)

    def top_button(self, parent, label, command, bold=False):
        tk.Button(parent, text=label, command=command, bg=PANEL, fg=TEXT,
                  activebackground=PANEL_2, activeforeground="white", relief="flat",
                  bd=0, padx=9, font=("Segoe UI", 9, "bold" if bold else "normal")).pack(side="left", fill="y")

    def build_desktop(self):
        self.desktop = tk.Frame(self.root, bg=self.wallpaper_color)
        self.desktop.pack(fill="both", expand=True)
        self.desktop.bind("<Button-3>", self.desktop_menu)
        self.desktop.bind("<Button-1>", lambda _e: None)
        self.desktop_title = tk.Label(self.desktop, text="N E X O R A", bg=self.wallpaper_color,
                                      fg="#c9c9c9", font=("Georgia", 38))
        self.desktop_title.place(relx=0.60, rely=0.20, anchor="center")
        self.desktop_subtitle = tk.Label(self.desktop, text="E X P L O R E   •   M A N A G E   •   C O N T R O L",
                                         bg=self.wallpaper_color, fg=MUTED, font=("Segoe UI", 10))
        self.desktop_subtitle.place(relx=0.60, rely=0.265, anchor="center")
        self.icon_area = tk.Frame(self.desktop, bg=self.wallpaper_color)
        self.icon_area.place(x=18, y=20)
        self.build_icon("▣", "Home", self.show_home)
        self.build_icon(">_", "Terminal", self.open_terminal)
        self.build_icon("▤", "NEXORA Files", self.open_files)
        self.build_icon("◷", "System Monitor", self.open_system)
        self.build_icon("◎", "Network", self.open_network)
        self.build_icon("⚙", "Settings", self.open_settings)
        self.shortcut_area = tk.Frame(self.desktop, bg=self.wallpaper_color)
        self.shortcut_area.place(x=125, y=20)

    def build_icon(self, symbol, name, action, parent=None):
        parent = parent or self.icon_area
        item = tk.Frame(parent, bg=self.wallpaper_color)
        item.pack(anchor="w", pady=5)
        button = tk.Button(item, text=symbol, command=action, bg=self.wallpaper_color, fg="#e4e4e4",
                           activebackground=PANEL_2, activeforeground="white", relief="flat",
                           font=("Segoe UI Symbol", 20), width=4)
        button.pack()
        tk.Label(item, text=name, bg=self.wallpaper_color, fg=TEXT, font=("Segoe UI", 8),
                 wraplength=100).pack()
        return item

    def refresh_shortcuts(self):
        for child in self.shortcut_area.winfo_children():
            child.destroy()
        self.windows_shortcuts = []
        candidates = []
        if self.is_wsl():
            users_root = Path("/mnt/c/Users")
            if users_root.exists():
                for user_dir in users_root.iterdir():
                    if user_dir.is_dir() and user_dir.name.lower() not in ("all users", "default", "default user", "public"):
                        candidates.append(user_dir / "Desktop")
            candidates.append(Path("/mnt/c/Users/Public/Desktop"))
        seen = set()
        for folder in candidates:
            try:
                for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
                    key = str(item).lower()
                    if key not in seen and not item.name.lower().endswith(".ini"):
                        seen.add(key)
                        self.windows_shortcuts.append(item)
            except (OSError, PermissionError):
                continue
        for index, path in enumerate(self.windows_shortcuts):
            symbol = "📁" if path.is_dir() else ("▣" if path.suffix.lower() == ".lnk" else "▤")
            self.build_icon(symbol, path.stem, lambda p=path: self.launch_path(p), self.shortcut_area)
        if not self.windows_shortcuts:
            tk.Label(self.shortcut_area, text="No Windows desktop shortcuts found",
                     bg=self.wallpaper_color, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

    def desktop_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0, bg=PANEL, fg=TEXT)
        menu.add_command(label="Refresh desktop icons", command=self.refresh_shortcuts)
        menu.add_command(label="Change wallpaper colour", command=self.choose_wallpaper_color)
        menu.add_command(label="Choose wallpaper image", command=self.choose_wallpaper_image)
        menu.add_separator()
        menu.add_command(label="Open terminal", command=self.open_terminal)
        menu.add_command(label="Display settings", command=self.open_settings)
        menu.tk_popup(event.x_root, event.y_root)

    def set_wallpaper(self, color):
        self.wallpaper_color = color
        for widget in (self.desktop, self.icon_area, self.shortcut_area, self.desktop_title, self.desktop_subtitle):
            try:
                widget.configure(bg=color)
            except tk.TclError:
                pass
        self.desktop_title.configure(fg="#e5e5e5" if color.lower() != "#ffffff" else "#222222")

    def choose_wallpaper_color(self):
        picked = colorchooser.askcolor(color=self.wallpaper_color, parent=self.root, title="Choose NEXORA wallpaper")
        if picked and picked[1]:
            self.set_wallpaper(picked[1])

    def choose_wallpaper_image(self):
        filename = filedialog.askopenfilename(parent=self.root, title="Choose wallpaper image",
                                              filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp")])
        if filename:
            try:
                self.wallpaper_image = tk.PhotoImage(file=filename)
                self.desktop.configure(bg=BG)
                self.wallpaper_label = tk.Label(self.desktop, image=self.wallpaper_image, bd=0)
                self.wallpaper_label.place(x=0, y=0, relwidth=1, relheight=1)
                self.wallpaper_label.lower()
                for widget in (self.icon_area, self.shortcut_area, self.desktop_title, self.desktop_subtitle):
                    widget.lift()
                self.wallpaper_color = BG
            except tk.TclError:
                messagebox.showwarning("Wallpaper", "This Tkinter build supports PNG and GIF images. Convert JPG to PNG first.")

    def make_window(self, title, width=780, height=500):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg="#0b0b0b")
        win.geometry(f"{width}x{height}")
        win.minsize(420, 280)
        titlebar = tk.Frame(win, bg=PANEL, height=36)
        titlebar.pack(fill="x")
        titlebar.pack_propagate(False)
        tk.Label(titlebar, text="  " + title, bg=PANEL, fg=TEXT, font=("Segoe UI", 10)).pack(side="left", fill="y")
        tk.Button(titlebar, text="×", command=win.destroy, bg=PANEL, fg=TEXT,
                  activebackground="#7f1d1d", relief="flat", width=4).pack(side="right")
        body = tk.Frame(win, bg="#0b0b0b")
        body.pack(fill="both", expand=True, padx=14, pady=12)
        return body

    def open_terminal(self):
        body = self.make_window("NEXORA Terminal", 850, 540)
        output = tk.Text(body, bg="#050505", fg="#dddddd", insertbackground=TEXT,
                         relief="flat", font=("Consolas", 10), wrap="word")
        output.pack(fill="both", expand=True)
        output.insert("end", f"NEXORA Desktop {VERSION} — Ubuntu/WSL shell bridge\nType help for NEXORA commands.\n\n")
        row = tk.Frame(body, bg="#050505")
        row.pack(fill="x")
        prompt = tk.Label(row, text="", bg="#050505", fg=GREEN, font=("Consolas", 10))
        prompt.pack(side="left")
        entry = tk.Entry(row, bg="#050505", fg=TEXT, insertbackground=TEXT, relief="flat", font=("Consolas", 10))
        entry.pack(side="left", fill="x", expand=True)

        def refresh_prompt():
            try:
                shown = self.cwd.relative_to(Path.home())
                location = "~" if str(shown) == "." else "~/" + str(shown)
            except ValueError:
                location = str(self.cwd)
            prompt.configure(text=f"nex@NEXORA:{location}$ ")

        def write(text):
            output.insert("end", str(text) + "\n")
            output.see("end")

        def execute(_event=None):
            command = entry.get().strip()
            entry.delete(0, "end")
            if not command:
                return
            write(prompt.cget("text") + command)
            if command == "clear":
                output.delete("1.0", "end")
                refresh_prompt()
                return
            if command in ("exit", "go out"):
                body.winfo_toplevel().destroy()
                return
            if command == "help":
                write("NEXORA commands: help, clear, date, version, system, files, windows, refresh, open PATH, exit")
                write("Ubuntu commands are also available: ls, cd, mkdir, cp, mv, rm, grep, python3, apt, and more.")
                refresh_prompt()
                return
            if command == "version":
                write("NEXORA Desktop " + VERSION)
                refresh_prompt()
                return
            if command == "date":
                write(datetime.now().astimezone().strftime("%A, %d %B %Y  %H:%M:%S %Z"))
                refresh_prompt()
                return
            if command == "system":
                write(f"Platform: {platform.platform()}")
                write(f"Python: {platform.python_version()}")
                write(f"WSL: {'yes' if self.is_wsl() else 'no'}")
                refresh_prompt()
                return
            if command == "files":
                self.open_files()
                refresh_prompt()
                return
            if command == "windows":
                self.show_windows_files()
                refresh_prompt()
                return
            if command == "refresh":
                self.refresh_shortcuts()
                write("Desktop shortcuts refreshed.")
                refresh_prompt()
                return
            if command.startswith("open "):
                target = (self.cwd / command[5:]).expanduser()
                if target.exists():
                    self.launch_path(target)
                else:
                    write("Path not found: " + str(target))
                refresh_prompt()
                return
            if command.startswith("cd"):
                parts = command.split(maxsplit=1)
                target = Path(parts[1]).expanduser() if len(parts) > 1 else Path.home()
                if not target.is_absolute():
                    target = self.cwd / target
                try:
                    self.cwd = target.resolve(strict=True)
                    if not self.cwd.is_dir():
                        raise NotADirectoryError(str(self.cwd))
                except (OSError, RuntimeError) as exc:
                    write(f"cd: {exc}")
                refresh_prompt()
                return
            try:
                result = subprocess.run(["bash", "-lc", command], cwd=str(self.cwd),
                                        capture_output=True, text=True, timeout=120)
                if result.stdout:
                    write(result.stdout.rstrip())
                if result.stderr:
                    write(result.stderr.rstrip())
                if result.returncode:
                    write(f"[exit code {result.returncode}]")
            except subprocess.TimeoutExpired:
                write("Command timed out after 120 seconds.")
            except OSError as exc:
                write(f"Could not run command: {exc}")
            refresh_prompt()

        entry.bind("<Return>", execute)
        refresh_prompt()
        entry.focus_set()

    def show_windows_files(self):
        body = self.make_window("Windows Desktop Shortcuts")
        listing = tk.Listbox(body, bg="#111111", fg=TEXT, selectbackground="#254b35", relief="flat")
        listing.pack(fill="both", expand=True)
        for path in self.windows_shortcuts:
            listing.insert("end", path.name)
        def open_selected(_event=None):
            selection = listing.curselection()
            if selection:
                self.launch_path(self.windows_shortcuts[selection[0]])
        listing.bind("<Double-Button-1>", open_selected)

    def show_home(self):
        body = self.make_window("NEXORA Home")
        tk.Label(body, text="Welcome to NEXORA", bg="#0b0b0b", fg=TEXT, font=("Segoe UI", 22)).pack(anchor="w", pady=(8, 4))
        tk.Label(body, text="Your Windows shortcuts, Ubuntu shell and NEXORA tools in one desktop.",
                 bg="#0b0b0b", fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w")

    def show_apps(self):
        body = self.make_window("Applications")
        for label, action in [("Terminal", self.open_terminal), ("Files", self.open_files),
                              ("Windows desktop shortcuts", self.show_windows_files),
                              ("System Monitor", self.open_system), ("Network", self.open_network),
                              ("Settings", self.open_settings)]:
            tk.Button(body, text=label, command=action, anchor="w", bg=PANEL_2, fg=TEXT,
                      activebackground="#333333", relief="flat", padx=14, pady=9).pack(fill="x", pady=4)

    def open_files(self):
        body = self.make_window("Files — NEXORA Home")
        tk.Label(body, text=f"Workspace: {self.workspace}", bg="#0b0b0b", fg=GREEN, font=("Consolas", 10)).pack(anchor="w")
        listing = tk.Listbox(body, bg="#111111", fg=TEXT, selectbackground="#254b35", relief="flat")
        listing.pack(fill="both", expand=True, pady=10)
        items = sorted(self.workspace.iterdir(), key=lambda p: p.name.lower())
        for item in items:
            listing.insert("end", ("[DIR] " if item.is_dir() else "[FILE] ") + item.name)
        def open_selected(_event=None):
            selected = listing.curselection()
            if selected:
                self.launch_path(items[selected[0]])
        listing.bind("<Double-Button-1>", open_selected)
        tk.Label(body, text="Double-click a file or folder to open it.", bg="#0b0b0b", fg=MUTED).pack(anchor="w")

    def open_system(self):
        body = self.make_window("System Monitor")
        for line in ["SYSTEM INFORMATION", f"Platform: {platform.platform()}",
                     f"Architecture: {platform.machine()}", f"Python: {platform.python_version()}",
                     "This is the WSL environment, not a full replacement for Windows system monitoring."]:
            tk.Label(body, text=line, bg="#0b0b0b", fg=TEXT, font=("Consolas", 10)).pack(anchor="w", pady=4)

    def open_network(self):
        body = self.make_window("Network")
        tk.Label(body, text="NETWORK", bg="#0b0b0b", fg=GREEN, font=("Consolas", 12, "bold")).pack(anchor="w")
        tk.Button(body, text="Open Windows Wi-Fi settings", command=lambda: self.run_windows(["start", "", "ms-settings:network-wifi"]),
                  bg=PANEL_2, fg=TEXT, relief="flat", padx=12, pady=8).pack(anchor="w", pady=8)

    def open_settings(self):
        body = self.make_window("Settings")
        tk.Label(body, text="NEXORA Desktop Settings", bg="#0b0b0b", fg=TEXT, font=("Segoe UI", 18)).pack(anchor="w", pady=8)
        tk.Button(body, text="Change wallpaper colour", command=self.choose_wallpaper_color,
                  bg=PANEL_2, fg=TEXT, relief="flat", padx=12, pady=8).pack(anchor="w", pady=5)
        tk.Button(body, text="Choose wallpaper image (PNG/GIF)", command=self.choose_wallpaper_image,
                  bg=PANEL_2, fg=TEXT, relief="flat", padx=12, pady=8).pack(anchor="w", pady=5)

    def popup(self, title, description, actions):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=PANEL)
        win.geometry("330x220")
        tk.Label(win, text=title, bg=PANEL, fg=TEXT, font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(16, 5))
        tk.Label(win, text=description, bg=PANEL, fg=MUTED, wraplength=290, justify="left").pack(anchor="w", padx=16, pady=5)
        for label, action in actions:
            tk.Button(win, text=label, command=action, bg=PANEL_2, fg=TEXT, relief="flat", padx=10, pady=7).pack(fill="x", padx=16, pady=3)
        return win

    def wifi_popup(self):
        self.popup("Wi-Fi", "Wi-Fi is managed by Windows while NEXORA runs in WSL.",
                   [("Open Wi-Fi settings", lambda: self.run_windows(["start", "", "ms-settings:network-wifi"])),
                    ("Open Network panel", self.open_network)])

    def sound_popup(self):
        self.popup("Sound", "Open the Windows sound controls to change your device volume.",
                   [("Open sound settings", lambda: self.run_windows(["start", "", "ms-settings:sound"])),
                    ("Open volume mixer", lambda: self.run_windows(["start", "", "sndvol.exe"]))])

    def battery_popup(self):
        try:
            ps = "Get-CimInstance Win32_Battery | Select-Object -ExpandProperty EstimatedChargeRemaining"
            result = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=8)
            charge = result.stdout.strip()
            detail = f"Windows battery charge: {charge}%" if result.returncode == 0 and charge else "Battery information is unavailable (a desktop PC may not have a battery)."
        except (OSError, subprocess.TimeoutExpired):
            detail = "Battery information is unavailable from this WSL session."
        self.popup("Battery", detail, [("Open Windows power settings", lambda: self.run_windows(["start", "", "ms-settings:powersleep"]))])

    def update_clock(self):
        self.clock.config(text=datetime.now().strftime("%a, %b %d  %H:%M"))
        self.root.after(1000, self.update_clock)

    def show_exit_hint(self):
        messagebox.showinfo("NEXORA", "Use the window close control or type exit in the NEXORA Terminal.")

    def minimize(self):
        self.root.attributes("-fullscreen", False)
        self.root.iconify()

    def toggle_fullscreen(self):
        self.root.attributes("-fullscreen", not bool(self.root.attributes("-fullscreen")))

    def exit_desktop(self):
        if messagebox.askyesno("Exit NEXORA", "Return to Windows desktop?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    NexoraDesktop(root)
    root.mainloop()


if __name__ == "__main__":
    main()
