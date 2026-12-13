"""TCP authentication server using Windows Winsock via ctypes."""  # תיאור המודול: שרת אימות TCP המשתמש ב-Windows Winsock דרך ctypes
import ctypes  # מייבא את ספריית ctypes לקריאה לפונקציות מערכת של Windows (DLL)
import json  # מייבא את ספריית json לקידוד ופענוח הודעות בפורמט JSON
import os  # מייבא את ספריית os לעבודה עם נתיבי קבצים ובדיקת מערכת ההפעלה
import sqlite3  # מייבא את ספריית sqlite3 לניהול מסד הנתונים המקומי

try:  # מנסה לייבא פונקציות הצפנת סיסמאות מספריית werkzeug
    from werkzeug.security import generate_password_hash, check_password_hash  # מייבא פונקציות ליצירת ואימות גיבוב (hash) של סיסמאות
except ImportError:  # במקרה ש-werkzeug לא מותקנת, מספק מימוש חלופי מובנה
    import hashlib  # מייבא את hashlib ליצירת גיבוב קריפטוגרפי PBKDF2-SHA256
    import hmac  # מייבא את hmac להשוואה מאובטחת בזמן קבוע (מונע תזמון)

    def generate_password_hash(password: str) -> str:  # מגדיר פונקציה חלופית ליצירת מחרוזת גיבוב מוצפנת לסיסמה
        salt = os.urandom(16).hex()  # מייצר מלח (salt) אקראי באורך 16 בתים וממיר להקסדצימלי
        key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()  # מחשב מפתח PBKDF2 עם SHA-256 ו-100,000 איטרציות
        return f"pbkdf2:sha256:{salt}:{key}"  # מחזיר את הגיבוב המלא בפורמט תואם werkzeug

    def check_password_hash(p_hash: str, password: str) -> bool:  # מגדיר פונקציה חלופית לבדיקה האם סיסמה תואמת לגיבוב השמור
        if p_hash.startswith("pbkdf2:sha256:"):  # בודק שהגיבוב השמור משתמש באלגוריתם pbkdf2:sha256
            parts = p_hash.split(":")  # מפריד את מחרוזת הגיבוב לחלקיה לפי נקודתיים
            if len(parts) == 4:  # מוודא שיש בדיוק 4 חלקים (סוג, אלגוריתם, מלח, מפתח)
                _, _, salt, key = parts  # מחלץ את המלח (salt) ואת המפתח השמור (key)
                test_key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()  # מחשב מחדש את המפתח מהסיסמה שהוזנה עם אותו מלח
                return hmac.compare_digest(key, test_key)  # משווה בין המפתחות בצורה מאובטחת ומחזיר True/False
        return False  # מחזיר False אם פורמט הגיבוב אינו תקין

if os.name != "nt":  # בודק שמערכת ההפעלה היא Windows ("nt")
    raise OSError("This server requires Windows.")  # זורק שגיאה אם הקוד מורץ על מערכת שאינה Windows

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataBase.db")  # קובע את הנתיב המלא לקובץ מסד הנתונים באותה תיקייה של השרת
HOST = "127.0.0.1"  # כתובת ה-IP המקומית (localhost) שעליה השרת יאזין
PORT = 5000  # מספר הפורט שעליו השרת יאזין לחיבורים נכנסים

ws = ctypes.WinDLL("Ws2_32.dll")  # טוען את ספריית הרשת של Windows (Winsock 2)
SOCKET = ctypes.c_size_t  # מגדיר את טיפוס המזהה של סוקט לפי ארכיטקטורת המערכת
INVALID_SOCKET = ctypes.c_size_t(-1).value  # מגדיר את ערך הקבוע המציין סוקט לא תקין

