import json  # מייבא מודול JSON לעבודה עם מבני נתונים במידת הצורך
import os  # מייבא את מודול מערכת ההפעלה לעבודה עם נתיבי קבצים ובדיקת קיום קבצים
import time  # מייבא את מודול הזמן למדידת זמן הקלטה מדומה וחותמות זמן ביומן
import customtkinter as ctk  # מייבא את ספריית customtkinter לבניית ממשק משתמש גרפי מודרני
from tcp_client import send_request  # מייבא את הפונקציה לשליחת בקשות TCP לשרת

try:  # פותח בלוק ניסיון לייבוא ספריית Pillow לעיבוד תמונות
    from PIL import Image  # מייבא את המחלקה Image לצורך פתיחה ושינוי גודל של תמונת הלוגו
    HAS_PIL = True  # מגדיר דגל שמציין שספריית Pillow זמינה לשימוש
except ImportError:  # תופס שגיאה במקרה שספריית Pillow אינה מותקנת בסביבה
    HAS_PIL = False  # מגדיר דגל שמציין שספריית Pillow אינה זמינה ולכן הלוגו לא ייטען

ctk.set_appearance_mode("dark")  # מגדיר את ערכת הנושא הכללית של האפליקציה למצב כהה (Dark Mode)
ctk.set_default_color_theme("blue")  # מגדיר את ערכת הצבעים הבסיסית של רכיבי הממשק לכחול

# פלטת צבעים אחידה למסך ההזדהות וללוח הבקרה
BG_OBSIDIAN = "#090d16"  # צבע רקע ראשי כהה מאוד (אובסידיאן) עבור החלון
PANEL_DARK = "#101726"  # צבע רקע לפאנלים עליונים ותחתונים
CARD_BG = "#131c2e"  # צבע רקע של כרטיסי התוכן והטופס
CARD_HOVER = "#18243b"  # צבע רקע של כרטיס או כפתור בעת ריחוף העכבר מעליו
INPUT_BG = "#0c1322"  # צבע רקע של שדות הקלט (שם משתמש וסיסמה)
BORDER_SUBTLE = "#22314d"  # צבע מסגרת עדין להפרדה בין אלמנטים
BORDER_GLOW = "#38bdf8"  # צבע מסגרת זוהרת (תכלת) להדגשה במעבר עכבר או בכפתור ראשי
CYAN_ACCENT = "#38bdf8"  # צבע הדגשה משני בגוון ציאן/תכלת
BLUE_ACCENT = "#2563eb"  # צבע הדגשה ראשי בגוון כחול לכפתורים פעילים
EMERALD = "#10b981"  # צבע ירוק אזמרגד להודעות הצלחה וחיווי חיבור מאובטח
TEXT_PRIMARY = "#f8fafc"  # צבע טקסט ראשי בהיר לקריאות גבוהה על רקע כהה
TEXT_SECONDARY = "#94a3b8"  # צבע טקסט משני אפרפר לתיאורים וכותרות משנה


