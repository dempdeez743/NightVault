"""
NightVault — Premium Dark Password Manager
Requirements: Python 3.10+, cryptography, customtkinter
Install: py -m pip install cryptography customtkinter
Run:     py password_manager.py
Vault:   %APPDATA%\\NightVault\\nightvault.dat
"""

import json
import os
import secrets
import string
import struct
import time
import tkinter as tk
from pathlib import Path

import customtkinter as ctk

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


APP_NAME = "NightVault"
APP_DATA_DIR = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))) / "NightVault"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
VAULT_FILE = APP_DATA_DIR / "nightvault.dat"
SETTINGS_FILE = APP_DATA_DIR / "settings.json"
ICON_FILE = APP_DATA_DIR / "nightvault.ico"
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
PBKDF2_ITERATIONS = 600_000
MAGIC = b"NVLT1"

BG_TOP = "#16112B"
BG_BOTTOM = "#0B0918"
SIDEBAR = "#130F24"
PANEL = "#1C1735"
PANEL_2 = "#252045"
PANEL_3 = "#2E2757"
FIELD = "#221C40"
BORDER = "#3A3160"
BORDER_FOCUS = "#8B5CF6"
TEXT = "#F1EEFF"
MUTED = "#958FBD"
ACCENT = "#8B5CF6"
ACCENT_HOVER = "#A78BFA"
ACCENT_DARK = "#5B21B6"
CYAN = "#38BDF8"
OK = "#2DD4BF"
WARN = "#E0A84F"
DANGER = "#E05252"
DANGER_HOVER = "#EF6B6B"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

I18N = {
    "ru": {
        "app_title": "NightVault — Менеджер паролей",
        "subtitle": "Ваше личное зашифрованное хранилище",
        "create_master": "Создать мастер-пароль",
        "enter_master": "Введите мастер-пароль",
        "repeat_master": "Повторите мастер-пароль",
        "master_ph": "Мастер-пароль",
        "repeat_ph": "Повторите пароль",
        "create_vault": "Создать хранилище",
        "open_vault": "Открыть хранилище",
        "warn_master": "Мастер-пароль нельзя восстановить. Запишите его надёжно.",
        "weak_master": "Мастер-пароль должен быть не короче 10 символов",
        "pw_mismatch": "Пароли не совпадают",
        "vault_created_err": "Не удалось создать хранилище",
        "wrong_master": "Неверный мастер-пароль или файл повреждён",
        "vault_title": "Хранилище",
        "search_ph": "🔍  Поиск…",
        "add": "+ Добавить",
        "nav_vault": "🗂  Хранилище",
        "nav_gen": "⚙  Генератор",
        "nav_lang": "🌐  Язык",
        "nav_lock": "🔒  Заблокировать",
        "status_enc": "Зашифровано",
        "stat_total": "ВСЕГО ЗАПИСЕЙ",
        "stat_last": "ПОСЛЕДНЕЕ СОХРАНЕНИЕ",
        "stat_status": "СТАТУС",
        "empty": "🔒  Хранилище пусто\nНажмите «+ Добавить», чтобы создать первую запись",
        "select_first": "Сначала выберите запись в списке",
        "saved_tag": "●  сохранено",
        "show": "Показать",
        "hide": "Скрыть",
        "copy_pw": "Скопировать пароль",
        "close": "Закрыть",
        "copied": "Пароль скопирован — буфер очистится через 20 с",
        "generator": "Генератор паролей",
        "length": "Длина пароля",
        "generate": "Сгенерировать",
        "copy": "Копировать",
        "gen_copied": "Сгенерированный пароль скопирован",
        "new_entry": "Новая запись",
        "edit_entry": "Редактировать запись",
        "delete_title": "Удалить запись",
        "delete_confirm": "Удалить пароль для",
        "delete": "Удалить",
        "cancel": "Отмена",
        "save": "Сохранить",
        "entry_added": "Запись добавлена",
        "entry_updated": "Запись обновлена",
        "entry_deleted": "Запись удалена",
        "save_err": "Не удалось сохранить",
        "site": "Сайт / сервис",
        "login": "Логин",
        "password": "Пароль",
        "notes": "Заметки",
        "fill_fields": "Укажите сайт и пароль",
        "view_title": "Данные записи",
        "strength": "Надёжность пароля:",
        "st_weak": "Слабый",
        "st_medium": "Средний",
        "st_strong": "Надёжный",
        "show_pw": "Показать пароль",
        "choose_lang": "🌐  Выберите язык / Choose language",
        "locked_title": "Заблокировано",
    },
    "en": {
        "app_title": "NightVault — Password Manager",
        "subtitle": "Your personal encrypted vault",
        "create_master": "Create master password",
        "enter_master": "Enter master password",
        "repeat_master": "Repeat master password",
        "master_ph": "Master password",
        "repeat_ph": "Repeat password",
        "create_vault": "Create vault",
        "open_vault": "Open vault",
        "warn_master": "The master password cannot be recovered. Write it down safely.",
        "weak_master": "Master password must be at least 10 characters",
        "pw_mismatch": "Passwords do not match",
        "vault_created_err": "Could not create vault",
        "wrong_master": "Wrong master password or corrupted vault",
        "vault_title": "Vault",
        "search_ph": "🔍  Search…",
        "add": "+ Add",
        "nav_vault": "🗂  Vault",
        "nav_gen": "⚙  Generator",
        "nav_lang": "🌐  Language",
        "nav_lock": "🔒  Lock",
        "status_enc": "Encrypted",
        "stat_total": "TOTAL ENTRIES",
        "stat_last": "LAST SAVED",
        "stat_status": "STATUS",
        "empty": "🔒  Vault is empty\nClick “+ Add” to create the first entry",
        "select_first": "Select an entry in the list first",
        "saved_tag": "●  saved",
        "show": "Show",
        "hide": "Hide",
        "copy_pw": "Copy password",
        "close": "Close",
        "copied": "Password copied — clipboard clears in 20 s",
        "generator": "Password generator",
        "length": "Password length",
        "generate": "Generate",
        "copy": "Copy",
        "gen_copied": "Generated password copied",
        "new_entry": "New entry",
        "edit_entry": "Edit entry",
        "delete_title": "Delete entry",
        "delete_confirm": "Delete password for",
        "delete": "Delete",
        "cancel": "Cancel",
        "save": "Save",
        "entry_added": "Entry added",
        "entry_updated": "Entry updated",
        "entry_deleted": "Entry deleted",
        "save_err": "Could not save",
        "site": "Site / service",
        "login": "Login",
        "password": "Password",
        "notes": "Notes",
        "fill_fields": "Enter site and password",
        "view_title": "Entry data",
        "strength": "Password strength:",
        "st_weak": "Weak",
        "st_medium": "Medium",
        "st_strong": "Strong",
        "show_pw": "Show password",
        "choose_lang": "🌐  Choose language / Выберите язык",
        "locked_title": "Locked",
    },
}