class SockAddrIn(ctypes.Structure):  # מגדיר מבנה C (struct sockaddr_in) לייצוג כתובת IP ופורט ב-Winsock
    _fields_ = [  # רשימת השדות של המבנה לפי הסדר בזיכרון
        ("sin_family", ctypes.c_ushort),  # משפחת הפרוטוקולים (למשל AF_INET = 2 עבור IPv4)
        ("sin_port", ctypes.c_ushort),  # מספר הפורט בסדר בתים של רשת (big-endian)
        ("sin_addr", ctypes.c_uint32),  # כתובת ה-IPv4 כמספר שלם בן 32 סיביות
        ("sin_zero", ctypes.c_ubyte * 8),  # ריפוד של 8 בתים לאיפוס והתאמה לגודל sockaddr
    ]  # סוגר את רשימת השדות של SockAddrIn

ws.WSAStartup.argtypes = [ctypes.c_ushort, ctypes.c_void_p]  # מגדיר טיפוסי ארגומנטים לפונקציה WSAStartup (גרסה ומצביע ל-WSADATA)
ws.WSAStartup.restype = ctypes.c_int  # מגדיר שערך ההחזרה של WSAStartup הוא int
ws.WSACleanup.restype = ctypes.c_int  # מגדיר שערך ההחזרה של WSACleanup הוא int
ws.socket.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int]  # מגדיר טיפוסי ארגומנטים ליצירת סוקט (family, type, protocol)
ws.socket.restype = SOCKET  # מגדיר שערך ההחזרה של socket הוא SOCKET
ws.bind.argtypes = [SOCKET, ctypes.POINTER(SockAddrIn), ctypes.c_int]  # מגדיר טיפוסי ארגומנטים לקישור הסוקט לכתובת ופורט (bind)
ws.listen.argtypes = [SOCKET, ctypes.c_int]  # מגדיר טיפוסי ארגומנטים למעבר למצב האזנה (listen)
ws.accept.argtypes = [SOCKET, ctypes.c_void_p, ctypes.c_void_p]  # מגדיר טיפוסי ארגומנטים לקבלת חיבור נכנס (accept)
ws.accept.restype = SOCKET  # מגדיר שערך ההחזרה של accept הוא SOCKET של הלקוח
ws.recv.argtypes = [SOCKET, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]  # מגדיר טיפוסי ארגומנטים לקריאת נתונים מהסוקט (recv)
ws.recv.restype = ctypes.c_int  # מגדיר שערך ההחזרה של recv הוא מספר הבתים שהתקבלו (int)
ws.send.argtypes = [SOCKET, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]  # מגדיר טיפוסי ארגומנטים לשליחת נתונים דרך הסוקט (send)
ws.send.restype = ctypes.c_int  # מגדיר שערך ההחזרה של send הוא מספר הבתים שנשלחו (int)
ws.closesocket.argtypes = [SOCKET]  # מגדיר טיפוס ארגומנט לסגירת סוקט (closesocket)
ws.htons.argtypes = [ctypes.c_ushort]  # מגדיר טיפוס ארגומנט להמרת מספר פורט לסדר בתים של רשת
ws.htons.restype = ctypes.c_ushort  # מגדיר שערך ההחזרה של htons הוא מספר קצר לא מסומן
ws.inet_addr.argtypes = [ctypes.c_char_p]  # מגדיר טיפוס ארגומנט להמרת מחרוזת IP לכתובת בינארית
ws.inet_addr.restype = ctypes.c_uint32  # מגדיר שערך ההחזרה של inet_addr הוא מספר שלם בן 32 סיביות


def init_db():  # פונקציה לאתחול מסד הנתונים ויצירת טבלת המשתמשים אם היא עדיין לא קיימת
    with sqlite3.connect(DB_NAME) as conn:  # פותח חיבור למסד הנתונים בניהול הקשר (נסגר ונשמר אוטומטית)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)  # מריץ שאילתת SQL ליצירת טבלת users עם מזהה ייחודי, שם משתמש וגיבוב סיסמה