class CameraOperationsView(ctk.CTkFrame):  # מסך שליטה, בקרה וניטור במצב סימולציה (MOD // 02)
    def __init__(self, parent, username: str, role: str, on_back=None):
        super().__init__(parent, fg_color=PANEL_DARK, corner_radius=16, border_width=1, border_color=BORDER_SUBTLE)
        self.username = username
        self.role = role
        self.on_back = on_back

        self.is_sim_recording = False
        self.recording_start_time = None
        self.timer_job = None
        self.sim_snapshots_count = 0

        self._build_ui()
        self.bind("<Destroy>", self._on_destroy, add="+")
        self._append_log(
            f"[SIMULATION] MOD // 02 נפתח עבור {self.username} ({self.role}) — מצב הדמיה פעיל"
        )

    def _build_ui(self):
        # סרגל כותרת פנימי + חזרה ללוח הבקרה
        top_bar = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color=BORDER_SUBTLE)
        top_bar.pack(fill="x", padx=18, pady=(16, 10))

        back_btn = ctk.CTkButton(
            top_bar,
            text="← חזרה ללוח הבקרה",
            fg_color="#1e293b",
            hover_color="#334155",
            text_color=TEXT_PRIMARY,
            font=("Segoe UI", 12, "bold"),
            width=155,
            height=36,
            corner_radius=10,
            command=self._handle_back,
        )
        back_btn.pack(side="right", padx=14, pady=10)

        title_box = ctk.CTkFrame(top_bar, fg_color="transparent")
        title_box.pack(side="left", padx=14, pady=8)

        ctk.CTkLabel(
            title_box,
            text="MOD // 02 — פעולות מצלמה [סימולציה]",
            font=("Segoe UI", 18, "bold"),
            text_color=CYAN_ACCENT,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_box,
            text=f"מקור: סימולציית מצלמה / טלפון  •  משתמש: {self.username} ({self.role})",
            font=("Segoe UI", 12),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w")

        # חיווי מצב סימולציה ומונה הקלטה
        status_frame = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color=BORDER_SUBTLE)
        status_frame.pack(fill="x", padx=18, pady=8)

        self.cam_status_label = ctk.CTkLabel(
            status_frame,
            text="מצב מצלמה (סימולציה): בהמתנה להדמיה",
            font=("Segoe UI", 14, "bold"),
            text_color=EMERALD,
        )
        self.cam_status_label.pack(side="right", padx=16, pady=12)

        self.timer_label = ctk.CTkLabel(
            status_frame,
            text="זמן הקלטה מדומה: 00:00",
            font=("Consolas", 14, "bold"),
            text_color=TEXT_PRIMARY,
        )
        self.timer_label.pack(side="left", padx=16, pady=12)

        self.server_status_label = ctk.CTkLabel(
            self,
            text="סטטוס שרת TCP (127.0.0.1:5000): טרם נבדק",
            font=("Segoe UI", 12),
            text_color=TEXT_SECONDARY,
        )
        self.server_status_label.pack(anchor="e", padx=22, pady=(0, 8))

        # כפתורי סימולציה ובדיקת שרת
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(fill="x", padx=18, pady=6)

        self.record_btn = ctk.CTkButton(
            actions_frame,
            text="▶ הפעל סימולציית הקלטה",
            fg_color=EMERALD,
            hover_color="#059669",
            text_color="#06110c",
            font=("Segoe UI", 13, "bold"),
            height=40,
            corner_radius=10,
            command=self.toggle_sim_recording,
        )
        self.record_btn.pack(side="right", expand=True, fill="x", padx=(0, 6))

        self.snapshot_btn = ctk.CTkButton(
            actions_frame,
            text="📷 הדמה צילום תמונה",
            fg_color="#0284c7",
            hover_color="#0369a1",
            text_color="#ffffff",
            font=("Segoe UI", 13, "bold"),
            height=40,
            corner_radius=10,
            command=self.simulate_snapshot,
        )
        self.snapshot_btn.pack(side="right", expand=True, fill="x", padx=6)

        self.ping_btn = ctk.CTkButton(
            actions_frame,
            text="🔌 בדוק חיבור לשרת",
            fg_color=CARD_BG,
            hover_color=CARD_HOVER,
            border_width=1,
            border_color=BORDER_SUBTLE,
            text_color=CYAN_ACCENT,
            font=("Segoe UI", 13, "bold"),
            height=40,
            corner_radius=10,
            command=self.test_server_connection,
        )
        self.ping_btn.pack(side="left", expand=True, fill="x", padx=(6, 0))

        # יומן פעולות חי לסימולציה
        ctk.CTkLabel(
            self,
            text="יומן פעולות וניטור [מצב סימולציה]:",
            font=("Segoe UI", 13, "bold"),
            text_color="#cbd5e1",
        ).pack(anchor="e", padx=22, pady=(8, 4))

        self.log_box = ctk.CTkTextbox(
            self,
            height=160,
            fg_color=BG_OBSIDIAN,
            text_color=TEXT_PRIMARY,
            border_width=1,
            border_color=BORDER_SUBTLE,
            font=("Consolas", 12),
            corner_radius=10,
        )
        self.log_box.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        self.log_box.configure(state="disabled")

    def _append_log(self, message: str):
        if not self.winfo_exists():
            return
        stamp = time.strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{stamp}] {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def test_server_connection(self):
        self.server_status_label.configure(
            text="סטטוס שרת TCP: בודק תקשורת...",
            text_color="#fbbf24",
        )
        self.update_idletasks()

        try:
            res = send_request("ping", self.username, "")
            if isinstance(res, str):
                res = json.loads(res)
            if not isinstance(res, dict):
                res = {"code": 200, "message": str(res)}
            code = res.get("code", 200)
            msg = res.get("message", "השרת זמין")
            self.server_status_label.configure(
                text=f"סטטוס שרת TCP: מחובר וזמין (קוד {code})",
                text_color=EMERALD,
            )
            self._append_log(f"[SIMULATION] בדיקת שרת ({code}): {msg}")
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            self.server_status_label.configure(
                text="סטטוס שרת TCP: אין תקשורת עם השרת",
                text_color="#f87171",
            )
            self._append_log(f"[SIMULATION] שגיאת תקשורת מול השרת: {exc}")

    def toggle_sim_recording(self):
        if not self.is_sim_recording:
            self.is_sim_recording = True
            self.recording_start_time = time.monotonic()
            self.timer_label.configure(text="זמן הקלטה מדומה: 00:00")
            self.record_btn.configure(
                text="⏹ עצור סימולציית הקלטה",
                fg_color="#ef4444",
                hover_color="#dc2626",
                text_color="#ffffff",
            )
            self.cam_status_label.configure(
                text="מצב מצלמה (סימולציה): מדמה הקלטת וידאו",
                text_color="#f87171",
            )
            self._append_log(
                f"[SIMULATION] התחלת הדמיית הקלטה עבור {self.username} ({self.role})"
            )
            self._update_timer()
        else:
            self._stop_timer()
            elapsed = 0
            if self.recording_start_time is not None:
                elapsed = int(time.monotonic() - self.recording_start_time)
            self.is_sim_recording = False
            self.recording_start_time = None

            self.record_btn.configure(
                text="▶ הפעל סימולציית הקלטה",
                fg_color=EMERALD,
                hover_color="#059669",
                text_color="#06110c",
            )
            self.cam_status_label.configure(
                text="מצב מצלמה (סימולציה): בהמתנה להדמיה",
                text_color=EMERALD,
            )
            self._append_log(
                f"[SIMULATION] סיום הדמיית הקלטה (משך: {elapsed} שניות)"
            )

    def _update_timer(self):
        if not self.winfo_exists() or not self.is_sim_recording or self.recording_start_time is None:
            return
        elapsed = int(time.monotonic() - self.recording_start_time)
        mins, secs = divmod(elapsed, 60)
        self.timer_label.configure(text=f"זמן הקלטה מדומה: {mins:02d}:{secs:02d}")
        self.timer_job = self.after(1000, self._update_timer)

    def _stop_timer(self):
        if self.timer_job is not None:
            try:
                self.after_cancel(self.timer_job)
            except ValueError:
                pass
            self.timer_job = None

    def simulate_snapshot(self):
        self.sim_snapshots_count += 1
        sim_name = f"sim_snap_{self.sim_snapshots_count:03d}.enc"
        self._append_log(
            f"[SIMULATION] הדמיית קליטת תמונה נרשמה — יעד עתידי מוצפן: {sim_name}"
        )

    def _on_destroy(self, _event=None):
        self.is_sim_recording = False
        self._stop_timer()

    def _handle_back(self):
        self.is_sim_recording = False
        self._stop_timer()
        if callable(self.on_back):
            self.on_back()


class CyberVaultDashboardGUI(ctk.CTkToplevel):
    def __init__(self, master, on_logout, username="מנהל", role="מנהל מערכת"):
        super().__init__(master)
        self.on_logout = on_logout
        self.username = username
        self.role = role
        self.active_module_view = None

        self.title("ENC SECURE CAM — Command & Encrypted Vault")
        self.geometry("1040x700")
        self.resizable(False, False)
        self.configure(fg_color=BG_OBSIDIAN)
        self.protocol("WM_DELETE_WINDOW", self.handle_logout)
        self.setup_ui()
        self.lift()
        self.focus_force()

    def setup_ui(self):
        # --- 1. סרגל עליון ---
        top_bar = ctk.CTkFrame(
            self, fg_color=PANEL_DARK, height=74,
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE
        )
        top_bar.pack(fill="x", side="top")
        top_bar.pack_propagate(False)

        left_group = ctk.CTkFrame(top_bar, fg_color="transparent")
        left_group.pack(side="left", padx=24)

        brand_mark = ctk.CTkLabel(
            left_group, text="◈", font=("Segoe UI", 22, "bold"),
            text_color=CYAN_ACCENT, fg_color="#0c253b",
            width=42, height=42, corner_radius=10
        )
        brand_mark.pack(side="left", padx=(0, 12))

        brand_titles = ctk.CTkFrame(left_group, fg_color="transparent")
        brand_titles.pack(side="left")

        ctk.CTkLabel(
            brand_titles, text="ENC SECURE CAM",
            font=("Segoe UI", 18, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_titles, text="ENCRYPTED SURVEILLANCE & ACCESS CONTROL",
            font=("Segoe UI", 10, "bold"), text_color=CYAN_ACCENT
        ).pack(anchor="w")

        status_pill = ctk.CTkFrame(
            top_bar, fg_color="#072923", corner_radius=20,
            border_width=1, border_color="#065f46"
        )
        status_pill.pack(side="left", padx=12)

        ctk.CTkLabel(
            status_pill, text="●  הצפנה פעילה  |  מצב מאובטח",
            font=("Segoe UI", 11, "bold"), text_color=EMERALD
        ).pack(padx=14, pady=5)

        right_group = ctk.CTkFrame(top_bar, fg_color="transparent")
        right_group.pack(side="right", padx=24)

        logout_btn = ctk.CTkButton(
            right_group, text="התנתקות  ↪", width=114, height=36,
            corner_radius=10, fg_color="#2a1219", hover_color="#3f1722",
            border_width=1, border_color="#7f1d1d",
            text_color="#fda4af", font=("Segoe UI", 12, "bold"),
            command=self.handle_logout
        )
        logout_btn.pack(side="right", padx=(14, 0))

        profile_chip = ctk.CTkFrame(
            right_group, fg_color=CARD_BG, corner_radius=10,
            border_width=1, border_color=BORDER_SUBTLE
        )
        profile_chip.pack(side="right")

        ctk.CTkLabel(
            profile_chip,
            text=f"👤  {self.username}   •   {self.role}",
            font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(padx=14, pady=7)

        # --- 2. סרגל ניווט תחתון ---
        bottom_bar = ctk.CTkFrame(
            self, fg_color=PANEL_DARK, height=62,
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE
        )
        bottom_bar.pack(fill="x", side="bottom")
        bottom_bar.pack_propagate(False)

        nav_box = ctk.CTkFrame(bottom_bar, fg_color="transparent")
        nav_box.pack(expand=True)

        nav_items = [
            ("👤  פרופיל", False),
            ("🔔  התראות", False),
            ("⚙️  הגדרות", False),
            ("🏠  בית", True)
        ]

        for label, is_active in nav_items:
            btn = ctk.CTkButton(
                nav_box, text=label, width=145, height=40,
                corner_radius=10,
                fg_color="#132b47" if is_active else "transparent",
                hover_color="#173456" if is_active else "#182235",
                border_width=1 if is_active else 0,
                border_color="#1d4ed8" if is_active else PANEL_DARK,
                text_color=CYAN_ACCENT if is_active else TEXT_SECONDARY,
                font=("Segoe UI", 13, "bold" if is_active else "normal"),
                command=lambda name=label: self.on_click(f"Tab: {name.strip()}")
            )
            btn.pack(side="left", padx=10)

        # --- 3. אזור מרכזי ---
        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.pack(fill="both", expand=True, padx=28, pady=20)

        self.render_home_view()

    def _clear_workspace(self):
        if self.active_module_view is not None:
            self.active_module_view.destroy()
            self.active_module_view = None
        for widget in self.workspace.winfo_children():
            widget.destroy()

    def render_home_view(self):
        self._clear_workspace()

        hero_banner = ctk.CTkFrame(
            self.workspace, fg_color=PANEL_DARK, corner_radius=16,
            border_width=1, border_color=BORDER_SUBTLE
        )
        hero_banner.pack(fill="x", pady=(0, 16))

        hero_inner = ctk.CTkFrame(hero_banner, fg_color="transparent")
        hero_inner.pack(fill="x", padx=22, pady=14)

        ctk.CTkLabel(
            hero_inner, text="לוח בקרה ראשי — ניהול מערכת צילום מאובטחת",
            font=("Segoe UI", 19, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="right")

        ctk.CTkLabel(
            hero_inner, text="סינון צילומים, תפעול מצלמה, יומן פעילות וגישה לקבצים מוצפנים",
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY
        ).pack(side="left")

        grid = ctk.CTkFrame(self.workspace, fg_color="transparent")
        grid.pack(fill="both", expand=True)

        grid.columnconfigure(0, weight=1, uniform="c")
        grid.columnconfigure(1, weight=1, uniform="c")
        grid.rowconfigure(0, weight=1, uniform="r")
        grid.rowconfigure(1, weight=1, uniform="r")

        cards_config = [
            (
                0, 0, "01", "🔍",
                "חיפוש וסינון מתקדם",
                "Advanced Search & Filter",
                "איתור מהיר של הקלטות ואירועים לפי טווח תאריכים, שעות ופרמטרים מותאמים.",
                "סינון לפי תאריך ושעה",
                "Search & Filter"
            ),
            (
                0, 1, "02", "📹",
                "פעולות מצלמה",
                "Camera Operations",
                "שליטה שוטפת במצלמה, בדיקת תקשורת מול השרת והפעלה או עצירה של צילום והקלטה.",
                "תפעול וחיבור שרת",
                "Camera Operations"
            ),
            (
                1, 0, "03", "🛡️",
                "יומן אבטחה מוגן",
                "Security Logs",
                "תיעוד מפורט ומוגן של התחברויות, פעולות משתמשים ואירועי גישה במערכת.",
                "מעקב פעילות והרשאות",
                "Security Logs"
            ),
            (
                1, 1, "04", "🔐",
                "צילומים מוצפנים",
                "Encrypted Recordings",
                "צפייה וניהול מבוקרים של קובצי וידאו השמורים בהצפנה ופתיחתם למשתמשים מורשים.",
                "גישה לכספת המוצפנת",
                "Encrypted Recordings"
            )
        ]

        for r, c, num, icon, title_he, title_en, desc, tag, action in cards_config:
            self.create_vault_card(grid, r, c, num, icon, title_he, title_en, desc, tag, action)

    def create_vault_card(self, parent, row, col, num, icon, title_he, title_en, desc, tag, action_name):
        card = ctk.CTkFrame(
            parent, fg_color=CARD_BG, corner_radius=18,
            border_width=1.5, border_color=BORDER_SUBTLE, cursor="hand2"
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

        top_accent = ctk.CTkFrame(card, fg_color="#1e3a5f", height=4, corner_radius=2)
        top_accent.pack(fill="x", padx=18, pady=(14, 0))

        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.pack(fill="x", padx=20, pady=(12, 6))

        right_title = ctk.CTkFrame(header_row, fg_color="transparent")
        right_title.pack(side="right")

        icon_holder = ctk.CTkLabel(
            header_row, text=icon, font=("Segoe UI", 24),
            fg_color="#0f243d", text_color=CYAN_ACCENT,
            width=48, height=48, corner_radius=12
        )
        icon_holder.pack(side="right", padx=(12, 0))

        ctk.CTkLabel(
            right_title, text=title_he,
            font=("Segoe UI", 18, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="e")

        ctk.CTkLabel(
            right_title, text=title_en,
            font=("Segoe UI", 11, "bold"), text_color=CYAN_ACCENT
        ).pack(anchor="e")

        num_lbl = ctk.CTkLabel(
            header_row, text=f"MOD // {num}",
            font=("Consolas", 11, "bold"), text_color=TEXT_SECONDARY
        )
        num_lbl.pack(side="left", anchor="n")

        desc_lbl = ctk.CTkLabel(
            card, text=desc, font=("Segoe UI", 12),
            text_color=TEXT_SECONDARY, justify="right", wraplength=410
        )
        desc_lbl.pack(anchor="e", padx=20, pady=(6, 12))

        footer_row = ctk.CTkFrame(card, fg_color="transparent")
        footer_row.pack(fill="x", side="bottom", padx=20, pady=(0, 16))

        tag_lbl = ctk.CTkLabel(
            footer_row, text=tag, font=("Segoe UI", 11, "bold"),
            text_color="#93c5fd", fg_color="#102542",
            corner_radius=8, padx=10, pady=4
        )
        tag_lbl.pack(side="right")

        enter_lbl = ctk.CTkLabel(
            footer_row, text="← כניסה למודול",
            font=("Segoe UI", 12, "bold"), text_color=CYAN_ACCENT
        )
        enter_lbl.pack(side="left")

        def on_enter(_):
            card.configure(fg_color=CARD_HOVER, border_color=BORDER_GLOW)
            top_accent.configure(fg_color=CYAN_ACCENT)
            enter_lbl.configure(text_color="#ffffff")

        def on_leave(_):
            card.configure(fg_color=CARD_BG, border_color=BORDER_SUBTLE)
            top_accent.configure(fg_color="#1e3a5f")
            enter_lbl.configure(text_color=CYAN_ACCENT)

        def on_press(_):
            self.on_click(action_name)

        widgets = [
            card, top_accent, header_row, right_title, icon_holder,
            num_lbl, desc_lbl, footer_row, tag_lbl, enter_lbl
        ]
        for child in right_title.winfo_children():
            widgets.append(child)

        for w in widgets:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", on_press)

    def open_camera_operations(self):
        self._clear_workspace()
        self.active_module_view = CameraOperationsView(
            self.workspace,
            username=self.username,
            role=self.role,
            on_back=self.render_home_view,
        )
        self.active_module_view.pack(fill="both", expand=True)

    def on_click(self, name):
        print(f"[Cyber Vault UI] נלחץ: {name} | משתמש: {self.username} ({self.role})")
        if name == "Camera Operations":
            self.open_camera_operations()
        elif name == "Tab: 🏠  בית":
            self.render_home_view()

    def handle_logout(self):
        self._clear_workspace()
        self.destroy()
        if callable(self.on_logout):
            self.on_logout()


class AuthApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ENC SECURE CAM — הזדהות מאובטחת")
        self.geometry("620x740")
        self.resizable(False, False)
        self.configure(fg_color=BG_OBSIDIAN)

        self.current_mode = "login"
        self.show_password = False
        self.dashboard_win = None
        self.submit_btn = None

        self.username_var = ctk.StringVar()
        self.password_var = ctk.StringVar()
        self.confirm_password_var = ctk.StringVar()

        self.logo_ctk_img = self._load_logo()

        self._build_top_bar()
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=44, pady=16)

        self.bind("<Return>", self.submit_form)
        self.render_auth_card()

    def _load_logo(self):
        if not HAS_PIL:
            return None
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "image_0.png")
        if not os.path.exists(logo_path):
            return None
        try:
            pil_img = Image.open(logo_path)
            target_w = 280
            ratio = target_w / float(pil_img.size[0])
            target_h = max(70, min(175, int(float(pil_img.size[1]) * ratio)))
            return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(target_w, target_h))
        except Exception as e:
            print(f"Error loading logo: {e}")
            return None

    def _build_top_bar(self):
        top_bar = ctk.CTkFrame(
            self, fg_color=PANEL_DARK, height=68,
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE
        )
        top_bar.pack(fill="x", side="top")
        top_bar.pack_propagate(False)

        brand = ctk.CTkFrame(top_bar, fg_color="transparent")
        brand.pack(side="left", padx=22)

        ctk.CTkLabel(
            brand, text="◈", font=("Segoe UI", 20, "bold"),
            text_color=CYAN_ACCENT, fg_color="#0c253b",
            width=38, height=38, corner_radius=10
        ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            brand, text="ENC SECURE CAM",
            font=("Segoe UI", 16, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="left")

        status_pill = ctk.CTkFrame(
            top_bar, fg_color="#072923", corner_radius=20,
            border_width=1, border_color="#065f46"
        )
        status_pill.pack(side="right", padx=22)

        ctk.CTkLabel(
            status_pill, text="●  הצפנה פעילה",
            font=("Segoe UI", 11, "bold"), text_color=EMERALD
        ).pack(padx=12, pady=4)

    def set_status(self, msg, color="#fda4af"):
        if hasattr(self, "status_label") and self.status_label.winfo_exists():
            self.status_label.configure(text=msg, text_color=color)

    def _set_submit_enabled(self, enabled):
        if self.submit_btn is not None and self.submit_btn.winfo_exists():
            self.submit_btn.configure(state="normal" if enabled else "disabled")

    def toggle_password_visibility(self):
        self.show_password = not self.show_password
        show_char = "" if self.show_password else "*"
        self.password_entry.configure(show=show_char)
        if hasattr(self, "confirm_entry") and self.confirm_entry.winfo_exists():
            self.confirm_entry.configure(show=show_char)

        eye_text = "🙈" if self.show_password else "👁"
        eye_color = CYAN_ACCENT if self.show_password else TEXT_SECONDARY
        for btn in getattr(self, "eye_buttons", []):
            if btn.winfo_exists():
                btn.configure(text=eye_text, text_color=eye_color)

    def _create_field(self, parent, label_text, variable, placeholder, is_password=False):
        ctk.CTkLabel(
            parent, text=label_text,
            font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="e", pady=(5, 2))

        box = ctk.CTkFrame(
            parent, fg_color=INPUT_BG, corner_radius=12,
            border_width=1.5, border_color=BORDER_SUBTLE
        )
        box.pack(fill="x")

        entry = ctk.CTkEntry(
            box, textvariable=variable, placeholder_text=placeholder,
            fg_color="transparent", border_width=0,
            text_color=TEXT_PRIMARY, placeholder_text_color=TEXT_SECONDARY,
            font=("Segoe UI", 13), height=36, justify="right",
            show=("*" if (is_password and not self.show_password) else "")
        )
        entry.pack(side="right", fill="x", expand=True, padx=(8, 12))

        def on_focus_in(_):
            box.configure(border_color=BORDER_GLOW)

        def on_focus_out(_):
            box.configure(border_color=BORDER_SUBTLE)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

        if is_password:
            eye_btn = ctk.CTkButton(
                box, text=("🙈" if self.show_password else "👁"),
                width=36, height=30, corner_radius=8,
                fg_color="transparent", hover_color=CARD_HOVER,
                text_color=(CYAN_ACCENT if self.show_password else TEXT_SECONDARY),
                font=("Segoe UI", 14), command=self.toggle_password_visibility
            )
            eye_btn.pack(side="left", padx=(8, 0))
            self.eye_buttons.append(eye_btn)

        return entry

    def render_auth_card(self):
        for child in self.main_container.winfo_children():
            child.destroy()
        self.eye_buttons = []
        self.submit_btn = None

        is_login = self.current_mode == "login"

        card = ctk.CTkFrame(
            self.main_container, fg_color=CARD_BG, corner_radius=20,
            border_width=1.5, border_color=BORDER_SUBTLE
        )
        card.pack(fill="both", expand=True)

        top_accent = ctk.CTkFrame(card, fg_color=CYAN_ACCENT, height=4, corner_radius=2)
        top_accent.pack(fill="x", padx=24, pady=(12, 0))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=32, pady=(10, 16))

        if self.logo_ctk_img:
            ctk.CTkLabel(inner, image=self.logo_ctk_img, text="").pack(pady=(2, 8))

        header_row = ctk.CTkFrame(inner, fg_color="transparent")
        header_row.pack(fill="x", pady=(2, 2))

        ctk.CTkLabel(
            header_row,
            text="התחברות למערכת" if is_login else "יצירת חשבון חדש",
            font=("Segoe UI", 21, "bold"), text_color=TEXT_PRIMARY
        ).pack(side="right")

        ctk.CTkLabel(
            header_row,
            text="AUTH // LOGIN" if is_login else "AUTH // REGISTER",
            font=("Consolas", 11, "bold"), text_color=CYAN_ACCENT,
            fg_color="#0f243d", corner_radius=8, padx=10, pady=4
        ).pack(side="left")

        ctk.CTkLabel(
            inner,
            text=(
                "הזן פרטי משתמש לגישה לכספת הצילומים המוצפנים וללוח הבקרה"
                if is_login else
                "הרשם למערכת כדי לקבל גישה מאובטחת בהתאם להרשאות החשבון"
            ),
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY
        ).pack(anchor="e", pady=(0, 6))

        self.username_entry = self._create_field(
            inner, "שם משתמש", self.username_var, "הכנס שם משתמש", is_password=False
        )
        self.password_entry = self._create_field(
            inner, "סיסמה", self.password_var, "הכנס סיסמה", is_password=True
        )
        if not is_login:
            self.confirm_entry = self._create_field(
                inner, "אימות סיסמה", self.confirm_password_var, "הזן שוב את הסיסמה", is_password=True
            )

        self.status_label = ctk.CTkLabel(
            inner, text="", font=("Segoe UI", 12, "bold"), text_color="#fda4af"
        )
        self.status_label.pack(anchor="e", pady=(6, 2))

        self.submit_btn = ctk.CTkButton(
            inner,
            text="התחבר לכספת" if is_login else "הרשם למערכת",
            fg_color=BLUE_ACCENT, hover_color="#1d4ed8",
            border_width=1, border_color=BORDER_GLOW,
            text_color="#ffffff", font=("Segoe UI", 14, "bold"),
            height=40, corner_radius=12, command=self.submit_form
        )
        self.submit_btn.pack(fill="x", pady=(4, 8))

        switch_row = ctk.CTkFrame(inner, fg_color="transparent")
        switch_row.pack(fill="x")

        ctk.CTkLabel(
            switch_row,
            text="אין לך חשבון עדיין?" if is_login else "כבר יש לך חשבון פעיל?",
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY
        ).pack(side="right")

        ctk.CTkButton(
            switch_row,
            text="צור חשבון חדש" if is_login else "חזור להתחברות",
            fg_color="transparent", hover_color=CARD_HOVER,
            text_color=CYAN_ACCENT, font=("Segoe UI", 12, "bold"),
            width=120, height=28, corner_radius=8, command=self.switch_mode
        ).pack(side="left")

        self.username_entry.focus_set()

    def switch_mode(self):
        self.current_mode = "register" if self.current_mode == "login" else "login"
        self.password_var.set("")
        self.confirm_password_var.set("")
        self.render_auth_card()

    def submit_form(self, _event=None):
        if self.submit_btn is not None and self.submit_btn.winfo_exists():
            if str(self.submit_btn.cget("state")) == "disabled":
                return

        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            self.set_status("יש למלא שם משתמש וסיסמה", "#fda4af")
            return

        if self.current_mode == "register":
            confirm = self.confirm_password_var.get()
            if password != confirm:
                self.set_status("הסיסמאות אינן תואמות", "#fda4af")
                return

        self._set_submit_enabled(False)
        self.set_status("מבצע תקשורת מאובטחת מול השרת...", CYAN_ACCENT)
        self.update_idletasks()

        try:
            res = send_request(self.current_mode, username, password)
            if isinstance(res, str):
                res = json.loads(res)
            if not isinstance(res, dict):
                res = {"code": 500, "message": "תגובה לא תקינה מהשרת"}
        except Exception as exc:
            self._set_submit_enabled(True)
            self.set_status(f"שגיאת חיבור לשרת: {exc}", "#fda4af")
            return

        code = res.get("code", 500)
        message = res.get("message", "")

        if code == 200:
            if self.current_mode == "register":
                self._set_submit_enabled(True)
                self.set_status(message or "החשבון נוצר בהצלחה! ניתן להתחבר", EMERALD)
                self.password_var.set("")
                self.confirm_password_var.set("")
                self.current_mode = "login"
                self.render_auth_card()
                self.set_status("החשבון נוצר בהצלחה! הזן פרטים להתחברות", EMERALD)
            else:
                role = res.get("role", "משתמש")
                self.set_status(message or "התחברות הצליחה!", EMERALD)
                self.open_dashboard(username, role)
        else:
            self._set_submit_enabled(True)
            self.set_status(message or f"שגיאה ({code})", "#fda4af")

    def open_dashboard(self, username, role):
        if self.dashboard_win is not None and self.dashboard_win.winfo_exists():
            self.dashboard_win.destroy()
        self.withdraw()
        self.dashboard_win = CyberVaultDashboardGUI(
            self,
            on_logout=self.on_dashboard_logout,
            username=username,
            role=role,
        )

    def on_dashboard_logout(self):
        self.dashboard_win = None
        self.password_var.set("")
        self.confirm_password_var.set("")
        self._set_submit_enabled(True)
        self.deiconify()
        self.lift()
        self.focus_force()
        self.render_auth_card()


if __name__ == "__main__":
    app = AuthApp()
    app.mainloop()