def load_settings() -> dict:
    try:
        if SETTINGS_FILE.exists():
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def save_settings(data: dict):
    try:
        SETTINGS_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def hex_to_rgb(c: str):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in rgb)


def make_ico_file(path: Path, size: int = 64) -> bool:
    try:
        bg = hex_to_rgb(BG_BOTTOM)
        fg = hex_to_rgb(ACCENT)
        fg2 = hex_to_rgb(ACCENT_HOVER)
        cx = size // 2
        cy = size // 2
        r = size // 3

        pixels = []
        for y in range(size):
            row = []
            for x in range(size):
                if abs(x - cx) / r + abs(y - cy) / r <= 1.0:
                    c = fg2 if (x < cx and y < cy) else fg
                else:
                    c = bg
                row.append((c[2], c[1], c[0], 255))
            pixels.append(row)

        header = struct.pack(
            "<IiiHHIIiiII",
            40, size, size * 2, 1, 32, 0, 0, 0, 0, 0, 0
        )
        xor_rows = []
        for y in range(size - 1, -1, -1):
            row_bytes = bytearray()
            for x in range(size):
                b, g, r_, a = pixels[y][x]
                row_bytes += bytes((b, g, r_, a))
            xor_rows.append(bytes(row_bytes))
        xor_data = b"".join(xor_rows)
        and_row_len = ((size + 31) // 32) * 4
        and_data = b"\x00" * (and_row_len * size)

        bmp_data = header + xor_data + and_data

        ico_header = struct.pack("<HHH", 0, 1, 1)
        ico_entry = struct.pack(
            "<BBBBHHII",
            size if size < 256 else 0,
            size if size < 256 else 0,
            0, 0, 1, 32, len(bmp_data), 6 + 16
        )
        path.write_bytes(ico_header + ico_entry + bmp_data)
        return True
    except Exception:
        return False


def apply_window_icon(root, icon_path: Path):
    try:
        root.iconbitmap(default=str(icon_path))
    except Exception:
        try:
            img = tk.PhotoImage(file=str(icon_path))
            root.iconphoto(True, img)
        except Exception:
            pass


def derive_key(master_password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_SIZE,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(master_password.encode("utf-8"))


def encrypt_vault(entries: list, master_password: str) -> bytes:
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = derive_key(master_password, salt)
    plaintext = json.dumps(entries, ensure_ascii=False).encode("utf-8")
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, MAGIC)
    return MAGIC + salt + nonce + ciphertext


def decrypt_vault(blob: bytes, master_password: str) -> list:
    minimum = len(MAGIC) + SALT_SIZE + NONCE_SIZE + 16
    if len(blob) < minimum or not blob.startswith(MAGIC):
        raise ValueError("Invalid vault format.")
    offset = len(MAGIC)
    salt = blob[offset:offset + SALT_SIZE]
    offset += SALT_SIZE
    nonce = blob[offset:offset + NONCE_SIZE]
    ciphertext = blob[offset + NONCE_SIZE:]
    key = derive_key(master_password, salt)
    plaintext = AESGCM(key).decrypt(nonce, ciphertext, MAGIC)
    data = json.loads(plaintext.decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError("Corrupted vault.")
    return data


def save_atomic(path: Path, data: bytes):
    temp_path = path.with_suffix(path.suffix + ".tmp")
    with open(temp_path, "wb") as file:
        file.write(data)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temp_path, path)


def lerp_color(c1: str, c2: str, t: float) -> str:
    a, b = hex_to_rgb(c1), hex_to_rgb(c2)
    return rgb_to_hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def strength_label(pw: str, lang: str = "ru") -> tuple[str, str]:
    score = 0
    if len(pw) >= 12:
        score += 1
    if len(pw) >= 16:
        score += 1
    if any(c.islower() for c in pw):
        score += 1
    if any(c.isupper() for c in pw):
        score += 1
    if any(c.isdigit() for c in pw):
        score += 1
    if any(c in "!@#$%^&*()-_=+" for c in pw):
        score += 1
    dict_ = I18N.get(lang, I18N["ru"])
    if score <= 2:
        return dict_["st_weak"], DANGER
    if score <= 4:
        return dict_["st_medium"], WARN
    return dict_["st_strong"], OK


def draw_background(canvas: tk.Canvas, w: int, h: int):
    canvas.delete("bg")
    top_rgb = hex_to_rgb(BG_TOP)
    bot_rgb = hex_to_rgb(BG_BOTTOM)
    step = 4
    for y in range(0, h, step):
        t = y / max(1, h - 1)
        color = rgb_to_hex(tuple(top_rgb[i] + (bot_rgb[i] - top_rgb[i]) * t for i in range(3)))
        canvas.create_rectangle(0, y, w, y + step, fill=color, outline="", tags="bg")

    blobs = [
        (int(w * 0.18), int(h * 0.25), 200, "#4C1D95"),
        (int(w * 0.85), int(h * 0.15), 180, "#1E40AF"),
        (int(w * 0.75), int(h * 0.85), 210, "#5B21B6"),
    ]
    base = hex_to_rgb(BG_TOP)
    for cx, cy, r, col in blobs:
        c_rgb = hex_to_rgb(col)
        for i in range(10, 0, -1):
            t = i / 10
            rad = int(r * t)
            alpha = (1 - t) * 0.32
            mix = tuple(int(base[j] + (c_rgb[j] - base[j]) * alpha) for j in range(3))
            canvas.create_oval(cx - rad, cy - rad, cx + rad, cy + rad,
                               outline="", fill=rgb_to_hex(mix), tags="bg")


def ease_out_cubic(t: float) -> float:
    return 1 - (1 - t) ** 3


def ease_out_quad(t: float) -> float:
    return 1 - (1 - t) ** 2


class PasswordManager:
    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.geometry("1080x680")
        self.root.minsize(900, 560)
        self.root.configure(fg_color=BG_BOTTOM)

        self.master_password = None
        self.entries = []
        self.selected_id = None
        self.clipboard_job = None
        self._anim_handles = []
        self.last_saved = None
        self._toast_win = None
        self._resize_job = None

        settings = load_settings()
        self.lang = settings.get("lang") or "ru"
        self.root.title(self.t("app_title"))

        if make_ico_file(ICON_FILE, 64):
            apply_window_icon(self.root, ICON_FILE)

        self.bg_canvas = tk.Canvas(self.root, highlightthickness=0, bd=0)
        self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.root.bind("<Configure>", self._on_resize)

        if not settings.get("lang"):
            self.root.after(200, self._open_first_language_picker)
        else:
            self.show_unlock_screen()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def t(self, key: str) -> str:
        return I18N.get(self.lang, I18N["ru"]).get(key, I18N["ru"].get(key, key))

    def _open_first_language_picker(self):
        self.show_language_picker(on_done=self.show_unlock_screen)

    def _lower_bg(self):
        try:
            self.bg_canvas.tk.call("lower", self.bg_canvas._w)
        except tk.TclError:
            pass

    def _on_resize(self, event):
        if event.widget is not self.root:
            return
        if self._resize_job:
            try:
                self.root.after_cancel(self._resize_job)
            except Exception:
                pass
        self._resize_job = self.root.after(120, self._redraw_bg)

    def _redraw_bg(self):
        self._resize_job = None
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        if w < 10 or h < 10:
            return
        draw_background(self.bg_canvas, w, h)
        self._lower_bg()

    # ---- animations ------------------------------------------------------
    def _fade_widget_in(self, widget, alpha=0.0):
        try:
            widget.attributes("-alpha", alpha)
        except tk.TclError:
            return
        alpha = min(1.0, alpha + 0.08)
        if alpha < 1.0:
            widget.after(16, lambda: self._fade_widget_in(widget, alpha))

    def _slide_in(self, widget, start_offset=-60, steps=12, delay=15):
        info = widget.place_info()
        if not info:
            return
        try:
            base_x = float(info.get("relx", 0.5))
            base_y = float(info.get("rely", 0.5))
        except (ValueError, TypeError):
            return

        def step(i):
            if not widget.winfo_exists() or i > steps:
                return
            t = i / steps
            eased = ease_out_cubic(t)
            offset = start_offset * (1 - eased) / 1000
            widget.place(relx=base_x + offset, rely=base_y, anchor="center")
            widget.after(delay, lambda: step(i + 1))

        step(0)

    def shake(self, widget, times=6, amp=8):
        if times <= 0:
            try:
                widget.geometry(f"+{self._shake_x}+{self._shake_y}")
            except tk.TclError:
                pass
            return
        if not hasattr(self, "_shake_x"):
            self._shake_x = widget.winfo_x()
            self._shake_y = widget.winfo_y()
        offset = amp if times % 2 == 0 else -amp
        widget.geometry(f"+{self._shake_x + offset}+{self._shake_y}")
        widget.after(35, lambda: self.shake(widget, times - 1, amp))
        if times == 1:
            del self._shake_x, self._shake_y

    def _pulse(self, label):
        if not label.winfo_exists():
            return
        t = 0.0
        direction = 1

        def step():
            nonlocal t, direction
            if not label.winfo_exists():
                return
            t += 0.08 * direction
            if t >= 1.0:
                t = 1.0
                direction = -1
            elif t <= 0.0:
                t = 0.0
                direction = 1
            label.configure(text_color=lerp_color("#155E56", OK, t))
            self._anim_handles.append(label.after(40, step))

        step()

    def _animate_color(self, widget, from_c, to_c, steps=8, delay=12):
        state = {"i": 0}

        def step():
            if not widget.winfo_exists() or state["i"] > steps:
                return
            t = state["i"] / steps
            widget.configure(fg_color=lerp_color(from_c, to_c, t))
            state["i"] += 1
            widget.after(delay, step)

        step()

    def clear_content(self):
        for h in self._anim_handles:
            try:
                self.root.after_cancel(h)
            except Exception:
                pass
        self._anim_handles.clear()

        try:
            self.root.grab_release()
        except Exception:
            pass

        for widget in list(self.root.winfo_children()):
            try:
                widget.grab_release()
            except Exception:
                pass
            if widget is self.bg_canvas:
                continue
            try:
                widget.destroy()
            except Exception:
                pass

        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._lower_bg()

    # ---- widgets ---------------------------------------------------------
    def make_button(self, parent, text, command, primary=False, danger=False, small=False, width=None):
        if danger:
            fg_color, hover_color = "#3A1D2A", DANGER
        elif primary:
            fg_color, hover_color = ACCENT, ACCENT_HOVER
        else:
            fg_color, hover_color = PANEL_2, PANEL_3
        kwargs = dict(
            master=parent, text=text, command=command,
            fg_color=fg_color, hover_color=hover_color,
            text_color=TEXT, corner_radius=10,
            height=34 if small else 42,
            font=ctk.CTkFont(family="Segoe UI", size=12 if small else 13, weight="bold"),
        )
        if width:
            kwargs["width"] = width
        return ctk.CTkButton(**kwargs)

    def make_entry(self, parent, show=None, placeholder=""):
        return ctk.CTkEntry(
            master=parent, show=show, placeholder_text=placeholder,
            fg_color=FIELD, border_color=BORDER, border_width=1,
            text_color=TEXT, placeholder_text_color=MUTED,
            corner_radius=10, height=42,
            font=ctk.CTkFont(family="Segoe UI", size=13),
        )

    def _bind_entry_focus(self, entry):
        entry.bind("<FocusIn>", lambda _e: entry.configure(border_color=BORDER_FOCUS))
        entry.bind("<FocusOut>", lambda _e: entry.configure(border_color=BORDER))

    # ---- language picker -------------------------------------------------
    def show_language_picker(self, on_done=None):
        win = ctk.CTkToplevel(self.root)
        win.title("Language / Язык")
        win.configure(fg_color=PANEL)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        try:
            win.attributes("-alpha", 0.0)
            self._fade_widget_in(win)
        except tk.TclError:
            pass

        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(padx=28, pady=24)

        ctk.CTkLabel(
            frame, text="🌐  Choose language / Выберите язык",
            text_color=TEXT,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
        ).pack(pady=(0, 14))

        def pick(code):
            self.lang = code
            save_settings({**load_settings(), "lang": code})
            self.root.title(self.t("app_title"))
            win.destroy()
            if on_done:
                on_done()
            elif self.master_password:
                self.show_main_screen()
            else:
                self.show_unlock_screen()

        self.make_button(frame, "🇷🇺  Русский", lambda: pick("ru"), primary=True).pack(fill="x", pady=5)
        self.make_button(frame, "🇬🇧  English", lambda: pick("en")).pack(fill="x", pady=5)
        self._center(win)
        self.root.wait_window(win)

    # ---- unlock screen ---------------------------------------------------
    def show_unlock_screen(self):
        self.clear_content()

        card = ctk.CTkFrame(
            self.root, fg_color=PANEL, corner_radius=22,
            border_width=1, border_color=BORDER,
            width=420, height=500,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=36, pady=32)

        ctk.CTkLabel(inner, text="◆", text_color=ACCENT,
                     font=ctk.CTkFont(size=42, weight="bold")).pack(pady=(2, 0))
        ctk.CTkLabel(inner, text="NIGHTVAULT", text_color=TEXT,
                     font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold")).pack(pady=(6, 2))
        ctk.CTkLabel(inner, text=self.t("subtitle"), text_color=MUTED,
                     font=ctk.CTkFont(size=12)).pack(pady=(0, 22))

        is_new = not VAULT_FILE.exists()
        heading = self.t("create_master") if is_new else self.t("enter_master")
        ctk.CTkLabel(inner, text=heading, text_color=TEXT,
                     font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold")).pack(anchor="w", pady=(0, 6))

        self.master_entry = self.make_entry(inner, show="•", placeholder=self.t("master_ph"))
        self.master_entry.pack(fill="x", ipady=2)
        self._bind_entry_focus(self.master_entry)

        self.confirm_entry = None
        if is_new:
            ctk.CTkLabel(inner, text=self.t("repeat_master"), text_color=MUTED,
                         font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(10, 4))
            self.confirm_entry = self.make_entry(inner, show="•", placeholder=self.t("repeat_ph"))
            self.confirm_entry.pack(fill="x", ipady=2)
            self._bind_entry_focus(self.confirm_entry)

        self.make_button(
            inner, self.t("create_vault") if is_new else self.t("open_vault"),
            self.unlock, primary=True,
        ).pack(fill="x", pady=(18, 0))

        ctk.CTkLabel(inner, text=self.t("warn_master"), text_color=WARN,
                     wraplength=330, font=ctk.CTkFont(size=10)).pack(pady=(14, 0))

        self.master_entry.bind("<Return>", lambda _e: self.unlock())
        if self.confirm_entry:
            self.confirm_entry.bind("<Return>", lambda _e: self.unlock())
        self.master_entry.focus_set()

        self._slide_in(card, start_offset=-60)
        self._lower_bg()
        try:
            self.root.update_idletasks()
            card.lift()
        except Exception:
            pass

    def unlock(self):
        password = self.master_entry.get()
        if len(password) < 10:
            self.toast(self.t("weak_master"), error=True)
            self.shake(self.root)
            return

        if not VAULT_FILE.exists():
            confirmation = self.confirm_entry.get() if self.confirm_entry else ""
            if password != confirmation:
                self.toast(self.t("pw_mismatch"), error=True)
                self.shake(self.root)
                return
            try:
                self.master_password = password
                self.entries = []
                self.persist()
                self.show_main_screen()
            except Exception as exc:
                self.master_password = None
                self.toast(f"{self.t('vault_created_err')}: {exc}", error=True)
            return

        try:
            blob = VAULT_FILE.read_bytes()
            entries = decrypt_vault(blob, password)
            self.master_password = password
            self.entries = entries
            self.show_main_screen()
        except Exception:
            self.toast(self.t("wrong_master"), error=True)
            self.shake(self.root)

    def persist(self):
        encrypted = encrypt_vault(self.entries, self.master_password)
        save_atomic(VAULT_FILE, encrypted)
        self.last_saved = time.strftime("%H:%M:%S")

    def change_language(self):
        self.show_language_picker(
            on_done=(self.show_main_screen if self.master_password else self.show_unlock_screen)
        )

    # ---- main screen -----------------------------------------------------
    def show_main_screen(self):
        self.clear_content()
        self.root.title(self.t("app_title"))

        layout = ctk.CTkFrame(self.root, fg_color="transparent")
        layout.pack(fill="both", expand=True)

        sidebar = ctk.CTkFrame(layout, fg_color=SIDEBAR, corner_radius=0, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar, text="◆  NIGHTVAULT", text_color=TEXT,
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
        ).pack(anchor="w", padx=18, pady=(20, 20))

        nav_items = [
            (self.t("nav_vault"), True, None),
            (self.t("nav_gen"), False, self.generate_password),
            (self.t("nav_lang"), False, self.change_language),
            (self.t("nav_lock"), False, self.lock),
        ]
        for label, active, cmd in nav_items:
            btn = ctk.CTkButton(
                sidebar, text=label, anchor="w",
                fg_color=PANEL_2 if active else "transparent",
                hover_color=PANEL_2,
                text_color=TEXT if active else MUTED,
                corner_radius=8, height=38,
                font=ctk.CTkFont(family="Segoe UI", size=12,
                                 weight="bold" if active else "normal"),
                command=cmd if cmd else (lambda: None),
            )
            btn.pack(fill="x", padx=10, pady=3)

        side_status = ctk.CTkFrame(sidebar, fg_color="transparent")
        side_status.pack(side="bottom", fill="x", padx=14, pady=14)
        self.status_dot = ctk.CTkLabel(side_status, text="●", text_color=OK, font=ctk.CTkFont(size=11))
        self.status_dot.pack(side="left")
        ctk.CTkLabel(side_status, text=f"  {self.t('status_enc')}", text_color=MUTED,
                     font=ctk.CTkFont(size=10)).pack(side="left")
        self._pulse(self.status_dot)

        content = ctk.CTkFrame(layout, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, padx=18, pady=16)

        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(header, text=self.t("vault_title"), text_color=TEXT,
                     font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold")).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_table())
        self.search_entry = ctk.CTkEntry(
            header, textvariable=self.search_var,
            placeholder_text=self.t("search_ph"),
            fg_color=FIELD, border_color=BORDER, border_width=1,
            text_color=TEXT, placeholder_text_color=MUTED,
            corner_radius=10, height=38, width=240,
            font=ctk.CTkFont(size=12),
        )
        self.search_entry.pack(side="right", padx=(10, 0))
        self._bind_entry_focus(self.search_entry)

        self.make_button(header, self.t("add"), self.add_entry, primary=True, small=True, width=120).pack(side="right")

        stats = ctk.CTkFrame(content, fg_color="transparent")
        stats.pack(fill="x", pady=(0, 12))

        def stat_card(parent, title, value, accent):
            c = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=14,
                             border_width=1, border_color=BORDER, height=84)
            c.pack(side="left", fill="x", expand=True, padx=(0, 10))
            c.pack_propagate(False)
            ctk.CTkLabel(c, text=title, text_color=MUTED,
                         font=ctk.CTkFont(size=10)).pack(anchor="w", padx=14, pady=(10, 0))
            lbl = ctk.CTkLabel(c, text=value, text_color=accent,
                               font=ctk.CTkFont(size=22, weight="bold"))
            lbl.pack(anchor="w", padx=14, pady=(0, 0))
            return lbl

        self.stat_total = stat_card(stats, self.t("stat_total"), str(len(self.entries)), ACCENT_HOVER)
        self.stat_last = stat_card(stats, self.t("stat_last"), self.last_saved or "—", CYAN)
        self.stat_status = stat_card(stats, self.t("stat_status"), "OK", OK)

        self.list_frame = ctk.CTkScrollableFrame(
            content, fg_color="transparent",
            scrollbar_button_color=BORDER,
            scrollbar_button_hover_color=ACCENT,
        )
        self.list_frame.pack(fill="both", expand=True)

        self.empty_label = ctk.CTkLabel(
            self.list_frame, text=self.t("empty"),
            text_color=MUTED, font=ctk.CTkFont(size=14), justify="center",
        )

        self.refresh_table()
        self._lower_bg()
        try:
            layout.lift()
            self.root.update_idletasks()
        except Exception:
            pass

    def _on_row_enter(self, frame):
        self._animate_color(frame, PANEL, PANEL_2)

    def _on_row_leave(self, frame, selected=False):
        self._animate_color(frame, PANEL_2, PANEL_3 if selected else PANEL)

    def refresh_table(self):
        for widget in self.list_frame.winfo_children():
            if widget is not self.empty_label:
                widget.destroy()

        query = self.search_var.get().casefold()
        visible = 0
        for entry in self.entries:
            searchable = (entry.get("site", "") + " " + entry.get("username", "")).casefold()
            if query not in searchable:
                continue
            visible += 1
            self._build_row(entry)

        if visible == 0:
            self.empty_label.pack(pady=60)
        else:
            self.empty_label.pack_forget()

        if hasattr(self, "stat_total"):
            self.stat_total.configure(text=str(len(self.entries)))
            self.stat_last.configure(text=self.last_saved or "—")

    def _build_row(self, entry):
        row = ctk.CTkFrame(
            self.list_frame, fg_color=PANEL, corner_radius=12,
            border_width=1, border_color=BORDER, height=54,
        )
        row.pack(fill="x", pady=4, padx=2)
        row.pack_propagate(False)

        site = entry.get("site", "") or "—"
        initial = site.strip()[0].upper() if site.strip() else "?"

        ctk.CTkLabel(
            row, text=initial, fg_color=ACCENT_DARK,
            text_color=TEXT, corner_radius=10, width=34, height=34,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(side="left", padx=(10, 10))

        site_lbl = ctk.CTkLabel(row, text=site, text_color=TEXT, anchor="w",
                                font=ctk.CTkFont(size=13, weight="bold"))
        site_lbl.pack(side="left", padx=(0, 10), fill="y")

        user_lbl = ctk.CTkLabel(row, text=entry.get("username", "") or "—",
                                text_color=MUTED, anchor="w", font=ctk.CTkFont(size=11))
        user_lbl.pack(side="left", fill="y")

        ctk.CTkLabel(row, text=self.t("saved_tag"), text_color=OK,
                     font=ctk.CTkFont(size=10)).pack(side="right", padx=12)

        selected = self.selected_id == entry["id"]
        if selected:
            row.configure(fg_color=PANEL_3, border_color=ACCENT)

        def on_click(_e, eid=entry["id"]):
            self.selected_id = eid
            self.view_entry()

        for w in (row, site_lbl, user_lbl):
            w.bind("<Button-1>", on_click)

        row.bind("<Enter>", lambda _e, r=row: self._on_row_enter(r))
        row.bind("<Leave>", lambda _e, r=row, s=selected: self._on_row_leave(r, s))

    def get_selected(self):
        if not self.selected_id:
            self.toast(self.t("select_first"))
            return None
        return next((e for e in self.entries if e["id"] == self.selected_id), None)

    # ---- dialogs ---------------------------------------------------------
    def _center(self, win):
        win.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - win.winfo_width()) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - win.winfo_height()) // 2
        win.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _open_dialog(self, title):
        win = ctk.CTkToplevel(self.root)
        win.title(title)
        win.configure(fg_color=PANEL)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        try:
            win.attributes("-alpha", 0.0)
            self._fade_widget_in(win)
        except tk.TclError:
            pass
        return win

    def entry_dialog(self, title, initial=None):
        initial = initial or {}
        win = self._open_dialog(title)
        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=18)

        fields = {}
        labels = [
            ("site", self.t("site")),
            ("username", self.t("login")),
            ("password", self.t("password")),
            ("notes", self.t("notes")),
        ]
        for key, label in labels:
            ctk.CTkLabel(frame, text=label, text_color=MUTED,
                         font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(6, 3))
            show = "•" if key == "password" else None
            widget = self.make_entry(frame, show=show)
            widget.configure(width=420)
            widget.pack(ipady=0)
            widget.insert(0, initial.get(key, ""))
            self._bind_entry_focus(widget)
            fields[key] = widget

        reveal_var = tk.BooleanVar(value=False)
        strength_lbl = ctk.CTkLabel(frame, text="", text_color=MUTED, font=ctk.CTkFont(size=10))

        def toggle_password():
            fields["password"].configure(show="" if reveal_var.get() else "•")

        def update_strength(_e=None):
            txt, color = strength_label(fields["password"].get(), self.lang)
            strength_lbl.configure(text=f"{self.t('strength')} {txt}", text_color=color)

        pw_row = ctk.CTkFrame(frame, fg_color="transparent")
        pw_row.pack(anchor="w", pady=(6, 0))
        ctk.CTkCheckBox(
            pw_row, text=self.t("show_pw"), variable=reveal_var,
            command=toggle_password, checkbox_width=16, checkbox_height=16,
            border_color=BORDER, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            text_color=MUTED, font=ctk.CTkFont(size=11),
        ).pack(side="left")
        strength_lbl.pack(side="left", padx=(12, 0))
        fields["password"].bind("<KeyRelease>", update_strength)
        update_strength()

        result = {"saved": False}

        def save():
            site = fields["site"].get().strip()
            username = fields["username"].get().strip()
            password = fields["password"].get()
            if not site or not password:
                self.toast(self.t("fill_fields"), error=True)
                return
            result["data"] = {
                "site": site,
                "username": username,
                "password": password,
                "notes": fields["notes"].get(),
            }
            result["saved"] = True
            win.destroy()

        buttons = ctk.CTkFrame(frame, fg_color="transparent")
        buttons.pack(fill="x", pady=(16, 0))
        self.make_button(buttons, self.t("save"), save, primary=True).pack(side="left")
        self.make_button(buttons, self.t("cancel"), win.destroy).pack(side="right")
        win.bind("<Return>", lambda _e: save())
        self._center(win)
        self.root.wait_window(win)
        return result.get("data") if result["saved"] else None

    def add_entry(self):
        data = self.entry_dialog(self.t("new_entry"))
        if data:
            data["id"] = secrets.token_hex(8)
            self.entries.append(data)
            self.save_and_refresh()
            self.toast(self.t("entry_added"))

    def edit_entry(self):
        entry = self.get_selected()
        if not entry:
            return
        data = self.entry_dialog(self.t("edit_entry"), entry)
        if data:
            entry.update(data)
            self.save_and_refresh()
            self.toast(self.t("entry_updated"))

    def delete_entry(self):
        entry = self.get_selected()
        if not entry:
            return
        win = self._open_dialog(self.t("delete_title"))
        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(padx=20, pady=18)
        ctk.CTkLabel(frame, text=f"{self.t('delete_confirm')} «{entry['site']}»?",
                     text_color=TEXT, font=ctk.CTkFont(size=13)).pack(pady=(0, 14))
        btns = ctk.CTkFrame(frame, fg_color="transparent")
        btns.pack(fill="x")

        def confirm():
            self.entries = [e for e in self.entries if e["id"] != entry["id"]]
            self.selected_id = None
            self.save_and_refresh()
            self.toast(self.t("entry_deleted"))
            win.destroy()

        self.make_button(btns, self.t("delete"), confirm, danger=True).pack(side="left")
        self.make_button(btns, self.t("cancel"), win.destroy).pack(side="right")
        self._center(win)
        self.root.wait_window(win)

    def view_entry(self):
        entry = self.get_selected()
        if not entry:
            return
        win = self._open_dialog(self.t("view_title"))
        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(padx=20, pady=18)

        for label, value in [
            (self.t("site"), entry.get("site", "")),
            (self.t("login"), entry.get("username", "")),
            (self.t("notes"), entry.get("notes", "")),
        ]:
            ctk.CTkLabel(frame, text=label, text_color=MUTED,
                         font=ctk.CTkFont(size=10)).pack(anchor="w")
            ctk.CTkLabel(frame, text=value or "—", text_color=TEXT,
                         wraplength=400, justify="left",
                         font=ctk.CTkFont(size=13)).pack(anchor="w", pady=(1, 10))

        ctk.CTkLabel(frame, text=self.t("password"), text_color=MUTED,
                     font=ctk.CTkFont(size=10)).pack(anchor="w")
        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", pady=(4, 12))
        password_var = tk.StringVar(value="••••••••••••")
        ctk.CTkLabel(
            row, textvariable=password_var, fg_color=FIELD,
            text_color=TEXT, corner_radius=8,
            width=240, height=38, anchor="w",
            font=ctk.CTkFont(size=13),
        ).pack(side="left")
        shown = {"value": False}

        def toggle():
            shown["value"] = not shown["value"]
            password_var.set(entry["password"] if shown["value"] else "••••••••••••")
            toggle_btn.configure(text=self.t("hide") if shown["value"] else self.t("show"))

        toggle_btn = self.make_button(row, self.t("show"), toggle, small=True)
        toggle_btn.pack(side="left", padx=6)

        self.make_button(
            frame, self.t("copy_pw"),
            lambda: self.copy_password(entry["password"]), primary=True,
        ).pack(fill="x")
        self.make_button(frame, self.t("close"), win.destroy).pack(fill="x", pady=(6, 0))
        self._center(win)

    def copy_password(self, password):
        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        self.root.update()
        if self.clipboard_job:
            self.root.after_cancel(self.clipboard_job)
        self.clipboard_job = self.root.after(20_000, self.clear_clipboard)
        self.toast(self.t("copied"))

    def clear_clipboard(self):
        try:
            current = self.root.clipboard_get()
            if any(e.get("password") == current for e in self.entries):
                self.root.clipboard_clear()
        except tk.TclError:
            pass
        self.clipboard_job = None

    # ---- toast -----------------------------------------------------------
    def toast(self, message: str, error=False, duration=2000):
        if self._toast_win and self._toast_win.winfo_exists():
            self._toast_win.destroy()
        toast = ctk.CTkToplevel(self.root)
        toast.overrideredirect(True)
        toast.configure(fg_color=PANEL_2)
        try:
            toast.attributes("-alpha", 0.0)
        except tk.TclError:
            pass

        bar_color = DANGER if error else OK
        container = ctk.CTkFrame(toast, fg_color=PANEL_2, corner_radius=10)
        container.pack()
        ctk.CTkFrame(container, fg_color=bar_color, width=4, corner_radius=2).pack(
            side="left", fill="y", padx=(6, 0), pady=6
        )
        ctk.CTkLabel(
            container, text=message, text_color=TEXT,
            font=ctk.CTkFont(size=11, weight="bold"),
        ).pack(padx=(8, 16), pady=8)

        self.root.update_idletasks()
        w = toast.winfo_reqwidth()
        h = toast.winfo_reqheight()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y_final = self.root.winfo_rooty() + self.root.winfo_height() - h - 70
        y_start = y_final + 24

        toast.geometry(f"+{x}+{y_start}")
        self._toast_win = toast

        def slide_in(i=0):
            if not toast.winfo_exists() or i > 10:
                return
            t = i / 10
            eased = ease_out_quad(t)
            y = int(y_start + (y_final - y_start) * eased)
            toast.geometry(f"+{x}+{y}")
            toast.after(15, lambda: slide_in(i + 1))

        slide_in()
        self._fade_widget_in(toast)

        def close():
            try:
                a = float(toast.attributes("-alpha"))
            except tk.TclError:
                return
            a -= 0.1
            if a <= 0:
                toast.destroy()
                return
            toast.attributes("-alpha", a)
            toast.after(20, close)

        toast.after(duration, close)

    # ---- generator -------------------------------------------------------
    def generate_password(self):
        win = self._open_dialog(self.t("generator"))
        frame = ctk.CTkFrame(win, fg_color="transparent")
        frame.pack(padx=20, pady=18)

        ctk.CTkLabel(frame, text=self.t("length"), text_color=MUTED,
                     font=ctk.CTkFont(size=11)).pack(anchor="w")

        length = tk.IntVar(value=20)
        length_label = ctk.CTkLabel(frame, text="20", text_color=TEXT,
                                    font=ctk.CTkFont(size=13, weight="bold"))

        def on_slider(value):
            length.set(int(value))
            length_label.configure(text=str(int(value)))

        slider_row = ctk.CTkFrame(frame, fg_color="transparent")
        slider_row.pack(fill="x", pady=(4, 8))
        ctk.CTkSlider(
            slider_row, from_=12, to=64, number_of_steps=52,
            command=on_slider, fg_color=BORDER,
            progress_color=ACCENT, button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
        ).pack(side="left", fill="x", expand=True)
        length_label.pack(side="left", padx=(8, 0))

        out = self.make_entry(frame)
        out.configure(width=400)
        out.pack(ipady=0, pady=(2, 8))

        strength_bar = ctk.CTkProgressBar(
            frame, height=7, corner_radius=4,
            fg_color=PANEL_2, progress_color=OK,
        )
        strength_bar.pack(fill="x", pady=(0, 8))
        strength_bar.set(0)

        def generate():
            n = max(12, min(64, int(length.get())))
            alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
            chars = [
                secrets.choice(string.ascii_lowercase),
                secrets.choice(string.ascii_uppercase),
                secrets.choice(string.digits),
                secrets.choice("!@#$%^&*()-_=+"),
            ]
            chars += [secrets.choice(alphabet) for _ in range(n - len(chars))]
            secrets.SystemRandom().shuffle(chars)
            pw = "".join(chars)
            out.delete(0, "end")
            out.insert(0, pw)
            _, color = strength_label(pw, self.lang)
            strength_bar.configure(progress_color=color)
            strength_bar.set(min(1.0, len(pw) / 40))

        def use_password():
            value = out.get()
            if value:
                self.root.clipboard_clear()
                self.root.clipboard_append(value)
                self.root.update()
                self.toast(self.t("gen_copied"))

        buttons = ctk.CTkFrame(frame, fg_color="transparent")
        buttons.pack(fill="x")
        self.make_button(buttons, self.t("generate"), generate, primary=True).pack(side="left")
        self.make_button(buttons, self.t("copy"), use_password).pack(side="left", padx=6)
        generate()
        self._center(win)

    def save_and_refresh(self):
        try:
            self.persist()
            self.refresh_table()
        except Exception as exc:
            self.toast(f"{self.t('save_err')}: {exc}", error=True)

    def lock(self):
        try:
            self.clear_clipboard()
        except Exception:
            pass
        self.master_password = None
        self.entries = []
        self.selected_id = None

        try:
            self.root.grab_release()
        except Exception:
            pass

        for widget in list(self.root.winfo_children()):
            if widget is self.bg_canvas:
                continue
            try:
                widget.destroy()
            except Exception:
                pass
        try:
            self.root.update()
        except Exception:
            pass

        self.show_unlock_screen()
        try:
            self.root.update()
            self.root.lift()
            self.root.focus_force()
        except Exception:
            pass

    def on_close(self):
        if self.clipboard_job:
            self.root.after_cancel(self.clipboard_job)
        self.clear_clipboard()
        self.master_password = None
        self.entries = []
        self.root.destroy()


def main():
    root = ctk.CTk()
    PasswordManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()