def handle_request(data):  # פונקציה המטפלת בבקשת JSON מהלקוח (התחברות או הרשמה) ומחזירה מילון תשובה
    action = data.get("action")  # שולף את סוג הפעולה המבוקשת ("login" או "register")
    username = data.get("username") or ""  # שולף את שם המשתמש או מחרוזת ריקה אם חסר
    password = data.get("password") or ""  # שולף את הסיסמה או מחרוזת ריקה אם חסרה

    if action not in ("login", "register"):  # בודק שהפעולה המבוקשת היא אחת מהפעולות המותרות
        return {"code": 400, "status": "error", "message": "Unknown action"}  # מחזיר שגיאת 400 אם הפעולה לא מוכרת

    if not isinstance(username, str) or not isinstance(password, str):  # מוודא ששם המשתמש והסיסמה הם מחרוזות תקינות
        return {"code": 400, "status": "error", "message": "Invalid input"}  # מחזיר שגיאת 400 אם הקלט אינו מחרוזת

    username = username.strip()  # מסיר רווחים מיותרים מתחילת שם המשתמש ומסופו
    if not username or not password:  # בודק שאף אחד מהשדות החיוניים לא נשאר ריק
        return {"code": 400, "status": "error", "message": "Missing username or password"}  # מחזיר שגיאת 400 על חוסר בפרטים

    try:  # פותח בלוק ניסיון לביצוע פעולות מול מסד הנתונים
        with sqlite3.connect(DB_NAME) as conn:  # מתחבר למסד הנתונים
            if action == "register":  # בודק האם הבקשה היא ליצירת משתמש חדש
                hashed = generate_password_hash(password)  # מצפין/מגבב את הסיסמה לפני השמירה במסד
                conn.execute(  # מריץ שאילתת הוספת משתמש חדש לטבלת users
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",  # שאילתה עם פרמטרים בטוחים נגד SQL Injection
                    (username, hashed)  # מעביר את שם המשתמש והסיסמה המגובבת כערכים
                )  # סוגר את קריאת ה-execute
                print(f"[+] Registered: {username}")  # מדפיס הודעה לקונסול על הרשמה מוצלחת
                return {"code": 200, "status": "success", "message": "Account created successfully!"}  # מחזיר תשובת הצלחה 200 ללקוח

            row = conn.execute(  # במקרה של התחברות: שולף את גיבוב הסיסמה של המשתמש המבוקש
                "SELECT password_hash FROM users WHERE username = ?",  # שאילתה למציאת גיבוב הסיסמה לפי שם המשתמש
                (username,)  # מעביר את שם המשתמש כ-tuple בן איבר אחד
            ).fetchone()  # שולף רשומה אחת תואמת (או None אם לא קיים)

        if row and check_password_hash(row[0], password):  # בודק שהמשתמש נמצא ושהסיסמה שהוזנה תואמת לגיבוב השמור
            print(f"[+] Login successful: {username}")  # מדפיס הודעה לקונסול על התחברות מוצלחת
            return {"code": 200, "status": "success", "message": "Login successful!"}  # מחזיר תשובת הצלחה 200 ללקוח

        return {"code": 401, "status": "error", "message": "Invalid username or password"}  # מחזיר שגיאת 401 אם שם המשתמש או הסיסמה שגויים

    except sqlite3.IntegrityError:  # תופס שגיאת כפילות במקרה ששם המשתמש כבר קיים במערכת (UNIQUE)
        return {"code": 409, "status": "error", "message": "Username already exists"}  # מחזיר שגיאת 409 (התנגשות)
    except sqlite3.Error:  # תופס כל שגיאה כללית אחרת של מסד הנתונים SQLite
        return {"code": 500, "status": "error", "message": "Database error"}  # מחזיר שגיאת שרת פנימית 500


