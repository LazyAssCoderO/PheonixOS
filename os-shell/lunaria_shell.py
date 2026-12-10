#!/usr/bin/env python3
"""
LunariaGlass OS Shell (Low-RAM Python + Tkinter Compositor)
Features:
- Smooth cubic ease-out Boot Splash Animation
- First-Time Setup Wizard (creates local account & password in ~/.lunaria_user.json)
- Smooth Lock / Login Screen with Live Clock & Spring Slide-Up Transition
- Liquid Glass Desktop with LunariaOS-inspired Spotify Dynamic Widget
- Built-in Wine .exe Launcher & One-Click Discord Launcher
"""

import json
import os
import subprocess
import time
import tkinter as tk
from tkinter import filedialog, messagebox

USER_CFG_PATH = os.path.expanduser("~/.lunaria_user.json")

BG_DEEP = "#070b16"
GLASS_BG = "#141e33"
GLASS_CARD = "#1b2844"
GLASS_BORDER = "#4cc9f0"
ACCENT_CYAN = "#38bdf8"
ACCENT_GREEN = "#1ed760"
ACCENT_PURPLE = "#c084fc"
TEXT_MAIN = "#f8fafc"
TEXT_SUB = "#94a3b8"


def load_user_profile():
    if os.path.exists(USER_CFG_PATH):
        try:
            with open(USER_CFG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None


def save_user_profile(username, password):
    data = {"username": username or "Gabriel", "password": password or ""}
    with open(USER_CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data


class LunariaGlassOS(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LunariaGlass OS")
        self.configure(bg=BG_DEEP)
        self.attributes("-fullscreen", True)
        self.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight()}+0+0")

        self.w = self.winfo_screenwidth()
        self.h = self.winfo_screenheight()

        self.user = load_user_profile()
        self.tracks = [
            ("Midnight Aurora", "Lunaria Soundscape", ACCENT_GREEN),
            ("Liquid Horizon", "Glass Synthwave", ACCENT_CYAN),
            ("Featherweight Linux", "Wine + Low-RAM Edition", ACCENT_PURPLE),
        ]
        self.track_idx = 0
        self.is_playing = True

        self.container = tk.Frame(self, bg=BG_DEEP)
        self.container.pack(fill="both", expand=True)

        self.start_boot_animation()

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def start_boot_animation(self):
        self.clear_container()
        canvas = tk.Canvas(self.container, width=self.w, height=self.h, bg=BG_DEEP, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        cx, cy = self.w // 2, self.h // 2
        total_steps = 45

        def animate(step=0):
            canvas.delete("all")
            t = step / total_steps
            ease = 1.0 - ((1.0 - t) ** 3)

            r_halo = int(120 + ease * 80)
            canvas.create_oval(
                cx - r_halo, cy - 50 - r_halo, cx + r_halo, cy - 50 + r_halo,
                fill="#0d1930", outline=""
            )

            y_off = int((1.0 - ease) * 28)
            canvas.create_oval(cx - 38, cy - 88 + y_off, cx + 38, cy - 12 + y_off, fill=ACCENT_CYAN, outline="")
            canvas.create_oval(cx - 22, cy - 96 + y_off, cx + 48, cy - 26 + y_off, fill="#0d1930", outline="")

            canvas.create_text(
                cx, cy + 25, text="LunariaGlass OS",
                fill=TEXT_MAIN, font=("DejaVu Sans", 26, "bold")
            )
            canvas.create_text(
                cx, cy + 60, text="Low-RAM Linux + Wine (.exe & Discord Ready)",
                fill=TEXT_SUB, font=("DejaVu Sans", 11)
            )

            bar_w = 300
            bx0 = cx - bar_w // 2
            by0 = cy + 92
            canvas.create_rectangle(bx0, by0, bx0 + bar_w, by0 + 8, fill="#1e293b", outline="")
            canvas.create_rectangle(bx0, by0, bx0 + int(bar_w * ease), by0 + 8, fill=ACCENT_CYAN, outline="")

            if step < total_steps:
                self.after(16, lambda: animate(step + 1))
            else:
                self.after(250, self.route_after_boot)

        animate(0)

    def route_after_boot(self):
        if self.user is None:
            self.show_setup_wizard()
        else:
            self.show_lock_screen()

    def show_setup_wizard(self):
        self.clear_container()
        bg = tk.Canvas(self.container, width=self.w, height=self.h, bg=BG_DEEP, highlightthickness=0)
        bg.pack(fill="both", expand=True)
        self.draw_aurora_backdrop(bg)

        card = tk.Frame(
            bg, bg=GLASS_CARD, highlightbackground=GLASS_BORDER,
            highlightthickness=2, padx=44, pady=36
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card, text="Welcome to LunariaGlass OS",
            fg=TEXT_MAIN, bg=GLASS_CARD, font=("DejaVu Sans", 22, "bold")
        ).pack(pady=(0, 6))

        tk.Label(
            card, text="Create your local user account to unlock your Liquid Glass workspace.",
            fg=TEXT_SUB, bg=GLASS_CARD, font=("DejaVu Sans", 10)
        ).pack(pady=(0, 22))

        tk.Label(card, text="Display Name", fg=ACCENT_CYAN, bg=GLASS_CARD, font=("DejaVu Sans", 10, "bold")).pack(anchor="w")
        name_var = tk.StringVar(value="Gabriel")
        name_entry = tk.Entry(
            card, textvariable=name_var, font=("DejaVu Sans", 13),
            bg="#0f172a", fg=TEXT_MAIN, insertbackground=TEXT_MAIN, relief="flat", width=28
        )
        name_entry.pack(pady=(4, 16), ipady=8)
        name_entry.focus_set()

        tk.Label(card, text="Password / PIN (optional)", fg=ACCENT_CYAN, bg=GLASS_CARD, font=("DejaVu Sans", 10, "bold")).pack(anchor="w")
        pass_var = tk.StringVar(value="")
        pass_entry = tk.Entry(
            card, textvariable=pass_var, show="*", font=("DejaVu Sans", 13),
            bg="#0f172a", fg=TEXT_MAIN, insertbackground=TEXT_MAIN, relief="flat", width=28
        )
        pass_entry.pack(pady=(4, 24), ipady=8)

        def finish_setup(event=None):
            self.user = save_user_profile(name_var.get().strip(), pass_var.get())
            self.show_lock_screen()

        pass_entry.bind("<Return>", finish_setup)
        name_entry.bind("<Return>", lambda e: pass_entry.focus_set())

        tk.Button(
            card, text="Complete Setup  ->", command=finish_setup,
            bg=ACCENT_CYAN, fg="#06121e", activebackground="#7dd3fc",
            font=("DejaVu Sans", 11, "bold"), relief="flat", padx=24, pady=10, cursor="hand2"
        ).pack()

    def show_lock_screen(self):
        self.clear_container()
        bg = tk.Canvas(self.container, width=self.w, height=self.h, bg=BG_DEEP, highlightthickness=0)
        bg.pack(fill="both", expand=True)
        self.draw_aurora_backdrop(bg)

        lock_frame = tk.Frame(bg, bg=BG_DEEP)
        lock_frame.place(relx=0.5, rely=0.48, anchor="center")

        clock_lbl = tk.Label(lock_frame, text="", fg=TEXT_MAIN, bg=BG_DEEP, font=("DejaVu Sans", 48, "bold"))
        clock_lbl.pack()

        date_lbl = tk.Label(lock_frame, text="", fg=ACCENT_CYAN, bg=BG_DEEP, font=("DejaVu Sans", 12))
        date_lbl.pack(pady=(0, 26))

        card = tk.Frame(
            lock_frame, bg=GLASS_CARD, highlightbackground=GLASS_BORDER,
            highlightthickness=2, padx=40, pady=30
        )
        card.pack()

        avatar_txt = (self.user["username"][0] if self.user and self.user.get("username") else "G").upper()
        tk.Label(
            card, text=avatar_txt, fg="#071324", bg=ACCENT_CYAN,
            font=("DejaVu Sans", 22, "bold"), width=3, height=1
        ).pack(pady=(0, 10))

        tk.Label(
            card, text=self.user["username"], fg=TEXT_MAIN, bg=GLASS_CARD,
            font=("DejaVu Sans", 16, "bold")
        ).pack(pady=(0, 14))

        pw_var = tk.StringVar()
        pw_entry = tk.Entry(
            card, textvariable=pw_var, show="*", font=("DejaVu Sans", 13),
            bg="#0f172a", fg=TEXT_MAIN, insertbackground=TEXT_MAIN, relief="flat", width=24, justify="center"
        )
        pw_entry.pack(ipady=8, pady=(0, 10))
        pw_entry.focus_set()

        status_lbl = tk.Label(
            card,
            text="Enter password & press ENTER" if self.user.get("password") else "Press ENTER to unlock",
            fg=TEXT_SUB, bg=GLASS_CARD, font=("DejaVu Sans", 9)
        )
        status_lbl.pack(pady=(0, 14))

        unlocking = {"active": False}

        def update_clock():
            if not clock_lbl.winfo_exists():
                return
            clock_lbl.config(text=time.strftime("%H:%M:%S"))
            date_lbl.config(text=time.strftime("%A, %B %d, %Y"))
            self.after(250, update_clock)

        def slide_up_transition(step=0):
            total = 22
            if step <= total:
                t = step / total
                ease = 1.0 - ((1.0 - t) ** 3)
                lock_frame.place_configure(rely=0.48 - ease * 0.85)
                self.after(14, lambda: slide_up_transition(step + 1))
            else:
                self.show_desktop()

        def attempt_unlock(event=None):
            if unlocking["active"]:
                return
            expected = self.user.get("password", "")
            if pw_var.get() == expected:
                unlocking["active"] = True
                status_lbl.config(text="Unlocking...", fg=ACCENT_GREEN)
                slide_up_transition(0)
            else:
                status_lbl.config(text="Incorrect password - try again", fg="#f87171")
                pw_var.set("")

        pw_entry.bind("<Return>", attempt_unlock)
        tk.Button(
            card, text="Unlock", command=attempt_unlock,
            bg=ACCENT_CYAN, fg="#06121e", font=("DejaVu Sans", 10, "bold"),
            relief="flat", padx=24, pady=7, cursor="hand2"
        ).pack()

        update_clock()

    def show_desktop(self):
        self.clear_container()
        bg = tk.Canvas(self.container, width=self.w, height=self.h, bg=BG_DEEP, highlightthickness=0)
        bg.pack(fill="both", expand=True)
        self.draw_aurora_backdrop(bg)

        top_bar = tk.Frame(bg, bg=GLASS_BG, highlightbackground=GLASS_BORDER, highlightthickness=1, height=40)
        top_bar.place(x=16, y=12, width=self.w - 32, height=40)

        tk.Label(
            top_bar, text=f"  LunariaGlass OS   |   {self.user['username']}",
            fg=TEXT_MAIN, bg=GLASS_BG, font=("DejaVu Sans", 10, "bold")
        ).pack(side="left", padx=10)

        top_clock = tk.Label(top_bar, text="", fg=ACCENT_CYAN, bg=GLASS_BG, font=("DejaVu Sans", 10, "bold"))
        top_clock.pack(side="right", padx=16)

        spotify_card = tk.Frame(
            bg, bg="#10251c", highlightbackground=ACCENT_GREEN,
            highlightthickness=2, padx=20, pady=14
        )
        spotify_card.place(relx=0.5, y=115, anchor="center", width=440, height=96)

        sp_title = tk.Label(spotify_card, text="", fg=TEXT_MAIN, bg="#10251c", font=("DejaVu Sans", 13, "bold"))
        sp_title.pack(anchor="w")

        sp_artist = tk.Label(spotify_card, text="", fg="#86efac", bg="#10251c", font=("DejaVu Sans", 9))
        sp_artist.pack(anchor="w", pady=(2, 8))

        sp_controls = tk.Frame(spotify_card, bg="#10251c")
        sp_controls.pack(fill="x")

        def refresh_spotify():
            title, artist, _ = self.tracks[self.track_idx]
            state_icon = "PLAYING" if self.is_playing else "PAUSED"
            sp_title.config(text=f"{title}  [{state_icon}]")
            sp_artist.config(text=f"Spotify Widget  *  {artist}")

        def toggle_play():
            self.is_playing = not self.is_playing
            refresh_spotify()

        def next_track():
            self.track_idx = (self.track_idx + 1) % len(self.tracks)
            self.is_playing = True
            refresh_spotify()

        tk.Button(
            sp_controls, text="Play / Pause", command=toggle_play,
            bg=ACCENT_GREEN, fg="#052e16", font=("DejaVu Sans", 8, "bold"), relief="flat", padx=10
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            sp_controls, text="Next Track >>", command=next_track,
            bg="#1e3a2f", fg=TEXT_MAIN, font=("DejaVu Sans", 8, "bold"), relief="flat", padx=10
        ).pack(side="left")

        refresh_spotify()

        apps_card = tk.Frame(
            bg, bg=GLASS_CARD, highlightbackground=GLASS_BORDER,
            highlightthickness=2, padx=32, pady=26
        )
        apps_card.place(relx=0.5, rely=0.54, anchor="center", width=560)

        tk.Label(
            apps_card, text="Windows (.exe) & Native App Hub",
            fg=TEXT_MAIN, bg=GLASS_CARD, font=("DejaVu Sans", 15, "bold")
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            apps_card, text="Run Windows .exe software via Wine or launch Discord directly.",
            fg=TEXT_SUB, bg=GLASS_CARD, font=("DejaVu Sans", 9)
        ).pack(anchor="w", pady=(0, 18))

        def run_exe_dialog():
            exe_path = filedialog.askopenfilename(
                title="Select a Windows .exe file to run with Wine",
                filetypes=[("Windows Executables", "*.exe *.msi"), ("All Files", "*.*")]
            )
            if exe_path:
                subprocess.Popen(["wine", exe_path])

        def launch_discord():
            cmd = (
                "if command -v discord >/dev/null 2>&1; then discord; "
                "else mkdir -p ~/Downloads && "
                "wget -O ~/Downloads/DiscordSetup.exe 'https://discord.com/api/downloads/distributions/app/installers/latest?channel=stable&platform=win&arch=x64' && "
                "wine ~/Downloads/DiscordSetup.exe; fi"
            )
            subprocess.Popen(["bash", "-c", cmd])
            messagebox.showinfo(
                "Discord Launcher",
                "Launching Discord! If this is your first run, DiscordSetup.exe is downloading and starting via Wine."
            )

        btn_row = tk.Frame(apps_card, bg=GLASS_CARD)
        btn_row.pack(fill="x", pady=6)

        tk.Button(
            btn_row, text="Run Windows .exe (Wine)", command=run_exe_dialog,
            bg=ACCENT_CYAN, fg="#06121e", font=("DejaVu Sans", 10, "bold"),
            relief="flat", padx=16, pady=10, cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_row, text="Launch / Install Discord", command=launch_discord,
            bg="#5865F2", fg=TEXT_MAIN, font=("DejaVu Sans", 10, "bold"),
            relief="flat", padx=16, pady=10, cursor="hand2"
        ).pack(side="left")

        dock = tk.Frame(bg, bg=GLASS_BG, highlightbackground=GLASS_BORDER, highlightthickness=2, padx=18, pady=8)
        dock.place(relx=0.5, y=self.h - 46, anchor="center")

        tk.Button(
            dock, text="Run .exe", command=run_exe_dialog,
            bg=ACCENT_CYAN, fg="#06121e", font=("DejaVu Sans", 9, "bold"), relief="flat", padx=12, pady=5
        ).pack(side="left", padx=6)

        tk.Button(
            dock, text="Discord", command=launch_discord,
            bg="#5865F2", fg=TEXT_MAIN, font=("DejaVu Sans", 9, "bold"), relief="flat", padx=12, pady=5
        ).pack(side="left", padx=6)

        tk.Button(
            dock, text="Setup Wizard", command=self.show_setup_wizard,
            bg=ACCENT_PURPLE, fg="#140724", font=("DejaVu Sans", 9, "bold"), relief="flat", padx=12, pady=5
        ).pack(side="left", padx=6)

        tk.Button(
            dock, text="Lock Screen", command=self.show_lock_screen,
            bg="#f59e0b", fg="#1c1002", font=("DejaVu Sans", 9, "bold"), relief="flat", padx=12, pady=5
        ).pack(side="left", padx=6)

        def tick_desktop():
            if not top_clock.winfo_exists():
                return
            top_clock.config(text=time.strftime("%H:%M:%S"))
            self.after(500, tick_desktop)

        tick_desktop()

    def draw_aurora_backdrop(self, canvas):
        canvas.create_oval(-120, -100, int(self.w * 0.55), int(self.h * 0.65), fill="#0c2240", outline="")
        canvas.create_oval(int(self.w * 0.45), int(self.h * 0.35), self.w + 150, self.h + 150, fill="#1e1238", outline="")
        canvas.create_oval(int(self.w * 0.25), int(self.h * 0.15), int(self.w * 0.75), int(self.h * 0.65), fill="#0f2942", outline="")


if __name__ == "__main__":
    app = LunariaGlassOS()
    app.mainloop()
