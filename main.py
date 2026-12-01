import os  # מייבא את מודול מערכת ההפעלה לעבודה עם נתיבי קבצים ובדיקת קיום קבצים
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


class CyberVaultDashboardGUI(ctk.CTkToplevel):  # מגדיר את מחלקת חלון לוח הבקרה הראשי כיורש של CTkToplevel
    def __init__(self, master, on_logout, username="מנהל", role="מנהל מערכת"):  # בנאי המחלקה המקבל את חלון האב, פונקציית התנתקות, שם משתמש ותפקיד
        super().__init__(master)  # מאתחל את מחלקת האב CTkToplevel מול חלון האב master
        self.on_logout = on_logout  # שומר את פונקציית ה-callback שתופעל בעת התנתקות מהמערכת
        self.username = username  # שומר את שם המשתמש המחובר כמשתנה מופע
        self.role = role  # שומר את תפקיד/הרשאת המשתמש המחובר כמשתנה מופע

        self.title("ENC SECURE CAM — Command & Encrypted Vault")  # מגדיר את כותרת החלון העליונה של לוח הבקרה
        self.geometry("1040x700")  # קובע את מידות החלון: 1040 פיקסלים רוחב על 700 פיקסלים גובה
        self.resizable(False, False)  # נועל את החלון ומונע מהמשתמש לשנות את רוחבו או גובהו
        self.configure(fg_color=BG_OBSIDIAN)  # מגדיר את צבע הרקע של החלון לצבע האובסידיאן הכהה
        self.protocol("WM_DELETE_WINDOW", self.handle_logout)  # קובע שסגירת החלון בכפתור ה-X תפעיל התנתקות מסודרת
        self.setup_ui()  # קורא למתודה הבונה ומסדרת את כל רכיבי הממשק של לוח הבקרה
        self.lift()  # מעלה את חלון לוח הבקרה לקדמת המסך מעל חלונות אחרים
        self.focus_force()  # מעביר את פוקוס הקלט אל חלון לוח הבקרה

    def setup_ui(self):  # מתודה הבונה את הסרגל העליון, סרגל הניווט התחתון ואזור הכרטיסים המרכזי
        # --- 1. סרגל עליון ---
        top_bar = ctk.CTkFrame(  # מתחיל יצירת מסגרת עבור הסרגל העליון
            self, fg_color=PANEL_DARK, height=74,  # משייך לחלון, קובע רקע פאנל כהה וגובה 74 פיקסלים
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE  # קובע פינות ישרות ומסגרת עדינה בעובי פיקסל אחד
        )  # מסיים את הגדרת מסגרת הסרגל העליון
        top_bar.pack(fill="x", side="top")  # ממקם את הסרגל בראש החלון ומותח אותו לכל הרוחב
        top_bar.pack_propagate(False)  # מונע מהסרגל לשנות גובה או להתכווץ לפי התוכן שבתוכו

        left_group = ctk.CTkFrame(top_bar, fg_color="transparent")  # יוצר מיכל שקוף ללוגו והכותרות בצד שמאל של הסרגל
        left_group.pack(side="left", padx=24)  # מצמיד את המיכל לצד שמאל עם מרווח אופקי של 24 פיקסלים

        brand_mark = ctk.CTkLabel(  # מתחיל יצירת תווית אייקון גיאומטרי לסמל המערכת
            left_group, text="◈", font=("Segoe UI", 22, "bold"),  # מגדיר את סמל המעוין והגופן המודגש בגודל 22
            text_color=CYAN_ACCENT, fg_color="#0c253b",  # קובע צבע טקסט ציאן ורקע כחול כהה לתג הסמל
            width=42, height=42, corner_radius=10  # קובע גודל ריבועי של 42x42 פיקסלים ופינות מעוגלות
        )  # מסיים את יצירת תווית סמל המערכת
        brand_mark.pack(side="left", padx=(0, 12))  # ממקם את הסמל משמאל עם רווח של 12 פיקסלים מימינו

        brand_titles = ctk.CTkFrame(left_group, fg_color="transparent")  # יוצר מיכל שקוף לכותרות המותג ליד הסמל
        brand_titles.pack(side="left")  # ממקם את מיכל הכותרות משמאל מימין לסמל

        ctk.CTkLabel(  # יוצר תווית עבור שם המערכת הראשי
            brand_titles, text="ENC SECURE CAM",  # מגדיר את טקסט שם המערכת באנגלית
            font=("Segoe UI", 18, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בגודל 18 וצבע טקסט בהיר
        ).pack(anchor="w")  # אורז ומיישר את שם המערכת לצד שמאל

        ctk.CTkLabel(  # יוצר תווית עבור כותרת המשנה של המערכת
            brand_titles, text="ENCRYPTED SURVEILLANCE & ACCESS CONTROL",  # מגדיר את תיאור המערכת באנגלית
            font=("Segoe UI", 10, "bold"), text_color=CYAN_ACCENT  # קובע גופן קטן מודגש בצבע הדגשה ציאן
        ).pack(anchor="w")  # אורז ומיישר את כותרת המשנה לצד שמאל

        status_pill = ctk.CTkFrame(  # מתחיל יצירת תג סטטוס אליפטי המראה שההצפנה פעילה
            top_bar, fg_color="#072923", corner_radius=20,  # קובע רקע ירקרק כהה מאוד ופינות מעוגלות לתג
            border_width=1, border_color="#065f46"  # מוסיף קו גבול ירוק כהה בעובי פיקסל אחד
        )  # מסיים יצירת תג הסטטוס
        status_pill.pack(side="left", padx=12)  # ממקם את תג הסטטוס משמאל למרכז הסרגל עם מרווח אופקי

        ctk.CTkLabel(  # יוצר תווית טקסט לחיווי מצב ההצפנה בתוך תג הסטטוס
            status_pill, text="●  הצפנה פעילה  |  מצב מאובטח",  # מגדיר טקסט חיווי עם נקודה ירוקה
            font=("Segoe UI", 11, "bold"), text_color=EMERALD  # קובע גופן מודגש וצבע ירוק אזמרגד
        ).pack(padx=14, pady=5)  # אורז עם ריפוד פנימי של 14 אופקית ו-5 אנכית

        right_group = ctk.CTkFrame(top_bar, fg_color="transparent")  # יוצר מיכל שקוף לצד ימין עבור פרופיל והתנתקות
        right_group.pack(side="right", padx=24)  # מצמיד את המיכל לצד ימין עם מרווח אופקי של 24 פיקסלים

        logout_btn = ctk.CTkButton(  # מתחיל יצירת כפתור התנתקות בצבע אדמדם כהה
            right_group, text="התנתקות  ↪", width=114, height=36,  # קובע טקסט כפתור ומידות קבועות 114x36
            corner_radius=10, fg_color="#2a1219", hover_color="#3f1722",  # קובע פינות מעוגלות וצבעי רקע רגיל ובריחוף
            border_width=1, border_color="#7f1d1d",  # קובע מסגרת אדומה כהה בעובי פיקסל אחד
            text_color="#fda4af", font=("Segoe UI", 12, "bold"),  # קובע צבע טקסט ורוד-אדמדם בהיר וגופן מודגש
            command=self.handle_logout  # מחבר את לחיצת הכפתור לפונקציית ההתנתקות handle_logout
        )  # מסיים יצירת כפתור ההתנתקות
        logout_btn.pack(side="right", padx=(14, 0))  # ממקם את כפתור ההתנתקות בצד ימין עם מרווח של 14 פיקסלים משמאלו

        profile_chip = ctk.CTkFrame(  # מתחיל יצירת תג פרופיל המציג את פרטי המשתמש המחובר
            right_group, fg_color=CARD_BG, corner_radius=10,  # קובע רקע כרטיס כהה ופינות מעוגלות ברדיוס 10
            border_width=1, border_color=BORDER_SUBTLE  # קובע מסגרת עדינה בעובי פיקסל אחד
        )  # מסיים יצירת תג הפרופיל
        profile_chip.pack(side="right")  # ממקם את תג הפרופיל משמאל לכפתור ההתנתקות

        ctk.CTkLabel(  # יוצר תווית המציגה את שם המשתמש ותפקידו בתוך תג הפרופיל
            profile_chip,  # משייך את התווית למסגרת תג הפרופיל
            text=f"👤  {self.username}   •   {self.role}",  # מרכיב מחרוזת דינמית עם אייקון, שם משתמש ותפקיד
            font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בצבע טקסט בהיר
        ).pack(padx=14, pady=7)  # אורז את התווית עם ריפוד פנימי נוח

        # --- 2. סרגל ניווט תחתון ---
        bottom_bar = ctk.CTkFrame(  # מתחיל יצירת מסגרת סרגל הניווט התחתון
            self, fg_color=PANEL_DARK, height=62,  # קובע רקע כהה וגובה קבוע של 62 פיקסלים
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE  # קובע פינות ישרות ומסגרת עדינה
        )  # מסיים יצירת מסגרת הסרגל התחתון
        bottom_bar.pack(fill="x", side="bottom")  # מצמיד את הסרגל לתחתית החלון לרוחב המלא
        bottom_bar.pack_propagate(False)  # מונע מהסרגל להתכווץ ושומר על גובה 62 פיקסלים

        nav_box = ctk.CTkFrame(bottom_bar, fg_color="transparent")  # יוצר מיכל פנימי שקוף למרכוז כפתורי הניווט
        nav_box.pack(expand=True)  # ממקם את מיכל הכפתורים בדיוק במרכז הסרגל התחתון

        nav_items = [  # פותח רשימת הגדרות עבור 4 לשוניות הניווט התחתונות
            ("👤  פרופיל", False),  # פריט לשונית פרופיל (אינו פעיל כברירת מחדל)
            ("🔔  התראות", False),  # פריט לשונית התראות (אינו פעיל כברירת מחדל)
            ("⚙️  הגדרות", False),  # פריט לשונית הגדרות (אינו פעיל כברירת מחדל)
            ("🏠  בית", True)  # פריט לשונית בית (מסומנת כפעילה כעת)
        ]  # סוגר את רשימת לשוניות הניווט

        for label, is_active in nav_items:  # לולאה העוברת על כל לשונית ומצב הפעילות שלה
            btn = ctk.CTkButton(  # מתחיל יצירת כפתור ניווט עבור הלשונית הנוכחית
                nav_box, text=label, width=145, height=40,  # קובע את טקסט הלשונית ומידות 145x40 פיקסלים
                corner_radius=10,  # קובע פינות מעוגלות לכפתור הניווט
                fg_color="#132b47" if is_active else "transparent",  # צובע רקע כחלחל ללשונית פעילה ושקוף לאחרת
                hover_color="#173456" if is_active else "#182235",  # קובע צבע ריחוף מותאם לפי מצב פעילות
                border_width=1 if is_active else 0,  # מציג מסגרת בעובי פיקסל רק ללשונית הפעילה
                border_color="#1d4ed8" if is_active else PANEL_DARK,  # קובע צבע מסגרת כחול ללשונית פעילה
                text_color=CYAN_ACCENT if is_active else TEXT_SECONDARY,  # מדגיש את הטקסט בציאן אם פעילה או באפור אם לא
                font=("Segoe UI", 13, "bold" if is_active else "normal"),  # מדגיש גופן ללשונית פעילה ומשאיר רגיל לאחרות
                command=lambda name=label: self.on_click(f"Tab: {name.strip()}")  # מחבר את הלחיצה לקריאה ל-on_click עם שם הלשונית
            )  # מסיים יצירת כפתור הלשונית
            btn.pack(side="left", padx=10)  # ממקם את הכפתורים בשורה משמאל לימין עם רווח של 10 פיקסלים

        # --- 3. אזור מרכזי ---
        workspace = ctk.CTkFrame(self, fg_color="transparent")  # יוצר מיכל מרכזי שקוף עבור הבאנר ורשת הכרטיסים
        workspace.pack(fill="both", expand=True, padx=28, pady=20)  # מותח את אזור העבודה על כל השטח שנותר עם שוליים

        hero_banner = ctk.CTkFrame(  # מתחיל יצירת באנר הכותרת העליון בתוך אזור העבודה
            workspace, fg_color=PANEL_DARK, corner_radius=16,  # קובע רקע כהה ופינות מעוגלות ברדיוס 16
            border_width=1, border_color=BORDER_SUBTLE  # מוסיף מסגרת עדינה סביב הבאנר
        )  # מסיים יצירת מסגרת הבאנר
        hero_banner.pack(fill="x", pady=(0, 16))  # ממקם את הבאנר לרוחב העליון עם מרווח תחתון של 16 פיקסלים

        hero_inner = ctk.CTkFrame(hero_banner, fg_color="transparent")  # יוצר מיכל פנימי שקוף ליישור טקסטי הבאנר
        hero_inner.pack(fill="x", padx=22, pady=14)  # מותח את המיכל הפנימי עם ריפוד של 22 אופקית ו-14 אנכית

        ctk.CTkLabel(  # יוצר תווית לכותרת הראשית של לוח הבקרה בתוך הבאנר
            hero_inner, text="לוח בקרה ראשי — ניהול מערכת צילום מאובטחת",  # מגדיר את הכותרת הראשית בעברית
            font=("Segoe UI", 19, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בגודל 19 וצבע טקסט ראשי
        ).pack(side="right")  # מצמיד את הכותרת לצד ימין של הבאנר

        ctk.CTkLabel(  # יוצר תווית לתיאור המשני של יכולות המערכת בתוך הבאנר
            hero_inner, text="סינון צילומים, תפעול מצלמה, יומן פעילות וגישה לקבצים מוצפנים",  # מגדיר את טקסט ההסבר בעברית
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY  # קובע גופן בגודל 12 בצבע אפור משני
        ).pack(side="left")  # מצמיד את התיאור לצד שמאל של הבאנר

        grid = ctk.CTkFrame(workspace, fg_color="transparent")  # יוצר מסגרת שקופה שתכיל את רשת 2x2 של הכרטיסים
        grid.pack(fill="both", expand=True)  # מותח את הרשת על כל השטח הפנוי מתחת לבאנר

        grid.columnconfigure(0, weight=1, uniform="c")  # קובע משקל ורוחב שווה לעמודה 0 ברשת
        grid.columnconfigure(1, weight=1, uniform="c")  # קובע משקל ורוחב שווה לעמודה 1 ברשת
        grid.rowconfigure(0, weight=1, uniform="r")  # קובע משקל וגובה שווה לשורה 0 ברשת
        grid.rowconfigure(1, weight=1, uniform="r")  # קובע משקל וגובה שווה לשורה 1 ברשת

        cards_config = [  # פותח רשימה המגדירה את הנתונים של 4 כרטיסי המודולים במסך
            (  # פותח הגדרת כרטיס ראשון: חיפוש וסינון מתקדם
                0, 0, "01", "🔍",  # מיקום בשורה 0 עמודה 0, מזהה מודול 01, אייקון זכוכית מגדלת
                "חיפוש וסינון מתקדם",  # כותרת ראשית בעברית
                "Advanced Search & Filter",  # כותרת משנה באנגלית
                "איתור מהיר של הקלטות ואירועים לפי טווח תאריכים, שעות ופרמטרים מותאמים.",  # תיאור הפונקציונליות של הכרטיס
                "סינון לפי תאריך ושעה",  # טקסט התגית בתחתית הכרטיס
                "Search & Filter"  # שם הפעולה שיישלח בעת לחיצה על הכרטיס
            ),  # סוגר הגדרת כרטיס ראשון
            (  # פותח הגדרת כרטיס שני: פעולות מצלמה
                0, 1, "02", "📹",  # מיקום בשורה 0 עמודה 1, מזהה מודול 02, אייקון מצלמה
                "פעולות מצלמה",  # כותרת ראשית בעברית
                "Camera Operations",  # כותרת משנה באנגלית
                "שליטה שוטפת במצלמה, בדיקת תקשורת מול השרת והפעלה או עצירה של צילום והקלטה.",  # תיאור הפונקציונליות של הכרטיס
                "תפעול וחיבור שרת",  # טקסט התגית בתחתית הכרטיס
                "Camera Operations"  # שם הפעולה שיישלח בעת לחיצה על הכרטיס
            ),  # סוגר הגדרת כרטיס שני
            (  # פותח הגדרת כרטיס שלישי: יומן אבטחה מוגן
                1, 0, "03", "🛡️",  # מיקום בשורה 1 עמודה 0, מזהה מודול 03, אייקון מגן
                "יומן אבטחה מוגן",  # כותרת ראשית בעברית
                "Security Logs",  # כותרת משנה באנגלית
                "תיעוד מפורט ומוגן של התחברויות, פעולות משתמשים ואירועי גישה במערכת.",  # תיאור הפונקציונליות של הכרטיס
                "מעקב פעילות והרשאות",  # טקסט התגית בתחתית הכרטיס
                "Security Logs"  # שם הפעולה שיישלח בעת לחיצה על הכרטיס
            ),  # סוגר הגדרת כרטיס שלישי
            (  # פותח הגדרת כרטיס רביעי: צילומים מוצפנים
                1, 1, "04", "🔐",  # מיקום בשורה 1 עמודה 1, מזהה מודול 04, אייקון תיקייה/מנעול
                "צילומים מוצפנים",  # כותרת ראשית בעברית
                "Encrypted Recordings",  # כותרת משנה באנגלית
                "צפייה וניהול מבוקרים של קובצי וידאו השמורים בהצפנה ופתיחתם למשתמשים מורשים.",  # תיאור הפונקציונליות של הכרטיס
                "גישה לכספת המוצפנת",  # טקסט התגית בתחתית הכרטיס
                "Encrypted Recordings"  # שם הפעולה שיישלח בעת לחיצה על הכרטיס
            )  # סוגר הגדרת כרטיס רביעי
        ]  # סוגר את רשימת ההגדרות של 4 הכרטיסים

        for r, c, num, icon, title_he, title_en, desc, tag, action in cards_config:  # לולאה הפורקת כל תצורת כרטיס ויוצרת אותו ברשת
            self.create_vault_card(grid, r, c, num, icon, title_he, title_en, desc, tag, action)  # קורא למתודה לבניית כרטיס יחיד ברשת

    def create_vault_card(self, parent, row, col, num, icon, title_he, title_en, desc, tag, action_name):  # מתודה הבונה כרטיס מודול בודד עם אפקטי ריחוף ולחיצה
        card = ctk.CTkFrame(  # מתחיל יצירת מסגרת הכרטיס החיצונית
            parent, fg_color=CARD_BG, corner_radius=18,  # משייך לרשת, קובע רקע כרטיס ופינות מעוגלות
            border_width=1.5, border_color=BORDER_SUBTLE, cursor="hand2"  # מוסיף מסגרת עדינה וסמן יד להמחשת לחיצות
        )  # מסיים יצירת מסגרת הכרטיס
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")  # ממקם את הכרטיס בתא ה-grid ומותח אותו לכל הכיוונים

        top_accent = ctk.CTkFrame(card, fg_color="#1e3a5f", height=4, corner_radius=2)  # יוצר פס הדגשה דק בגובה 4 פיקסלים בחלק העליון
        top_accent.pack(fill="x", padx=18, pady=(14, 0))  # ממקם את הפס לרוחב הכרטיס עם מרווחים פנימיים

        header_row = ctk.CTkFrame(card, fg_color="transparent")  # יוצר שורה עליונה שקופה עבור האייקון, הכותרות ומספר המודול
        header_row.pack(fill="x", padx=20, pady=(12, 6))  # מותח את שורת הכותרת לרוחב הכרטיס

        right_title = ctk.CTkFrame(header_row, fg_color="transparent")  # יוצר מיכל שקוף לכותרת העברית והאנגלית בצד ימין
        right_title.pack(side="right")  # מצמיד את מיכל הכותרות לצד ימין

        icon_holder = ctk.CTkLabel(  # מתחיל יצירת קובייה מעוגלת להצגת אייקון הכרטיס
            header_row, text=icon, font=("Segoe UI", 24),  # מגדיר את האייקון וגודל הגופן ל-24
            fg_color="#0f243d", text_color=CYAN_ACCENT,  # מגדיר רקע כחול כהה ואייקון בצבע ציאן
            width=48, height=48, corner_radius=12  # מגדיר גודל קבוע של 48x48 פיקסלים ופינות מעוגלות
        )  # מסיים יצירת קוביית האייקון
        icon_holder.pack(side="right", padx=(12, 0))  # ממקם את האייקון מימין לכותרות עם רווח משמאלו

        ctk.CTkLabel(  # יוצר את תווית הכותרת הראשית בעברית בתוך right_title
            right_title, text=title_he,  # מגדיר את הטקסט העברי של שם המודול
            font=("Segoe UI", 18, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בגודל 18 וצבע בהיר
        ).pack(anchor="e")  # אורז ומיישר לימין (מזרח)

        ctk.CTkLabel(  # יוצר את תווית כותרת המשנה באנגלית בתוך right_title
            right_title, text=title_en,  # מגדיר את הטקסט האנגלי של שם המודול
            font=("Segoe UI", 11, "bold"), text_color=CYAN_ACCENT  # קובע גופן מודגש בגודל 11 וצבע ציאן
        ).pack(anchor="e")  # אורז ומיישר לימין (מזרח)

        num_lbl = ctk.CTkLabel(  # יוצר תווית למספר הסידורי של המודול בצד שמאל
            header_row, text=f"MOD // {num}",  # מציג פורמט טכני של מספר המודול
            font=("Consolas", 11, "bold"), text_color=TEXT_SECONDARY  # קובע גופן מונוספייס טכני בצבע אפור משני
        )  # מסיים יצירת תווית מספר המודול
        num_lbl.pack(side="left", anchor="n")  # מצמיד לשמאל ולחלק העליון של השורה

        desc_lbl = ctk.CTkLabel(  # יוצר תווית עבור טקסט התיאור המלא של הכרטיס
            card, text=desc, font=("Segoe UI", 12),  # מגדיר את טקסט התיאור בגודל 12
            text_color=TEXT_SECONDARY, justify="right", wraplength=410  # מיישר שורות לימין ושובר שורה אוטומטית ברוחב 410
        )  # מסיים יצירת תווית התיאור
        desc_lbl.pack(anchor="e", padx=20, pady=(6, 12))  # ממקם את התיאור מיושר לימין עם מרווחים

        footer_row = ctk.CTkFrame(card, fg_color="transparent")  # יוצר שורת תחתית שקופה לתגית וקישור הכניסה
        footer_row.pack(fill="x", side="bottom", padx=20, pady=(0, 16))  # מצמיד את השורה לתחתית הכרטיס

        tag_lbl = ctk.CTkLabel(  # יוצר תגית קצרה המדגישה את נושא המודול
            footer_row, text=tag, font=("Segoe UI", 11, "bold"),  # מגדיר את טקסט התגית בגופן מודגש
            text_color="#93c5fd", fg_color="#102542",  # קובע צבע טקסט תכלת בהיר ורקע כחול עמוק
            corner_radius=8, padx=10, pady=4  # קובע פינות מעוגלות וריפוד פנימי לתגית
        )  # מסיים יצירת התגית
        tag_lbl.pack(side="right")  # מצמיד את התגית לצד ימין של השורה התחתונה

        enter_lbl = ctk.CTkLabel(  # יוצר תווית פעולה המזמינה כניסה למודול
            footer_row, text="← כניסה למודול",  # מגדיר את הטקסט עם חץ שמאלה
            font=("Segoe UI", 12, "bold"), text_color=CYAN_ACCENT  # קובע גופן מודגש בצבע ציאן
        )  # מסיים יצירת תווית הכניסה
        enter_lbl.pack(side="left")  # מצמיד את תווית הכניסה לצד שמאל של השורה התחתונה

        def on_enter(_):  # פונקציה המופעלת אוטומטית בעת כניסת סמן העכבר לשטח הכרטיס
            card.configure(fg_color=CARD_HOVER, border_color=BORDER_GLOW)  # משנה את רקע הכרטיס לגוון בהיר ומאיר את המסגרת
            top_accent.configure(fg_color=CYAN_ACCENT)  # מדגיש את הפס העליון בצבע ציאן בוהק
            enter_lbl.configure(text_color="#ffffff")  # מאיר את טקסט "כניסה למודול" ללבן מלא

        def on_leave(_):  # פונקציה המופעלת אוטומטית בעת יציאת סמן העכבר משטח הכרטיס
            card.configure(fg_color=CARD_BG, border_color=BORDER_SUBTLE)  # מחזיר את רקע הכרטיס והמסגרת למצב ברירת המחדל
            top_accent.configure(fg_color="#1e3a5f")  # מחזיר את הפס העליון לצבע כחול כהה
            enter_lbl.configure(text_color=CYAN_ACCENT)  # מחזיר את צבע טקסט הכניסה לציאן

        def on_press(_):  # פונקציה המופעלת בלחיצת עכבר על כל חלק בכרטיס
            self.on_click(action_name)  # מעביר את שם הפעולה למטפל הלחיצות הראשי on_click

        widgets = [  # אוסף לרשימה את כל הווידג'טים המרכיבים את הכרטיס לצורך חיבור אירועים אחיד
            card, top_accent, header_row, right_title, icon_holder,  # שורה ראשונה של רכיבי הכרטיס
            num_lbl, desc_lbl, footer_row, tag_lbl, enter_lbl  # שורה שנייה של רכיבי הכרטיס
        ]  # סוגר את רשימת הווידג'טים
        for child in right_title.winfo_children():  # עובר גם על תוויות הכותרת הפנימיות שבתוך right_title
            widgets.append(child)  # מוסיף כל תווית כותרת לרשימה כדי שגם לחיצה עליה תגיב

        for w in widgets:  # עובר בלולאה על כל הרכיבים של הכרטיס
            w.bind("<Enter>", on_enter)  # מחבר אירוע כניסת עכבר לפונקציית on_enter
            w.bind("<Leave>", on_leave)  # מחבר אירוע יציאת עכבר לפונקציית on_leave
            w.bind("<Button-1>", on_press)  # מחבר לחיצת עכבר שמאלית לפונקציית on_press

    def on_click(self, name):  # מתודה המטפלת בלחיצה על כרטיס או כפתור ניווט בלוח הבקרה
        print(f"[Cyber Vault UI] נלחץ: {name} | משתמש: {self.username} ({self.role})")  # מדפיס למסוף את הפעולה שנלחצה ואת פרטי המשתמש

    def handle_logout(self):  # מתודה הסוגרת את לוח הבקרה ומחזירה את המשתמש למסך ההתחברות
        self.destroy()  # סוגר והורס את חלון לוח הבקרה הנוכחי
        if callable(self.on_logout):  # בודק שהועברה פונקציית התנתקות תקינה הניתנת לקריאה
            self.on_logout()  # מפעיל את פונקציית ה-callback לפתיחת מסך ההתחברות מחדש


class AuthApp(ctk.CTk):  # מגדיר את מחלקת החלון הראשי של האפליקציה לניהול מסך ההתחברות וההרשמה
    def __init__(self):  # בנאי המחלקה המאתחל את חלון ההזדהות ורכיביו
        super().__init__()  # מאתחל את חלון ה-CTk הראשי
        self.title("ENC SECURE CAM — הזדהות מאובטחת")  # מגדיר את כותרת חלון ההתחברות
        self.geometry("620x740")  # קובע מידות חלון של 620 פיקסלים רוחב על 740 גובה
        self.resizable(False, False)  # נועל את גודל החלון ומונע שינוי מידות ידני
        self.configure(fg_color=BG_OBSIDIAN)  # מגדיר את צבע הרקע של החלון לצבע אובסידיאן כהה

        self.current_mode = "login"  # מגדיר את מצב המסך ההתחלתי ל-"login" (התחברות)
        self.show_password = False  # מגדיר שהסיסמה מוסתרת כברירת מחדל
        self.dashboard_win = None  # מאתחל את משתנה חלון לוח הבקרה לריק (עדיין לא נפתח)
        self.submit_btn = None  # מאתחל הפניה לכפתור השליחה הראשי למניעת לחיצות כפולות

        self.username_var = ctk.StringVar()  # יוצר משתנה מחרוזת דינמי המקושר לשדה שם המשתמש
        self.password_var = ctk.StringVar()  # יוצר משתנה מחרוזת דינמי המקושר לשדה הסיסמה
        self.confirm_password_var = ctk.StringVar()  # יוצר משתנה מחרוזת דינמי המקושר לשדה אימות הסיסמה

        self.logo_ctk_img = self._load_logo()  # קורא לפונקציית הטעינה של הלוגו ושומר את התוצאה

        self._build_top_bar()  # בונה את הסרגל העליון הקבוע בחלון ההתחברות
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")  # יוצר מיכל שקוף מרכזי שיכיל את כרטיס הטופס
        self.main_container.pack(fill="both", expand=True, padx=44, pady=24)  # מותח את המיכל המרכזי עם שוליים סביבו

        self.bind("<Return>", self.submit_form)  # מחבר לחיצה על מקש Enter בחלון לשליחת הטופס (פעם אחת ברמת החלון)
        self.render_auth_card()  # מצייר לראשונה את כרטיס ההתחברות במרכז החלון

    def _load_logo(self):  # מתודת עזר הטוענת את קובץ תמונת הלוגו ומתאימה את מידותיו
        if not HAS_PIL:  # בודק האם ספריית Pillow זמינה; אם לא, מחזיר None
            return None  # מחזיר ערך ריק ללא לוגו
        logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "image_0.png")  # בונה את הנתיב המלא לקובץ image_0.png באותה תיקייה
        if not os.path.exists(logo_path):  # בודק האם קובץ התמונה אכן קיים בדיסק
            return None  # אם הקובץ לא נמצא, מחזיר None
        try:  # פותח בלוק ניסיון לטעינה ועיבוד של התמונה
            pil_img = Image.open(logo_path)  # פותח את קובץ התמונה באמצעות Pillow
            target_w = 190  # מגדיר את רוחב היעד של הלוגו ל-190 פיקסלים
            ratio = target_w / float(pil_img.size[0])  # מחשב את יחס השינוי בין רוחב היעד לרוחב המקורי
            target_h = max(36, min(72, int(float(pil_img.size[1]) * ratio)))  # מחשב גובה פרופורציונלי שמוגבל לטווח שבין 36 ל-72 פיקסלים
            return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(target_w, target_h))  # יוצר ומחזיר תמונת CTkImage מותאמת
        except Exception as e:  # תופס כל שגיאה שעלולה לקרות בפתיחת התמונה
            print(f"Error loading logo: {e}")  # מדפיס את פרטי השגיאה למסוף
            return None  # מחזיר None כדי שהתוכנית תמשיך לפעול גם בלי לוגו

    def _build_top_bar(self):  # מתודת עזר הבונה את הסרגל העליון של חלון ההזדהות
        top_bar = ctk.CTkFrame(  # מתחיל יצירת מסגרת הסרגל העליון
            self, fg_color=PANEL_DARK, height=68,  # קובע רקע פאנל כהה וגובה קבוע של 68 פיקסלים
            corner_radius=0, border_width=1, border_color=BORDER_SUBTLE  # קובע פינות ישרות ומסגרת דקה מסביב
        )  # מסיים הגדרת מסגרת הסרגל
        top_bar.pack(fill="x", side="top")  # ממקם את הסרגל בחלק העליון ומותח לרוחב החלון
        top_bar.pack_propagate(False)  # שומר על גובה קבוע של 68 פיקסלים ללא התכווצות

        brand = ctk.CTkFrame(top_bar, fg_color="transparent")  # יוצר מיכל שקוף לסמל ושם המערכת בצד שמאל
        brand.pack(side="left", padx=22)  # מצמיד את המיכל לשמאל עם רווח אופקי של 22 פיקסלים

        ctk.CTkLabel(  # מתחיל יצירת תווית סמל המערכת
            brand, text="◈", font=("Segoe UI", 20, "bold"),  # מציג את סמל המעוין בגופן מודגש בגודל 20
            text_color=CYAN_ACCENT, fg_color="#0c253b",  # צובע בציאן על רקע כחול כהה
            width=38, height=38, corner_radius=10  # קובע גודל 38x38 ופינות מעוגלות
        ).pack(side="left", padx=(0, 10))  # אורז משמאל עם מרווח של 10 פיקסלים מימין

        ctk.CTkLabel(  # מתחיל יצירת תווית שם המערכת
            brand, text="ENC SECURE CAM",  # קובע את טקסט שם המערכת
            font=("Segoe UI", 16, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בגודל 16 וצבע בהיר
        ).pack(side="left")  # ממקם מימין לסמל המעוין

        status_pill = ctk.CTkFrame(  # מתחיל יצירת תג חיווי הצפנה בצד ימין של הסרגל
            top_bar, fg_color="#072923", corner_radius=20,  # קובע רקע ירקרק כהה ופינות עגולות
            border_width=1, border_color="#065f46"  # קובע מסגרת ירוקה כהה בעובי פיקסל
        )  # מסיים הגדרת תג החיווי
        status_pill.pack(side="right", padx=22)  # מצמיד את תג החיווי לצד ימין עם מרווח אופקי

        ctk.CTkLabel(  # יוצר תווית טקסט לחיווי מצב הצפנה פעילה
            status_pill, text="●  הצפנה פעילה",  # מגדיר את טקסט החיווי עם נקודה ירוקה
            font=("Segoe UI", 11, "bold"), text_color=EMERALD  # קובע גופן מודגש בצבע ירוק אזמרגד
        ).pack(padx=12, pady=4)  # אורז עם ריפוד פנימי בתוך תג החיווי

    def set_status(self, msg, color="#fda4af"):  # מתודה לעדכון הודעת הסטטוס והצבע שלה על גבי הטופס
        if hasattr(self, "status_label") and self.status_label.winfo_exists():  # בודק שתווית הסטטוס קיימת ופעילה ב-GUI
            self.status_label.configure(text=msg, text_color=color)  # מעדכן את הטקסט ואת צבע הטקסט של התווית

    def _set_submit_enabled(self, enabled):  # מתודת עזר להפעלה או השבתה של כפתור השליחה בזמן בקשת רשת
        if self.submit_btn is not None and self.submit_btn.winfo_exists():  # מוודא שכפתור השליחה קיים בממשק
            self.submit_btn.configure(state="normal" if enabled else "disabled")  # מעדכן את מצב הכפתור למניעת לחיצות כפולות

    def toggle_password_visibility(self):  # מתודה המחליפה בין הצגת סיסמה גלויה להסתרתה בכוכביות
        self.show_password = not self.show_password  # הופך את הערך הבוליאני של מצב חשיפת הסיסמה
        show_char = "" if self.show_password else "*"  # בוחר תו ריק להצגה גלויה או "*" להסתרה
        self.password_entry.configure(show=show_char)  # מחיל את מצב ההצגה/הסתרה על שדה הסיסמה
        if hasattr(self, "confirm_entry") and self.confirm_entry.winfo_exists():  # בודק אם שדה אימות הסיסמה קיים כעת (במצב הרשמה)
            self.confirm_entry.configure(show=show_char)  # מחיל את אותו מצב הצגה/הסתרה גם על שדה אימות הסיסמה

        eye_text = "🙈" if self.show_password else "👁"  # בוחר אימוג'י מתאים לפי מצב חשיפת הסיסמה
        eye_color = CYAN_ACCENT if self.show_password else TEXT_SECONDARY  # בוחר צבע ציאן כשהסיסמה גלויה ואפור כשהיא מוסתרת
        for btn in getattr(self, "eye_buttons", []):  # עובר בלולאה על כל כפתורי העין שנוצרו במסך הנוכחי
            if btn.winfo_exists():  # מוודא שהכפתור עדיין קיים ולא נהרס
                btn.configure(text=eye_text, text_color=eye_color)  # מעדכן את הטקסט והצבע של כפתור העין

    def render_auth_card(self):  # מתודה הבונה ומציירת מחדש את כרטיס ההתחברות או ההרשמה
        for child in self.main_container.winfo_children():  # עובר על כל הרכיבים הקיימים בתוך המיכל המרכזי
            child.destroy()  # מסיר והורס כל רכיב ישן לפני בנייה מחדש של הטופס
        self.eye_buttons = []  # מאפס את רשימת כפתורי העין לפני יצירת השדות החדשים
        self.submit_btn = None  # מאפס את הפניית כפתור השליחה לפני יצירת הכרטיס מחדש

        is_login = self.current_mode == "login"  # שומר במשתנה בוליאני האם המסך הנוכחי הוא התחברות

        card = ctk.CTkFrame(  # מתחיל יצירת מסגרת כרטיס ההזדהות המרכזי
            self.main_container, fg_color=CARD_BG, corner_radius=20,  # קובע רקע כרטיס ופינות מעוגלות ברדיוס 20
            border_width=1.5, border_color=BORDER_SUBTLE  # קובע מסגרת עדינה סביב הכרטיס
        )  # מסיים יצירת מסגרת הכרטיס
        card.pack(fill="both", expand=True)  # מותח את הכרטיס למילוי המיכל המרכזי

        # פס הדגשה עליון כמו בכרטיסי ה-Vault
        top_accent = ctk.CTkFrame(card, fg_color=CYAN_ACCENT, height=4, corner_radius=2)  # יוצר פס הדגשה עליון בצבע ציאן
        top_accent.pack(fill="x", padx=24, pady=(16, 0))  # ממקם את הפס בראש הכרטיס

        inner = ctk.CTkFrame(card, fg_color="transparent")  # יוצר מיכל פנימי שקוף לתוכן הכרטיס
        inner.pack(fill="both", expand=True, padx=34, pady=(14, 24))  # מותח את המיכל הפנימי עם ריפוד מסביב

        # לוגו מותאם אישית אם קיים
        if self.logo_ctk_img:  # בודק האם תמונת הלוגו נטענה בהצלחה
            ctk.CTkLabel(inner, image=self.logo_ctk_img, text="").pack(pady=(0, 6))  # מציג את הלוגו בחלק העליון של הכרטיס

        # כותרת + תגית מצב
        header_row = ctk.CTkFrame(inner, fg_color="transparent")  # יוצר שורה שקופה לכותרת המסך ולתגית המצב
        header_row.pack(fill="x", pady=(2, 4))  # מותח את שורת הכותרת לרוחב הכרטיס

        ctk.CTkLabel(  # מתחיל יצירת כותרת ראשית לטופס
            header_row,  # משייך לשורת הכותרת
            text="התחברות למערכת" if is_login else "יצירת חשבון חדש",  # בוחר כותרת לפי מצב התחברות או הרשמה
            font=("Segoe UI", 22, "bold"), text_color=TEXT_PRIMARY  # קובע גופן מודגש בגודל 22 וצבע בהיר
        ).pack(side="right")  # מצמיד את הכותרת לצד ימין

        ctk.CTkLabel(  # מתחיל יצירת תגית המצב באנגלית בצד שמאל
            header_row,  # משייך לשורת הכותרת
            text="AUTH // LOGIN" if is_login else "AUTH // REGISTER",  # מציג את תגית המצב הטכנית בהתאם למצב
            font=("Consolas", 11, "bold"), text_color=CYAN_ACCENT,  # קובע גופן מונוספייס בצבע ציאן
            fg_color="#0f243d", corner_radius=8, padx=10, pady=4  # קובע רקע כחול כהה, פינות מעוגלות וריפוד פנימי
        ).pack(side="left")  # מצמיד את התגית לצד שמאל

        ctk.CTkLabel(  # מתחיל יצירת תיאור הנחיה קצר מתחת לכותרת
            inner,  # משייך למיכל הפנימי של הכרטיס
            text=(  # פותח בחירת טקסט הנחיה לפי המצב
                "הזן פרטי משתמש לגישה לכספת הצילומים המוצפנים וללוח הבקרה"  # טקסט הסבר למסך התחברות
                if is_login else  # אחרת (במסך הרשמה):
                "הרשם למערכת כדי לקבל גישה מאובטחת בהתאם להרשאות החשבון"  # טקסט הסבר למסך הרשמה
            ),  # סוגר את בחירת הטקסט
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY, anchor="e"  # קובע גופן בגודל 12, צבע משני ויישור לימין
        ).pack(fill="x", pady=(0, 14))  # מותח לרוחב ומוסיף רווח תחתון של 14 פיקסלים

        # --- שדה שם משתמש ---
        ctk.CTkLabel(  # מתחיל יצירת תווית השדה "שם משתמש"
            inner, text="שם משתמש (Username)",  # מגדיר את הטקסט של התווית
            font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY, anchor="e"  # קובע גופן מודגש בצבע בהיר מיושר לימין
        ).pack(fill="x", pady=(0, 5))  # מותח לרוחב עם מרווח קטן מתחתיו

        self.username_entry = ctk.CTkEntry(  # מתחיל יצירת תיבת הטקסט להזנת שם משתמש
            inner, textvariable=self.username_var, height=42, corner_radius=10,  # מקשר ל-username_var, קובע גובה 42 ופינות מעוגלות
            fg_color=INPUT_BG, border_width=1.5, border_color=BORDER_SUBTLE,  # קובע רקע שדה כהה ומסגרת עדינה
            text_color=TEXT_PRIMARY, placeholder_text="הזן שם משתמש...",  # קובע צבע טקסט בהיר וטקסט רמז (placeholder)
            placeholder_text_color="#64748b", font=("Segoe UI", 13)  # קובע צבע אפור לטקסט הרמז וגופן בגודל 13
        )  # מסיים יצירת תיבת הקלט של שם המשתמש
        self.username_entry.pack(fill="x", pady=(0, 12))  # ממקם את השדה לרוחב המלא עם רווח תחתון של 12 פיקסלים

        # --- שדה סיסמה ---
        ctk.CTkLabel(  # מתחיל יצירת תווית השדה "סיסמה"
            inner, text="סיסמה (Password)",  # מגדיר את הטקסט של התווית
            font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY, anchor="e"  # קובע גופן מודגש ויישור לימין
        ).pack(fill="x", pady=(0, 5))  # מותח לרוחב עם רווח קטן מתחתיו

        pw_row = ctk.CTkFrame(inner, fg_color="transparent")  # יוצר שורה אופקית שקופה עבור שדה הסיסמה וכפתור העין
        pw_row.pack(fill="x", pady=(0, 12))  # מותח את השורה לרוחב המלא עם רווח תחתון של 12 פיקסלים

        show_char = "" if self.show_password else "*"  # קובע תו הצגה (ריק לגלוי או כוכבית להסתרה) בעת יצירת השדה
        self.password_entry = ctk.CTkEntry(  # מתחיל יצירת תיבת הקלט להזנת הסיסמה
            pw_row, textvariable=self.password_var, height=42, corner_radius=10,  # מקשר ל-password_var, גובה 42 ופינות מעוגלות
            fg_color=INPUT_BG, border_width=1.5, border_color=BORDER_SUBTLE,  # קובע רקע שדה כהה ומסגרת עדינה
            text_color=TEXT_PRIMARY, show=show_char, placeholder_text="הזן סיסמה...",  # קובע צבע טקסט, תו הסתרה וטקסט רמז
            placeholder_text_color="#64748b", font=("Segoe UI", 13)  # קובע צבע טקסט רמז וגופן בגודל 13
        )  # מסיים יצירת תיבת קלט הסיסמה
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))  # ממקם משמאל ונמתח עד כפתור העין עם רווח של 8 פיקסלים

        eye_btn1 = ctk.CTkButton(  # מתחיל יצירת כפתור העין להחלפת תצוגת הסיסמה
            pw_row, text="🙈" if self.show_password else "👁",  # בוחר את האייקון לפי מצב התצוגה הנוכחי
            width=44, height=42, corner_radius=10,  # קובע מידות כפתור מרובעות 44x42 ופינות מעוגלות
            fg_color=PANEL_DARK, hover_color=CARD_HOVER,  # קובע רקע כהה וצבע ריחוף עדין
            border_width=1, border_color=BORDER_SUBTLE,  # מוסיף מסגרת עדינה סביב כפתור העין
            text_color=CYAN_ACCENT if self.show_password else TEXT_SECONDARY,  # צובע בציאן אם הסיסמה גלויה ואפור אם מוסתרת
            font=("Segoe UI", 15), command=self.toggle_password_visibility  # קובע גודל גופן ומחבר למתודת החלפת התצוגה
        )  # מסיים יצירת כפתור העין הראשון
        eye_btn1.pack(side="right")  # ממקם את כפתור העין בצד ימין של השורה
        self.eye_buttons.append(eye_btn1)  # מוסיף את כפתור העין לרשימת הכפתורים לעדכון מסונכרן

        # --- שדה אימות סיסמה (בהרשמה בלבד) ---
        if not is_login:  # בודק אם המצב אינו התחברות (כלומר הרשמה) כדי להציג שדה אימות סיסמה
            ctk.CTkLabel(  # מתחיל יצירת תווית השדה "אימות סיסמה"
                inner, text="אימות סיסמה (Confirm Password)",  # מגדיר את טקסט התווית
                font=("Segoe UI", 12, "bold"), text_color=TEXT_PRIMARY, anchor="e"  # קובע גופן מודגש בצבע בהיר מיושר לימין
            ).pack(fill="x", pady=(0, 5))  # מותח לרוחב עם רווח קטן מתחתיו

            confirm_row = ctk.CTkFrame(inner, fg_color="transparent")  # יוצר שורה שקופה עבור שדה אימות הסיסמה וכפתור העין השני
            confirm_row.pack(fill="x", pady=(0, 12))  # מותח את השורה לרוחב עם רווח תחתון

            self.confirm_entry = ctk.CTkEntry(  # מתחיל יצירת תיבת הקלט לאימות הסיסמה
                confirm_row, textvariable=self.confirm_password_var, height=42, corner_radius=10,  # מקשר ל-confirm_password_var בגובה 42
                fg_color=INPUT_BG, border_width=1.5, border_color=BORDER_SUBTLE,  # קובע רקע שדה כהה ומסגרת עדינה
                text_color=TEXT_PRIMARY, show=show_char, placeholder_text="הזן שוב את הסיסמה...",  # קובע תו הסתרה זהה וטקסט רמז
                placeholder_text_color="#64748b", font=("Segoe UI", 13)  # קובע צבע טקסט רמז וגופן בגודל 13
            )  # מסיים יצירת שדה אימות הסיסמה
            self.confirm_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))  # ממקם משמאל ונמתח עד כפתור העין השני

            eye_btn2 = ctk.CTkButton(  # מתחיל יצירת כפתור העין השני המסונכרן עם הראשון
                confirm_row, text="🙈" if self.show_password else "👁",  # מציג אייקון בהתאם למצב חשיפת הסיסמה
                width=44, height=42, corner_radius=10,  # קובע מידות כפתור 44x42 ופינות מעוגלות
                fg_color=PANEL_DARK, hover_color=CARD_HOVER,  # קובע צבעי רקע וריחוף תואמים
                border_width=1, border_color=BORDER_SUBTLE,  # קובע מסגרת עדינה סביב הכפתור
                text_color=CYAN_ACCENT if self.show_password else TEXT_SECONDARY,  # קובע צבע אייקון בהתאם למצב
                font=("Segoe UI", 15), command=self.toggle_password_visibility  # מחבר למתודה המשותפת להחלפת תצוגת כל הסיסמאות
            )  # מסיים יצירת כפתור העין השני
            eye_btn2.pack(side="right")  # ממקם את כפתור העין השני בצד ימין של השורה
            self.eye_buttons.append(eye_btn2)  # מוסיף גם כפתור זה לרשימת כפתורי העין

        # --- הודעת סטטוס ---
        self.status_label = ctk.CTkLabel(  # מתחיל יצירת תווית הסטטוס הריקה שתציג משוב למשתמש
            inner, text="", font=("Segoe UI", 12, "bold"), text_color="#fda4af"  # מאתחל טקסט ריק, גופן מודגש וצבע שגיאה ברירת מחדל
        )  # מסיים יצירת תווית הסטטוס
        self.status_label.pack(pady=(4, 8))  # ממקם את תווית הסטטוס עם מרווחים אנכיים

        # --- כפתור שליחה ראשי ---
        self.submit_btn = ctk.CTkButton(  # מתחיל יצירת כפתור הפעולה הראשי (התחברות או הרשמה)
            inner,  # משייך למיכל הפנימי של הכרטיס
            text="כניסה למערכת (Sign In)" if is_login else "הרשמה (Register)",  # מגדיר טקסט כפתור לפי המצב הנוכחי
            height=46, corner_radius=12,  # קובע גובה כפתור 46 פיקסלים ופינות מעוגלות
            fg_color=BLUE_ACCENT, hover_color="#1d4ed8",  # קובע צבע כחול ראשי וכחול כהה יותר בריחוף
            border_width=1, border_color=BORDER_GLOW,  # מוסיף מסגרת זוהרת עדינה סביב הכפתור
            text_color="#ffffff", font=("Segoe UI", 14, "bold"),  # קובע טקסט לבן מודגש בגודל 14
            command=self.submit_form  # מחבר לחיצה על הכפתור לפונקציית שליחת הטופס submit_form
        )  # מסיים יצירת כפתור השליחה הראשי
        self.submit_btn.pack(fill="x", pady=(2, 14))  # מותח את הכפתור לרוחב המלא עם מרווחים למעלה ולמטה

        # --- החלפת מצב בין Login ל-Sign Up ---
        switch_row = ctk.CTkFrame(inner, fg_color="transparent")  # יוצר שורה תחתונה שקופה להחלפת מצב בין התחברות להרשמה
        switch_row.pack()  # ממקם את השורה ממורכזת בתחתית הכרטיס

        ctk.CTkLabel(  # מתחיל יצירת תווית השאלה המלווה את כפתור החלפת המצב
            switch_row,  # משייך לשורת ההחלפה
            text="אין לך חשבון עדיין?" if is_login else "כבר יש לך חשבון?",  # מציג שאלה מתאימה למצב הנוכחי
            font=("Segoe UI", 12), text_color=TEXT_SECONDARY  # קובע גופן בגודל 12 וצבע אפור משני
        ).pack(side="right", padx=(6, 0))  # ממקם בצד ימין עם רווח של 6 פיקסלים משמאל

        ctk.CTkButton(  # מתחיל יצירת כפתור המעבר בין מצב התחברות למצב הרשמה
            switch_row,  # משייך לשורת ההחלפה
            text="הרשמה עכשיו" if is_login else "חזרה להתחברות",  # מציג טקסט קישור מתאים למצב
            width=120, height=30, corner_radius=8,  # קובע גודל קומפקטי ופינות מעוגלות
            fg_color="transparent", hover_color=CARD_HOVER,  # קובע רקע שקוף וצבע הדגשה עדין בריחוף
            text_color=CYAN_ACCENT, font=("Segoe UI", 12, "bold"),  # קובע טקסט ציאן מודגש
            command=self.toggle_mode  # מחבר לחיצה לפונקציה toggle_mode שמחליפה מצב
        ).pack(side="right")  # ממקם את הכפתור לצד ימין ליד השאלה

        self.username_entry.focus()  # ממקם את סמן ההקלדה אוטומטית בשדה שם המשתמש

    def toggle_mode(self):  # מתודה המחליפה בין מסך התחברות למסך הרשמה ומאפסת שדות
        self.current_mode = "signup" if self.current_mode == "login" else "login"  # משנה את המצב מ-login ל-signup או להפך
        self.show_password = False  # מאפס את חשיפת הסיסמה למצב מוסתר
        self.username_var.set("")  # מוחק את התוכן משדה שם המשתמש
        self.password_var.set("")  # מוחק את התוכן משדה הסיסמה
        self.confirm_password_var.set("")  # מוחק את התוכן משדה אימות הסיסמה
        self.render_auth_card()  # מצייר מחדש את הכרטיס בהתאם למצב החדש

    def on_dashboard_logout(self):  # מתודה שנקראת בעת התנתקות מלוח הבקרה כדי להחזיר את מסך ההתחברות
        self.dashboard_win = None  # מאפס את ההפניה לחלון לוח הבקרה שנסגר
        self.current_mode = "login"  # מחזיר את מסך ההזדהות למצב התחברות
        self.show_password = False  # מאפס את חשיפת הסיסמה למצב מוסתר
        self.username_var.set("")  # מנקה את שם המשתמש הקודם
        self.password_var.set("")  # מנקה את הסיסמה הקודמת
        self.confirm_password_var.set("")  # מנקה את אימות הסיסמה
        self.render_auth_card()  # מצייר מחדש כרטיס התחברות נקי
        self.deiconify()  # מציג בחזרה את חלון ההתחברות שהוסתר קודם לכן
        self.focus_force()  # מעביר את פוקוס מערכת ההפעלה לחלון ההתחברות

    def open_dashboard(self, username, role):  # מתודה הפותחת את חלון לוח הבקרה ומסתירה את חלון ההתחברות
        if self.dashboard_win is not None and self.dashboard_win.winfo_exists():  # בודק אם כבר קיים מופע פתוח של לוח הבקרה
            self.dashboard_win.destroy()  # סוגר את החלון הקודם לפני פתיחת חדש למניעת כפילות
        self.withdraw()  # מסתיר את חלון ההתחברות מבלי לסיים את התוכנית
        self.dashboard_win = CyberVaultDashboardGUI(  # יוצר ופותח מופע חדש של חלון לוח הבקרה
            master=self,  # מעביר את חלון ההתחברות כחלון אב
            on_logout=self.on_dashboard_logout,  # מעביר את הפונקציה שתופעל בעת לחיצה על התנתקות
            username=username,  # מעביר את שם המשתמש שהתחבר בהצלחה
            role=role  # מעביר את תפקיד המשתמש להצגה בלוח הבקרה
        )  # מסיים יצירת מופע לוח הבקרה

    def submit_form(self, _event=None):  # מתודה המאמתת את הנתונים ושולחת בקשת התחברות או הרשמה לשרת ה-TCP
        if self.submit_btn is not None and self.submit_btn.winfo_exists() and self.submit_btn.cget("state") == "disabled":  # מונע הרצה כפולה אם בקשה כבר בתהליך
            return  # עוצר קריאה חוזרת בזמן שבקשת הרשת פתוחה

        username = self.username_var.get().strip()  # מקבל את שם המשתמש ומסיר רווחים מיותרים מתחילתו ומסופו
        password = self.password_var.get().strip()  # מקבל את הסיסמה ומסיר רווחים מיותרים מתחילתה ומסופה

        if not username or not password:  # בודק האם אחד משדות החובה (שם משתמש או סיסמה) ריק
            self.set_status("Please enter username and password", "#fda4af")  # מציג הודעת שגיאה על שדות ריקים
            return  # עוצר את המשך הפונקציה ולא שולח בקשה לשרת

        if self.current_mode == "signup":  # בודק האם המשתמש נמצא כעת במצב הרשמה
            confirm = self.confirm_password_var.get().strip()  # מקבל את ערך שדה אימות הסיסמה ומנקה רווחים
            if not confirm:  # בודק האם שדה אימות הסיסמה הושאר ריק
                self.set_status("Please confirm your password", "#fda4af")  # מבקש מהמשתמש לאמת את הסיסמה
                return  # עוצר את הפונקציה
            if password != confirm:  # בודק האם הסיסמאות שהוזנו אינן תואמות
                self.set_status("Passwords do not match!", "#fda4af")  # מציג הודעה שהסיסמאות אינן זהות
                return  # עוצר את הפונקציה

        action = "login" if self.current_mode == "login" else "register"  # קובע את מחרוזת הפעולה לשליחה לשרת לפי המצב
        self._set_submit_enabled(False)  # משבית את כפתור השליחה בזמן התקשורת מול השרת
        self.set_status("Connecting to server...", TEXT_PRIMARY)  # מציג למשתמש הודעת המתנה להתחברות לשרת
        self.update_idletasks()  # מרענן את ממשק המשתמש כדי שההודעה והשבתת הכפתור יופיעו מיד

        try:  # פותח בלוק ניסיון לתקשורת מול השרת וטיפול בתשובתו
            res_data = send_request(action, username, password)  # שולח בקשת TCP עם הפעולה, שם המשתמש והסיסמה ומקבל תשובה
            if not isinstance(res_data, dict):  # מוודא שהתשובה שהתקבלה מהשרת היא מילון (dict) תקין
                self.set_status("Unexpected server response", "#fda4af")  # מציג הודעת שגיאה במקרה של פורמט תשובה לא צפוי
                return  # עוצר את המשך הטיפול

            is_success = (  # מתחיל בדיקה אם תשובת השרת מסמנת הצלחה לפי כל אחד מהמפתחות האפשריים
                res_data.get("code") == 200  # בודק אם השדה code שווה ל-200
                or res_data.get("status") in (200, "success")  # או אם השדה status הוא 200 או "success"
                or res_data.get("success") is True  # או אם השדה הבוליאני success הוא True
            )  # מסיים את חישוב דגל ההצלחה
            if is_success:  # בודק אם הפעולה הצליחה בשרת
                if self.current_mode == "login":  # במקרה שמדובר בהתחברות מוצלחת
                    role = res_data.get("role") or res_data.get("user_role") or "מנהל מערכת"  # מחלץ את התפקיד מהתשובה או מגדיר ברירת מחדל
                    self.set_status("Login Successful!", EMERALD)  # מציג הודעת הצלחת התחברות בצבע ירוק
                    self.after(250, lambda u=username, r=role: self.open_dashboard(u, r))  # ממתין 250 אלפיות שנייה ופותח את לוח הבקרה
                else:  # במקרה שמדובר בהרשמת חשבון חדש מוצלחת
                    self.set_status("Account Created Successfully!", EMERALD)  # מציג הודעה שהחשבון נוצר בהצלחה בצבע ירוק
            else:  # במקרה שהשרת החזיר כישלון (כגון סיסמה שגויה או משתמש קיים)
                err_msg = res_data.get("message") or res_data.get("error") or "Operation failed"  # שולף את הודעת השגיאה מהשרת או הודעת ברירת מחדל
                self.set_status(err_msg, "#fda4af")  # מציג את הודעת השגיאה בצבע אדמדם בהיר
        except (OSError, RuntimeError, ValueError):  # לוכד שגיאות רשת, סוקט, זמן ריצה או פענוח ערכים מול השרת
            self.set_status("Cannot connect to server", "#fda4af")  # מציג הודעה שלא ניתן להתחבר לשרת
        finally:  # בלוק שמבוצע תמיד בסיום הבקשה (בהצלחה, בכישלון או בשגיאה)
            self._set_submit_enabled(True)  # מחזיר את כפתור השליחה למצב פעיל


if __name__ == "__main__":  # בודק האם הקובץ מורץ ישירות כתוכנית הראשית ולא מיובא כמודול
    app = AuthApp()  # יוצר מופע של חלון ההזדהות הראשי AuthApp
    app.mainloop()  # מפעיל את לולאת האירועים הראשית של הממשק הגרפי וממתין לפעולות המשתמש