def send_json(client, data):  # פונקציה השולחת אובייקט JSON ללקוח דרך הסוקט עם תו שורה חדשה בסוף
    payload = (json.dumps(data) + "\n").encode("utf-8")  # ממיר את המילון למחרוזת JSON עם ירידת שורה ומקודד ל-UTF-8
    sent = 0  # מונה העוקב אחרי כמות הבתים שכבר נשלחו

    while sent < len(payload):  # ממשיך לשלוח בלולאה עד שכל הנתונים נשלחו במלואם
        chunk = payload[sent:]  # חותך את החלק שנותר לשליחה
        buffer = ctypes.create_string_buffer(chunk)  # יוצר חוצץ זיכרון בשפת C המכיל את הנתונים לשליחה
        result = ws.send(  # קורא לפונקציית send של Winsock לשליחת החוצץ
            client,  # סוקט הלקוח שאליו שולחים
            ctypes.cast(buffer, ctypes.c_void_p),  # מצביע לנתונים בזיכרון
            len(chunk),  # אורך הנתונים בבתים
            0  # דגלי שליחה (0 = ברירת מחדל)
        )  # סוגר את הקריאה ל-ws.send
        if result <= 0:  # בודק אם השליחה נכשלה או שהחיבור נסגר
            break  # יוצא מהלולאה במקרה של תקלת שליחה
        sent += result  # מוסיף את כמות הבתים שנשלחו בפועל למונה


def start_server():  # פונקציה ראשית המאתחלת את Winsock, פותחת סוקט ומטפלת בבקשות לקוחות בלולאה
    # WSAStartup צריך חוצץ זיכרון תקין עבור מבנה WSADATA.
    wsa_data = ctypes.create_string_buffer(512)  # מקצה חוצץ זיכרון בן 512 בתים לאתחול Winsock
    result = ws.WSAStartup(0x0202, ctypes.cast(wsa_data, ctypes.c_void_p))  # מפעיל את ספריית Winsock בגרסה 2.2
    if result != 0:  # בודק אם אתחול Winsock נכשל
        raise OSError(f"WSAStartup failed: {result}")  # זורק שגיאה עם קוד השגיאה של Windows

    server = None  # מאתחל את משתנה סוקט השרת ל-None לצורך סגירה בטוחה ב-finally
    try:  # פותח בלוק ניסיון להרצת השרת וניקוי משאבים בסיום
        init_db()  # מוודא שמסד הנתונים והטבלה קיימים לפני קבלת לקוחות
        server = ws.socket(2, 1, 6)  # יוצר סוקט TCP (AF_INET=2, SOCK_STREAM=1, IPPROTO_TCP=6)
        if server == INVALID_SOCKET:  # בודק אם יצירת הסוקט נכשלה
            raise OSError("Could not create socket")  # זורק שגיאה על כישלון ביצירת הסוקט

        address = SockAddrIn()  # יוצר מופע של מבנה הכתובת והפורט של השרת
        address.sin_family = 2  # מגדיר את משפחת הכתובות ל-IPv4 (AF_INET)
        address.sin_port = ws.htons(PORT)  # ממיר את מספר הפורט לסדר בתים של רשת
        address.sin_addr = ws.inet_addr(HOST.encode("ascii"))  # ממיר את כתובת ה-IP המקומית לייצוג בינארי

        if ws.bind(server, ctypes.byref(address), ctypes.sizeof(address)) != 0:  # קושר את הסוקט לכתובת ולפורט שהוגדרו
            raise OSError("Bind failed: port may already be in use")  # זורק שגיאה אם הקישור נכשל (למשל פורט תפוס)

        if ws.listen(server, 5) != 0:  # מעביר את הסוקט למצב האזנה עם תור של עד 5 חיבורים ממתינים
            raise OSError("Listen failed")  # זורק שגיאה אם ההאזנה נכשלה

        print(f"[+] Server listening on {HOST}:{PORT}")  # מדפיס למסוף שהשרת מאזין בהצלחה

        while True:  # לולאה אינסופית לקבלת חיבורי לקוחות חדשים בזה אחר זה
            client = ws.accept(server, None, None)  # ממתין לחיבור נכנס ומקבל סוקט חדש עבור הלקוח
            if client == INVALID_SOCKET:  # בודק אם קבלת החיבור נכשלה
                continue  # מדלג וממשיך להמתין לחיבור הבא

            try:  # פותח בלוק ניסיון לקריאת הבקשה מהלקוח והחזרת תשובה
                received_data = bytearray()  # יוצר מערך בתים לאיסוף הנתונים המתקבלים מהלקוח

                while len(received_data) < 65536:  # קורא נתונים עד לגבול מרבי של 64KB למניעת הצפת זיכרון
                    buffer = ctypes.create_string_buffer(4096)  # מקצה חוצץ קריאה של 4096 בתים בכל סבב
                    count = ws.recv(client, ctypes.cast(buffer, ctypes.c_void_p), 4096, 0)  # קורא מנה של נתונים מסוקט הלקוח
                    if count <= 0:  # בודק אם הלקוח ניתק או ארעה שגיאה בקריאה
                        break  # עוצר את לולאת הקריאה

                    received_data.extend(buffer.raw[:count])  # מוסיף את הבתים שהתקבלו בפועל למערך המצטבר
                    if b"\n" in received_data:  # בודק אם הגיע תו ירידת שורה המסמן סוף הודעת JSON
                        break  # מפסיק לקרוא כי ההודעה הושלמה

                if received_data:  # בודק שהתקבלו נתונים כלשהם מהלקוח
                    request_line = bytes(received_data).split(b"\n", 1)[0]  # לוקח את השורה הראשונה עד תו הירידת שורה
                    request = json.loads(request_line.decode("utf-8"))  # מפענח את הבתים מ-UTF-8 ואז מ-JSON למילון פייתון

                    if isinstance(request, dict):  # מוודא שהבקשה שפוענחה היא אכן אובייקט מילון תקין
                        response = handle_request(request)  # מעביר את הבקשה לטיפול ומקבל את מילון התשובה
                    else:  # אם ה-JSON שהתקבל אינו מילון (למשל רשימה או מספר)
                        response = {  # בונה תשובת שגיאה על בקשה לא תקינה
                            "code": 400,  # קוד שגיאה 400 (בקשה שגויה)
                            "status": "error",  # סטטוס שגיאה
                            "message": "Invalid request"  # הודעת פירוט השגיאה
                        }  # סוגר את מילון השגיאה

                    send_json(client, response)  # שולח את התשובה חזרה ללקוח כ-JSON

            except (ValueError, UnicodeDecodeError):  # תופס שגיאות פענוח UTF-8 או JSON לא תקין מהלקוח
                send_json(client, {  # שולח ללקוח הודעת שגיאה שה-JSON שנשלח לא תקין
                    "code": 400,  # קוד שגיאה 400
                    "status": "error",  # סטטוס שגיאה
                    "message": "Invalid JSON"  # הודעה המציינת פורמט JSON שגוי
                })  # סוגר את הקריאה ל-send_json
            finally:  # בלוק המתבצע תמיד בסיום הטיפול בלקוח
                ws.closesocket(client)  # סוגר את סוקט הלקוח כדי לשחרר משאבים

    finally:  # בלוק ניקוי המתבצע תמיד בעצירת השרת או במקרה של שגיאה
        if server is not None:  # בודק אם סוקט השרת נפתח בהצלחה
            ws.closesocket(server)  # סוגר את סוקט ההאזנה הראשי של השרת
        ws.WSACleanup()  # מנקה ומשחרר את ספריית Winsock


if __name__ == "__main__":  # נקודת הכניסה כאשר הקובץ מורץ ישירות
    try:  # פותח בלוק ניסיון להרצת השרת ולתפיסת עצירה או שגיאות
        start_server()  # מפעיל את פונקציית השרת הראשית
    except KeyboardInterrupt:  # תופס לחיצה על Ctrl+C לעצירה יזומה של השרת
        print("\n[+] Server stopped")  # מדפיס הודעה מסודרת שהשרת נעצר
    except OSError as error:  # תופס שגיאות מערכת/רשת במהלך אתחול או ריצת השרת
        print(f"[-] Server error: {error}")  # מדפיס את פרטי השגיאה למסוף
