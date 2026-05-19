#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
日常待办 — Windows 桌面每日待办小窗口（增强版）
纯 Python + tkinter + ctypes，无需 Node / Electron / 第三方 pip 包
双击 .py 文件即可运行

v2.0 新增：拖拽排序、右键菜单、批量操作、卡片式设计、圆角风格、
          跨日期拖拽、稍后提醒、紧凑模式、开机自启、数据清理等。
"""

import os, sys, json, time, threading, uuid, ctypes
from datetime import datetime, date, timedelta
from tkinter import (Tk, Frame, Label, Button, Entry, Checkbutton, BooleanVar,
                     Toplevel, Canvas, END, StringVar, IntVar, messagebox,
                     filedialog, font as tkfont, Menu)
from tkinter import ttk

# ═══════════════════════════════════════════════════════════════
# 路径 & 常量
# ═══════════════════════════════════════════════════════════════
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "日常待办数据.json")
SETTINGS_FILE = os.path.join(APP_DIR, "日常待办设置.json")
STARTUP_LNK = os.path.join(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"), "日常待办.lnk")
WIN_W, WIN_H = 360, 540
MIN_W, MIN_H = 300, 380
CHECK_INTERVAL = 30

WEEKDAY_NAMES = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"]

# ═══════════════════════════════════════════════════════════════
# 一、农历日历系统（直接复用 JS 版 LUNAR_INFO 查表算法）
# ═══════════════════════════════════════════════════════════════
LUNAR_INFO = [
    0x04bd8,0x04ae0,0x0a570,0x054d5,0x0d260,0x0d950,0x16554,0x056a0,0x09ad0,0x055d2,
    0x04ae0,0x0a5b6,0x0a4d0,0x0d250,0x1d255,0x0b540,0x0d6a0,0x0ada2,0x095b0,0x14977,
    0x04970,0x0a4b0,0x0b4b5,0x06a50,0x06d40,0x1ab54,0x02b60,0x09570,0x052f2,0x04970,
    0x06566,0x0d4a0,0x0ea50,0x06e95,0x05ad0,0x02b60,0x186e3,0x092e0,0x1c8d7,0x0c950,
    0x0d4a0,0x1d8a6,0x0b550,0x056a0,0x1a5b4,0x025d0,0x092d0,0x0d2b2,0x0a950,0x0b557,
    0x06ca0,0x0b550,0x15355,0x04da0,0x0a5b0,0x14573,0x052b0,0x0a9a8,0x0e950,0x06aa0,
    0x0aea6,0x0ab50,0x04b60,0x0aae4,0x0a570,0x05260,0x0f263,0x0d950,0x05b57,0x056a0,
    0x096d0,0x04dd5,0x04ad0,0x0a4d0,0x0d4d4,0x0d250,0x0d558,0x0b540,0x0b6a0,0x195a6,
    0x095b0,0x049b0,0x0a974,0x0a4b0,0x0b27a,0x06a50,0x06d40,0x0af46,0x0ab60,0x09570,
    0x04af5,0x04970,0x064b0,0x074a3,0x0ea50,0x06b58,0x055c0,0x0ab60,0x096d5,0x092e0,
    0x0c960,0x0d954,0x0d4a0,0x0da50,0x07552,0x056a0,0x0abb7,0x025d0,0x092d0,0x0cab5,
    0x0a950,0x0b4a0,0x0baa4,0x0ad50,0x055d9,0x04ba0,0x0a5b0,0x15176,0x052b0,0x0a930,
    0x07954,0x06aa0,0x0ad50,0x05b52,0x04b60,0x0a6e6,0x0a4e0,0x0d260,0x0ea65,0x0d530,
    0x05aa0,0x076a3,0x096d0,0x04afb,0x04ad0,0x0a4d0,0x1d0b6,0x0d250,0x0d520,0x0dd45,
    0x0b5a0,0x056d0,0x055b2,0x049b0,0x0a577,0x0a4b0,0x0aa50,0x1b255,0x06d20,0x0ada0,
    0x14b63,0x09370,0x049f8,0x04970,0x064b0,0x168a6,0x0ea50,0x06b20,0x1a6c4,0x0aae0,
    0x0a2e0,0x0d2e3,0x0c960,0x0d557,0x0d4a0,0x0da50,0x05d55,0x056a0,0x0a6d0,0x055d4,
    0x052d0,0x0a9b8,0x0a950,0x0b4a0,0x0b6a6,0x0ad50,0x055a0,0x0aba4,0x0a5b0,0x052b0,
    0x0b273,0x06930,0x07337,0x06aa0,0x0ad50,0x14b55,0x04b60,0x0a570,0x054e4,0x0d160,
    0x0e968,0x0d520,0x0daa0,0x16aa6,0x056d0,0x04ae0,0x0a9d4,0x0a4d0,0x0d150,0x0f252,
    0x0d520
]
GAN = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
ZHI = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
SHENGXIAO = ["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
LUNAR_MONTHS = ["正","二","三","四","五","六","七","八","九","十","冬","腊"]
LUNAR_DAYS = [
    "初一","初二","初三","初四","初五","初六","初七","初八","初九","初十",
    "十一","十二","十三","十四","十五","十六","十七","十八","十九","二十",
    "廿一","廿二","廿三","廿四","廿五","廿六","廿七","廿八","廿九","三十"
]

def _lunar_year_days(y):
    info = LUNAR_INFO[y - 1900]
    days = sum(30 if (info >> (4 + i)) & 1 else 29 for i in range(12))
    leap = info & 0xf
    if leap: days += 30 if (info >> 16) & 1 else 29
    return days

def _lunar_month_days(y, m):
    info = LUNAR_INFO[y - 1900]
    leap = info & 0xf
    if leap and m == leap + 1: return 30 if (info >> 16) & 1 else 29
    return 30 if (info >> (4 + m - 1)) & 1 else 29

def solar_to_lunar(dt):
    base = date(1900, 1, 31)
    offset = (dt - base).days
    ly = 1900
    while ly < 2101:
        yd = _lunar_year_days(ly)
        if offset < yd: break
        offset -= yd; ly += 1
    lm, is_leap = 1, False
    leap = LUNAR_INFO[ly - 1900] & 0xf
    for m in range(1, 13):
        md = _lunar_month_days(ly, m)
        if offset < md: lm = m; break
        offset -= md
        if leap and m == leap:
            md = 30 if (LUNAR_INFO[ly - 1900] >> 16) & 1 else 29
            if offset < md: lm = m; is_leap = True; break
            offset -= md
    ld = offset + 1
    gz_idx = (ly - 4) % 60
    return {
        "year": ly, "month": lm, "day": ld, "is_leap": is_leap,
        "ganzhi": GAN[gz_idx % 10] + ZHI[gz_idx % 12],
        "shengxiao": SHENGXIAO[(ly - 4) % 12],
        "month_str": ("闰" if is_leap else "") + LUNAR_MONTHS[lm - 1] + "月",
        "day_str": LUNAR_DAYS[ld - 1],
    }

# ═══════════════════════════════════════════════════════════════
# 二、日期工具函数
# ═══════════════════════════════════════════════════════════════
def today_str():     return date.today().isoformat()
def format_date(dt): return dt.isoformat()
def parse_date(s):   return date.fromisoformat(s)
def weekday_name(dt):return WEEKDAY_NAMES[dt.weekday()]

# ═══════════════════════════════════════════════════════════════
# 三、本地数据持久化
# ═══════════════════════════════════════════════════════════════
def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except: return default if default is not None else {}

def save_json(path, obj):
    try:
        with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, indent=2)
    except Exception as e: print(f"保存失败: {e}")

def load_all_data():       return load_json(DATA_FILE, {})
def save_all_data(data):   save_json(DATA_FILE, data)

def get_date_data(date_str):
    all_data = load_all_data()
    if date_str not in all_data:
        all_data[date_str] = {"todos": []}; save_all_data(all_data)
    return all_data[date_str]

def set_date_data(date_str, day_data):
    all_data = load_all_data()
    all_data[date_str] = day_data
    save_all_data(all_data)

def load_settings():
    return load_json(SETTINGS_FILE, {
        "theme": "system", "always_on_top": False, "opacity": 100,
        "sound_enabled": True, "unfinished_handling": "ask",
        "window_x": None, "window_y": None, "window_w": WIN_W, "window_h": WIN_H,
        "compact_mode": False, "auto_start": False,
    })

def save_settings(s): save_json(SETTINGS_FILE, s)

# ═══════════════════════════════════════════════════════════════
# 四、Windows API 轻量辅助（ctypes）
# ═══════════════════════════════════════════════════════════════
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

def win_flash(hwnd):
    FLASHW_TRAY = 2; FLASHW_TIMERNOFG = 12
    class FLASHWINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("hwnd", ctypes.c_void_p),
                     ("dwFlags", ctypes.c_uint), ("uCount", ctypes.c_uint), ("dwTimeout", ctypes.c_uint)]
    fw = FLASHWINFO(ctypes.sizeof(FLASHWINFO), hwnd, FLASHW_TRAY | FLASHW_TIMERNOFG, 3, 0)
    ctypes.windll.user32.FlashWindowEx(ctypes.byref(fw))

def win_message_box(title, text, icon=0x40):
    threading.Thread(target=lambda: user32.MessageBoxW(0, text, title, icon), daemon=True).start()

def win_beep():
    try: ctypes.windll.user32.MessageBeep(0)
    except: pass

# ── 单实例检测 ──────────────────────────────────────────
LOCK_FILE = os.path.join(APP_DIR, ".todo_app.lock")

def check_single_instance():
    if os.path.exists(LOCK_FILE):
        try:
            with open(LOCK_FILE, "r") as f: pid = int(f.read().strip())
            handle = kernel32.OpenProcess(0x0400, False, pid)
            if handle:
                kernel32.CloseHandle(handle)
                def enum_callback(hwnd, lparam):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        if "日常待办" in buf.value:
                            user32.ShowWindow(hwnd, 5); user32.SetForegroundWindow(hwnd)  # SW_SHOW 恢复 withdraw
                            return False
                    return True
                WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
                user32.EnumWindows(WNDENUMPROC(enum_callback), 0)
                return False
        except: pass
        try: os.remove(LOCK_FILE)
        except: pass
    with open(LOCK_FILE, "w") as f: f.write(str(os.getpid()))
    return True

def release_lock():
    try: os.remove(LOCK_FILE)
    except: pass

# ── 开机自启动 ──────────────────────────────────────────
def set_auto_start(enable):
    """通过 Startup 文件夹快捷方式实现开机自启"""
    if enable:
        # 使用 pythonw.exe（无控制台黑窗）
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if not os.path.exists(pythonw):
            pythonw = sys.executable  # 回退
        script_path = os.path.abspath(__file__)
        # VBS 创建快捷方式：所有路径用 Chr(34) 加双引号，避免空格问题
        vbs = ('Set ws = CreateObject("WScript.Shell")\n'
               f'Set sc = ws.CreateShortcut("{STARTUP_LNK}")\n'
               f'sc.TargetPath = "{pythonw}"\n'
               f'sc.Arguments = Chr(34) & "{script_path}" & Chr(34) & " --topmost"\n'
               f'sc.WorkingDirectory = "{APP_DIR}"\n'
               'sc.Description = "日常待办"\n'
               'sc.Save()\n')
        vbs_path = os.path.join(APP_DIR, "_create_shortcut.vbs")
        with open(vbs_path, "w", encoding="utf-8") as f: f.write(vbs)
        os.system(f'cscript //nologo "{vbs_path}"')
        try: os.remove(vbs_path)
        except: pass
    else:
        try: os.remove(STARTUP_LNK)
        except: pass

def get_auto_start():
    return os.path.exists(STARTUP_LNK)

# ═══════════════════════════════════════════════════════════════
# 五、迷你日历弹窗（Toplevel）
# ═══════════════════════════════════════════════════════════════
class CalendarPopup:
    def __init__(self, parent, on_select, get_dates_with_todos, on_drop_todo=None):
        self.parent = parent
        self.on_select = on_select
        self.get_dates_with_todos = get_dates_with_todos
        self.on_drop_todo = on_drop_todo       # 跨日期拖拽回调
        self.cal_month = date.today()
        self.win = None

    def show(self, x, y):
        if self.win and self.win.winfo_exists(): self.win.destroy()
        self.win = Toplevel(self.parent)
        self.win.overrideredirect(True)
        self.win.geometry(f"+{x-140}+{y+35}")
        self.win.configure(bg="#ffffff")
        self.win.attributes("-topmost", True)
        self.win.bind("<FocusOut>", lambda e: self.hide())
        self._draw()

    def hide(self):
        if self.win: self.win.destroy(); self.win = None

    def _draw(self):
        if not self.win: return
        for w in self.win.winfo_children(): w.destroy()
        # 外层加 2px 灰边模拟阴影
        outer = Frame(self.win, bg="#d0d5da"); outer.pack(padx=0, pady=0)
        f = Frame(outer, bg="#ffffff", padx=10, pady=8); f.pack(padx=1, pady=1)
        # 标题
        hdr = Frame(f, bg="#ffffff"); hdr.pack(fill="x")
        Button(hdr, text="◀", bg="#ffffff", relief="flat", font=("",10), cursor="hand2",
               command=lambda: self._shift(-1)).pack(side="left", padx=6)
        Label(hdr, text=f"{self.cal_month.year}年{self.cal_month.month}月", bg="#ffffff",
              font=("",11,"bold")).pack(side="left", expand=True)
        Button(hdr, text="▶", bg="#ffffff", relief="flat", font=("",10), cursor="hand2",
               command=lambda: self._shift(1)).pack(side="left", padx=6)
        # 星期头
        wh = Frame(f, bg="#ffffff"); wh.pack(fill="x", pady=(6,2))
        for n in ["日","一","二","三","四","五","六"]:
            Label(wh, text=n, bg="#ffffff", fg="#999", font=("",8), width=3).pack(side="left")
        # 日期格
        dates_with_todos = self.get_dates_with_todos()
        today = date.today()
        first = date(self.cal_month.year, self.cal_month.month, 1)
        start_dow = first.weekday() + 1
        if start_dow == 7: start_dow = 0
        prev_month_last = (first - timedelta(days=1)).day
        rows = []; row = []
        for i in range(start_dow):
            d = prev_month_last - start_dow + i + 1
            row.append(("other", d))
        days_in_month = (date(self.cal_month.year, self.cal_month.month % 12 + 1, 1) - timedelta(days=1)).day if self.cal_month.month < 12 else 31
        for d in range(1, days_in_month + 1):
            row.append(("curr", d))
            if len(row) == 7: rows.append(row); row = []
        nd = 1
        while len(row) < 7: row.append(("other", nd)); nd += 1
        if row: rows.append(row)

        bg_color = "#ffffff"
        for r in rows:
            rf = Frame(f, bg=bg_color); rf.pack(fill="x")
            for kind, d in r:
                if kind == "curr":
                    ds = format_date(date(self.cal_month.year, self.cal_month.month, d))
                elif d > 20:
                    pm, py = (self.cal_month.month - 1, self.cal_month.year) if self.cal_month.month > 1 else (12, self.cal_month.year - 1)
                    ds = format_date(date(py, pm, d))
                else:
                    nm, ny = (self.cal_month.month + 1, self.cal_month.year) if self.cal_month.month < 12 else (1, self.cal_month.year + 1)
                    ds = format_date(date(ny, nm, d))

                is_today = ds == today.isoformat()
                is_selected = ds == self.parent.current_date if hasattr(self.parent, 'current_date') else False
                fg = "#bbb" if kind == "other" else ("#fff" if is_today else ("#4a90d9" if is_selected else "#333"))
                bg = "#4a90d9" if is_today else ("#e8f0fe" if is_selected else bg_color)
                b = Button(rf, text=str(d), bg=bg, fg=fg, font=("",9,"bold" if is_today else "normal"),
                           relief="flat", width=2, cursor="hand2", bd=0,
                           command=lambda ds=ds: self._select(ds))
                b.pack(side="left", padx=1, pady=1)
                # 红点 / 橙点
                if ds in dates_with_todos:
                    dot_color = "#e74c3c" if ds >= today.isoformat() else "#f39c12"
                    Label(rf, text="●", bg=bg, fg=dot_color, font=("",6)).place(in_=b, relx=0.72, rely=0.72, anchor="center")
                # 支持拖放到日历日期（跨日期移动）
                if self.on_drop_todo:
                    b.bind("<Enter>", lambda e, btn=b: btn.configure(bg="#d0e4f7" if btn.cget("bg") == bg_color else btn.cget("bg")))
                    b.bind("<Leave>", lambda e, btn=b, obg=bg: btn.configure(bg=obg))

    def _shift(self, delta):
        m = self.cal_month.month + delta; y = self.cal_month.year
        if m < 1: m = 12; y -= 1
        elif m > 12: m = 1; y += 1
        self.cal_month = date(y, m, 1)
        self._draw()

    def _select(self, ds):
        self.on_select(ds)
        self.hide()

# ═══════════════════════════════════════════════════════════════
# 六、提醒设置弹窗
# ═══════════════════════════════════════════════════════════════
class ReminderDialog:
    REPEAT_OPTIONS = ["none:不重复","daily:每天","weekly:工作日","monthly:每月"]
    ADVANCE_OPTIONS = ["0:准时","5:提前5分钟","10:提前10分钟","30:提前30分钟","60:提前1小时"]

    def __init__(self, parent, todo, on_save, on_remove, on_snooze=None):
        self.parent = parent; self.todo = todo
        self.on_save = on_save; self.on_remove = on_remove; self.on_snooze = on_snooze
        self.win = None; self.time_var = StringVar(); self.repeat_var = StringVar(value="none:不重复")
        self.advance_var = StringVar(value="0:准时")

    def show(self):
        if self.win and self.win.winfo_exists(): self.win.destroy()
        self.win = Toplevel(self.parent, bg="#f0f2f5", padx=16, pady=12)
        self.win.title("设置提醒"); self.win.geometry("300x300"); self.win.resizable(False, False)
        self.win.transient(self.parent); self.win.grab_set()
        r = self.todo.get("reminder")
        if r:
            self.time_var.set(r.get("time",""))
            # 匹配存储值到下拉选项
            rep_key = r.get("repeat","none")
            adv_key = str(r.get("advance",0))
            for opt in self.REPEAT_OPTIONS:
                if opt.startswith(rep_key + ":"): self.repeat_var.set(opt); break
            for opt in self.ADVANCE_OPTIONS:
                if opt.startswith(adv_key + ":"): self.advance_var.set(opt); break
        Label(self.win, text="提醒时间 (HH:MM)", bg="#f0f2f5", fg="#666", font=("",8)).pack(anchor="w", pady=(0,2))
        ttk.Entry(self.win, textvariable=self.time_var, width=8, font=("",12)).pack(anchor="w")
        Label(self.win, text="重复方式", bg="#f0f2f5", fg="#666", font=("",8)).pack(anchor="w", pady=(10,2))
        ttk.Combobox(self.win, textvariable=self.repeat_var, values=self.REPEAT_OPTIONS,
                     state="readonly", width=18).pack(anchor="w", fill="x")
        Label(self.win, text="提前提醒", bg="#f0f2f5", fg="#666", font=("",8)).pack(anchor="w", pady=(10,2))
        ttk.Combobox(self.win, textvariable=self.advance_var, values=self.ADVANCE_OPTIONS,
                     state="readonly", width=18).pack(anchor="w")
        bf = Frame(self.win, bg="#f0f2f5"); bf.pack(fill="x", pady=(14,0))
        ttk.Button(bf, text="保存提醒", command=self._save).pack(side="left", padx=2)
        if r: ttk.Button(bf, text="移除提醒", command=self._remove).pack(side="left", padx=2)
        ttk.Button(bf, text="取消", command=self.win.destroy).pack(side="right", padx=2)

    def _save(self):
        t = self.time_var.get().strip()
        if not t or ":" not in t:
            messagebox.showwarning("提示", "请输入正确的时间格式 HH:MM", parent=self.win); return
        # 确保时间格式为 HH:MM（去掉可能的秒或其他后缀）
        parts = t.split(":")
        t = f"{parts[0].zfill(2)[:2]}:{parts[1].zfill(2)[:2]}"
        rep = self.repeat_var.get().split(":")[0]
        adv = self.advance_var.get().split(":")[0]
        self.on_save({"time": t, "repeat": rep, "advance": int(adv)})
        self.win.destroy()

    def _remove(self):
        self.on_remove(); self.win.destroy()

# ═══════════════════════════════════════════════════════════════
# 七、主应用类
# ═══════════════════════════════════════════════════════════════
class TodoApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("日常待办")
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.minsize(MIN_W, MIN_H)
        self.root.overrideredirect(True)
        self.root.configure(bg="#f0f2f5")
        # 状态
        self.current_date = today_str()
        self.settings = load_settings()
        self._theme = "light"
        self._reminder_thread_running = True
        self._last_unfinished_check = None
        self._selected_todos = set()       # 批量选择的待办 ID
        self._drag_data = {"todo_id": None, "start_idx": -1, "target_idx": -1, "widgets": []}
        self._calendar_popup = None
        # 应用设置
        self._apply_geometry()
        self._apply_theme()
        self._apply_topmost()
        self._apply_opacity()
        self._apply_auto_start()
        # 构建 UI
        self._build_ui()
        self._refresh()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        # 启动后台线程
        threading.Thread(target=self._reminder_loop, daemon=True).start()
        self.root.after(60000, self._auto_check_unfinished)
        self._auto_check_unfinished()

    def run(self):
        self.root.mainloop()

    # ── 构建 UI ──────────────────────────────────────────
    def _build_ui(self):
        bg = self._C("bg"); fg = self._C("text"); accent = self._C("accent")
        card_bg = self._C("card_bg")

        # ── 标题栏 ──
        self.titlebar = Frame(self.root, bg=bg, height=30, cursor="fleur")
        self.titlebar.pack(fill="x"); self.titlebar.pack_propagate(False)
        self.titlebar.bind("<Button-1>", self._start_move)
        self.titlebar.bind("<B1-Motion>", self._do_move)
        Label(self.titlebar, text="  日常待办", bg=bg, fg=self._C("text_secondary"), font=("",9)).pack(side="left")
        # 右侧按钮组（置顶按钮单独创建，方便切换文字）
        self.pin_btn = self._make_ttl_btn("📌 置顶", self._toggle_topmost, "窗口置顶")
        for txt, cmd, tip in [("🖼", self._toggle_compact, "紧凑"),
                               ("🌙", self._toggle_theme, "主题"), ("─", self._minimize, "最小化")]:
            self._make_ttl_btn(txt, cmd, tip)
        self._make_ttl_btn("✕", self._on_close, "关闭", hover_bg="#e74c3c", hover_fg="#fff")
        # 根据当前置顶状态初始化按钮文字
        self._update_pin_btn()

        # ── 日期区域（加大字体） ──
        date_outer = Frame(self.root, bg=bg); date_outer.pack(fill="x", padx=8, pady=(10,0))
        date_frame = Frame(date_outer, bg=bg); date_frame.pack(fill="x")
        # 左箭头
        self._make_nav_btn(date_frame, "◀", self._prev_day, "前一天 (←)")
        # 日期文字（可点击打开日历）
        self.date_main_lbl = Label(date_frame, text="", bg=bg, fg=accent,
                                    font=("Microsoft YaHei", 17, "bold"), cursor="hand2")
        self.date_main_lbl.pack(side="left", expand=True)
        self.date_main_lbl.bind("<Button-1>", self._open_calendar)
        # 右箭头
        self._make_nav_btn(date_frame, "▶", self._next_day, "后一天 (→)")
        # 农历 + 星期行
        sub_line = Frame(date_outer, bg=bg); sub_line.pack(fill="x")
        self.weekday_lbl = Label(sub_line, text="", bg=bg, fg=self._C("text_secondary"), font=("Microsoft YaHei", 11))
        self.weekday_lbl.pack(side="left")
        self.lunar_label = Label(sub_line, text="", bg=bg, fg=self._C("text_muted"), font=("Microsoft YaHei", 9))
        self.lunar_label.pack(side="left", padx=10)
        # 今天按钮
        self._make_btn(sub_line, " 今 天 ", self._go_today, "回到今天 (T)", side="right", accent=True)

        # ── 输入区 ──
        input_frame = Frame(self.root, bg=bg); input_frame.pack(fill="x", padx=8, pady=(8,0))
        self.todo_entry = Entry(input_frame, bg=self._C("input_bg"), fg=fg, font=("Microsoft YaHei", 10),
                                relief="flat", insertbackground=fg, highlightthickness=0)
        self.todo_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0,4))
        self.todo_entry.bind("<Return>", lambda e: self._add_todo())
        self.todo_entry.bind("<FocusIn>", lambda e: self.todo_entry.configure(highlightbackground=accent, highlightthickness=2))
        self.todo_entry.bind("<FocusOut>", lambda e: self.todo_entry.configure(highlightthickness=0))
        # 添加按钮
        add_btn = Button(input_frame, text="＋", bg=accent, fg="#fff", font=("",15), relief="flat",
                         cursor="hand2", activebackground=self._C("accent_hover"), activeforeground="#fff",
                         command=self._add_todo, bd=0, padx=10, pady=1)
        add_btn.pack(side="left")
        self._bind_hover(add_btn, accent, self._C("accent_hover"), "#fff")

        # ── 统计 + 批量操作栏 ──
        stat_frame = Frame(self.root, bg=bg); stat_frame.pack(fill="x", padx=8, pady=2)
        self.count_label = Label(stat_frame, text="0 项待办", bg=bg, fg=self._C("text_secondary"), font=("",8))
        self.count_label.pack(side="left")
        self._make_btn(stat_frame, "全选", self._select_all, "全选/取消全选", small=True)
        self._make_btn(stat_frame, "批量删", self._batch_delete, "删除选中", small=True)
        self._make_btn(stat_frame, "清已完成", self._clear_completed, "清空已完成", small=True)

        # ── 待办列表（卡片式） ──
        list_bg = self._C("list_bg")
        self.todo_frame = Frame(self.root, bg=list_bg)
        self.todo_frame.pack(fill="both", expand=True, padx=0, pady=0)
        self.canvas = _make_scrollable(self.root, self.todo_frame, list_bg)
        self.canvas.pack(fill="both", expand=True)
        self.inner = Frame(self.canvas, bg=list_bg, padx=6, pady=2)
        self.canvas.create_window((0,0), window=self.inner, anchor="nw", tags="inner")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # ── 底部栏 ──
        bottom = Frame(self.root, bg=bg, height=32); bottom.pack(fill="x", side="bottom")
        self._make_btn(bottom, "⚙", self._open_settings, "设置")
        self._make_btn(bottom, "📤", self._export_data, "导出JSON")
        self._make_btn(bottom, "📥", self._import_data, "导入JSON")
        self._make_btn(bottom, "📋→今", self._move_yesterday, "迁移昨日待办")
        self._make_btn(bottom, "退出", self._quit, "彻底退出", hover_bg="#e74c3c", hover_fg="#fff")
        # 紧凑模式下调整内边距
        if self.settings.get("compact_mode"):
            for w in [stat_frame, input_frame, bottom]:
                w.pack_configure(padx=4, pady=1)

    # ── 按钮工厂 ─────────────────────────────────────────
    def _make_ttl_btn(self, text, cmd, tip, hover_bg=None, hover_fg=None):
        """标题栏小按钮"""
        default_bg = self._C("bg"); default_fg = self._C("text")
        b = Button(self.titlebar, text=text, bg=default_bg, fg=default_fg, font=("",10), relief="flat",
                   cursor="hand2", activebackground=default_bg, activeforeground=default_fg, command=cmd, bd=0, padx=4)
        b.pack(side="right")
        self._bind_hover(b, default_bg, hover_bg or self._C("hover_bg"), hover_fg or default_fg)
        if tip: _add_tooltip(b, tip)
        return b

    def _make_nav_btn(self, parent, text, cmd, tip):
        """日期导航箭头按钮（加大点击区域）"""
        b = Button(parent, text=text, bg=self._C("bg"), fg=self._C("text"), font=("",14), relief="flat",
                   cursor="hand2", activebackground=self._C("bg"), bd=0, padx=8, pady=2, command=cmd)
        b.pack(side="left"); _add_tooltip(b, tip)

    def _make_btn(self, parent, text, cmd, tip="", side="left", small=False, accent=False, hover_bg=None, hover_fg=None):
        """通用按钮"""
        default_bg = self._C("accent") if accent else self._C("bg")
        default_fg = "#fff" if accent else self._C("text")
        fs = 8 if small else 10
        b = Button(parent, text=text, bg=default_bg, fg=default_fg, font=("",fs), relief="flat",
                   cursor="hand2", activebackground=default_bg, activeforeground=default_fg,
                   command=cmd, bd=0, padx=6, pady=1)
        b.pack(side=side, padx=1, pady=1)
        hbg = hover_bg or (self._C("accent_light") if accent else self._C("hover_bg"))
        hfg = hover_fg or default_fg
        if accent: self._bind_hover(b, default_bg, hbg, hfg)
        else: self._bind_hover(b, default_bg, hbg, hfg)
        if tip: _add_tooltip(b, tip)
        return b

    def _bind_hover(self, widget, default_bg, hover_bg, hover_fg):
        """悬停变色 + 点击缩放反馈（安全恢复原始字号）"""
        orig_fg = widget.cget("fg")  # 保存初始前景色
        widget.bind("<Enter>", lambda e, w=widget: w.configure(bg=hover_bg, fg=hover_fg))
        widget.bind("<Leave>", lambda e, w=widget, bg=default_bg, fg=orig_fg: w.configure(bg=bg, fg=fg))
        # 点击缩放：按下记原始字号并缩小，松开恢复
        def _get_font_size(w):
            try:
                for p in str(w.cget("font")).split():
                    try: return int(p)
                    except: continue
            except: pass
            return 10
        def on_press(e):
            w = e.widget
            w._orig_font = w.cget("font")
            sz = max(7, _get_font_size(w) - 1)
            w.configure(font=("", sz))
        def on_release(e):
            w = e.widget
            if hasattr(w, '_orig_font'):
                w.configure(font=w._orig_font)
        widget.bind("<Button-1>", on_press, add="+")
        widget.bind("<ButtonRelease-1>", on_release, add="+")

    # ── 日期导航 ──────────────────────────────────────────
    def _navigate(self, date_str):
        self.current_date = date_str; self._selected_todos.clear(); self._refresh()

    def _prev_day(self):
        self._navigate(format_date(parse_date(self.current_date) - timedelta(days=1)))

    def _next_day(self):
        self._navigate(format_date(parse_date(self.current_date) + timedelta(days=1)))

    def _go_today(self):
        self._navigate(today_str())

    # ── 日历弹窗 ──────────────────────────────────────────
    def _open_calendar(self, event=None):
        x = self.root.winfo_rootx() + 60; y = self.root.winfo_rooty() + 70
        self._calendar_popup = CalendarPopup(self, self._navigate, self._get_dates_with_todos, self._drop_to_date)
        self._calendar_popup.show(x, y)

    def _get_dates_with_todos(self):
        all_data = load_all_data()
        return {ds for ds, d in all_data.items() if any(not t.get("completed") for t in d.get("todos",[]))}

    def _drop_to_date(self, todo_id, target_date_str):
        """跨日期移动待办"""
        if target_date_str == self.current_date: return
        day_data = get_date_data(self.current_date)
        idx = next((i for i, t in enumerate(day_data["todos"]) if t["id"] == todo_id), -1)
        if idx == -1: return
        todo = day_data["todos"].pop(idx)
        set_date_data(self.current_date, day_data)
        target_data = get_date_data(target_date_str)
        todo["order"] = len(target_data["todos"])
        target_data["todos"].append(todo)
        set_date_data(target_date_str, target_data)
        self._refresh(); self._toast(f"已移动到 {target_date_str}")

    # ── 待办 CRUD ────────────────────────────────────────
    def _add_todo(self, text=None, target_date=None):
        if text is None:
            text = self.todo_entry.get().strip()
            if not text: return
            self.todo_entry.delete(0, END)
        date_str = target_date or self.current_date
        day_data = get_date_data(date_str)
        todo = {"id": uuid.uuid4().hex[:10], "text": text, "completed": False,
                "created_at": datetime.now().isoformat(), "order": len(day_data["todos"]), "reminder": None}
        day_data["todos"].append(todo)
        set_date_data(date_str, day_data)
        if date_str == self.current_date: self._refresh()

    def _toggle_todo(self, todo_id):
        day_data = get_date_data(self.current_date)
        for t in day_data["todos"]:
            if t["id"] == todo_id:
                t["completed"] = not t["completed"]
                if t["completed"]: t["completed_at"] = datetime.now().isoformat()
                else: t.pop("completed_at", None)
                break
        set_date_data(self.current_date, day_data)
        self._refresh()

    def _edit_todo(self, todo_id):
        day_data = get_date_data(self.current_date)
        todo = next((t for t in day_data["todos"] if t["id"] == todo_id), None)
        if not todo: return
        dlg = Toplevel(self.root, bg=self._C("bg"), padx=12, pady=8)
        dlg.title("编辑待办"); dlg.geometry("320x110"); dlg.transient(self.root); dlg.grab_set()
        ev = StringVar(value=todo["text"])
        ttk.Entry(dlg, textvariable=ev, font=("",11)).pack(fill="x", pady=6, ipady=2)
        bf = Frame(dlg, bg=self._C("bg")); bf.pack(fill="x")
        ttk.Button(bf, text="保存", command=lambda: (self._do_edit(todo, ev.get().strip(), day_data), dlg.destroy())).pack(side="left", padx=4)
        ttk.Button(bf, text="取消", command=dlg.destroy).pack(side="right", padx=4)

    def _do_edit(self, todo, new_text, day_data):
        if new_text:
            todo["text"] = new_text
            set_date_data(self.current_date, day_data); self._refresh()

    def _delete_todo(self, todo_id):
        day_data = get_date_data(self.current_date)
        day_data["todos"] = [t for t in day_data["todos"] if t["id"] != todo_id]
        self._selected_todos.discard(todo_id)
        set_date_data(self.current_date, day_data)
        self._refresh()

    def _clear_completed(self):
        day_data = get_date_data(self.current_date)
        before = len(day_data["todos"])
        day_data["todos"] = [t for t in day_data["todos"] if not t["completed"]]
        self._selected_todos = {tid for tid in self._selected_todos if any(t["id"] == tid and not t.get("completed") for t in day_data["todos"])}
        set_date_data(self.current_date, day_data)
        self._refresh()
        removed = before - len(day_data["todos"])
        if removed > 0: self._toast(f"已清除 {removed} 项")

    def _copy_todo(self, todo_id, target_date_str):
        day_data = get_date_data(self.current_date)
        todo = next((t for t in day_data["todos"] if t["id"] == todo_id), None)
        if not todo: return
        td = get_date_data(target_date_str)
        new_todo = {**todo, "id": uuid.uuid4().hex[:10], "completed": False,
                    "created_at": datetime.now().isoformat(), "order": len(td["todos"])}
        new_todo.pop("completed_at", None); new_todo.pop("_triggered", None)
        td["todos"].append(new_todo)
        set_date_data(target_date_str, td)
        self._toast(f"已复制到 {target_date_str}")

    # ── 批量操作 ──────────────────────────────────────────
    def _select_all(self):
        day_data = get_date_data(self.current_date)
        todos = day_data.get("todos", [])
        if len(self._selected_todos) == len(todos):
            self._selected_todos.clear()
        else:
            self._selected_todos = {t["id"] for t in todos}
        self._refresh()

    def _batch_delete(self):
        if not self._selected_todos:
            self._toast("请先选择待办事项"); return
        if not messagebox.askyesno("确认删除", f"确定要删除选中的 {len(self._selected_todos)} 项待办吗？"):
            return
        day_data = get_date_data(self.current_date)
        day_data["todos"] = [t for t in day_data["todos"] if t["id"] not in self._selected_todos]
        self._selected_todos.clear()
        set_date_data(self.current_date, day_data)
        self._refresh()

    # ── 拖拽排序 ──────────────────────────────────────────
    def _on_drag_start(self, event, todo_id):
        self._drag_data["todo_id"] = todo_id
        day_data = get_date_data(self.current_date)
        for i, t in enumerate(day_data["todos"]):
            if t["id"] == todo_id:
                self._drag_data["start_idx"] = i; break
        # 降低被拖卡片透明度
        for w in self.inner.winfo_children():
            if hasattr(w, '_todo_id') and w._todo_id == todo_id:
                try: w.configure(bg=self._C("accent_light"))
                except: pass

    def _on_drag_motion(self, event):
        if not self._drag_data["todo_id"]: return
        # 根据鼠标 Y 坐标找到目标位置
        y = event.y_root - self.inner.winfo_rooty()
        day_data = get_date_data(self.current_date)
        card_height = 44
        target_idx = max(0, min(len(day_data["todos"]) - 1, y // card_height))
        self._drag_data["target_idx"] = target_idx

    def _on_drag_release(self, event):
        todo_id = self._drag_data["todo_id"]
        start = self._drag_data["start_idx"]
        target = self._drag_data.get("target_idx", start)
        self._drag_data = {"todo_id": None, "start_idx": -1, "target_idx": -1, "widgets": []}

        if not todo_id or start < 0 or target < 0 or start == target:
            self._refresh(); return

        day_data = get_date_data(self.current_date)
        # 检查是否拖到了日历区域（跨日期）
        cal = self._calendar_popup
        if cal and cal.win and cal.win.winfo_exists():
            cx, cy = cal.win.winfo_rootx(), cal.win.winfo_rooty()
            cw, ch = cal.win.winfo_width(), cal.win.winfo_height()
            if cx <= event.x_root <= cx + cw and cy <= event.y_root <= cy + ch:
                self._toast("拖到日历日期上可跨日期移动"); self._refresh(); return

        todo = day_data["todos"].pop(start)
        day_data["todos"].insert(target, todo)
        for i, t in enumerate(day_data["todos"]): t["order"] = i
        set_date_data(self.current_date, day_data)
        self._refresh()

    # ── 提醒系统 ──────────────────────────────────────────
    def _open_reminder(self, todo_id):
        day_data = get_date_data(self.current_date)
        todo = next((t for t in day_data["todos"] if t["id"] == todo_id), None)
        if not todo: return
        def on_save(rem):
            todo["reminder"] = rem; todo.pop("snooze_until", None)
            set_date_data(self.current_date, day_data); self._refresh()
        def on_remove():
            todo["reminder"] = None; todo.pop("snooze_until", None)
            set_date_data(self.current_date, day_data); self._refresh()
        ReminderDialog(self.root, todo, on_save, on_remove).show()

    def _reminder_loop(self):
        while self._reminder_thread_running:
            try: self.root.after(0, self._check_reminders)
            except: pass
            time.sleep(CHECK_INTERVAL)

    def _check_reminders(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        today = today_str()
        all_data = load_all_data()
        for date_str, day_data in all_data.items():
            for todo in day_data.get("todos", []):
                r = todo.get("reminder")
                if not r or todo.get("completed"): continue
                trigger_key = date_str + "_" + current_time
                if r.get("_triggered") == trigger_key: continue
                # 检查稍后提醒
                snooze = todo.get("snooze_until")
                if snooze and now < datetime.fromisoformat(snooze): continue
                reminder_time = r.get("time","")
                advance = int(r.get("advance", 0))
                parts = reminder_time.split(":")
                if len(parts) != 2: continue
                total_min = int(parts[0])*60 + int(parts[1]) - advance
                if total_min < 0: total_min = 0
                trigger_time = f"{total_min//60:02d}:{total_min%60:02d}"
                if current_time == trigger_time and self._should_remind_today(r, now):
                    self._trigger_reminder(todo, date_str)
                    r["_triggered"] = trigger_key
        save_all_data(all_data)

    def _should_remind_today(self, reminder, now):
        repeat = reminder.get("repeat","none")
        if repeat == "none": return True
        if repeat == "daily": return True
        if repeat == "weekly": return now.weekday() < 5
        if repeat == "monthly": return True
        return True

    def _trigger_reminder(self, todo, date_str):
        text = todo["text"]
        if self.settings.get("sound_enabled", True): win_beep()
        hwnd = int(self.root.frame(), 16)
        win_flash(hwnd)
        # 弹窗带稍后提醒选项
        def show_dialog():
            ans = messagebox.askyesnocancel("⏰ 待办提醒",
                f"{text}\n（{date_str}）\n\n「是」= 稍后5分钟\n「否」= 稍后15分钟\n「取消」= 关闭")
            if ans is True:
                todo["snooze_until"] = (datetime.now() + timedelta(minutes=5)).isoformat()
                save_all_data(load_all_data())
            elif ans is False:
                todo["snooze_until"] = (datetime.now() + timedelta(minutes=15)).isoformat()
                save_all_data(load_all_data())
        threading.Thread(target=show_dialog, daemon=True).start()

    # ── 窗口操作 ──────────────────────────────────────────
    def _start_move(self, event):
        self._drag_x = event.x; self._drag_y = event.y
    def _do_move(self, event):
        self.root.geometry(f"+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}")
    def _toggle_topmost(self):
        self.settings["always_on_top"] = not self.settings.get("always_on_top")
        self._apply_topmost(); save_settings(self.settings)
        self._update_pin_btn()
    def _apply_topmost(self):
        self.root.attributes("-topmost", self.settings.get("always_on_top", False))
    def _update_pin_btn(self):
        """更新置顶按钮的图标和文字"""
        if self.settings.get("always_on_top"):
            self.pin_btn.configure(text="📍 已置顶", fg=self._C("accent"))
        else:
            self.pin_btn.configure(text="📌 置顶", fg=self._C("text"))
    def _toggle_compact(self):
        self.settings["compact_mode"] = not self.settings.get("compact_mode", False)
        save_settings(self.settings)
        self._toast("紧凑模式已开启" if self.settings["compact_mode"] else "宽松模式已恢复")
        self._rebuild_ui()
    def _toggle_theme(self):
        self._theme = "dark" if self._theme == "light" else "light"
        self.settings["theme"] = self._theme; save_settings(self.settings)
        self._apply_theme(); self._rebuild_ui()
    def _minimize(self):
        """最小化 — 隐藏窗口，双击快捷方式可恢复"""
        self.root.withdraw()

    def _on_close(self):
        """关闭按钮 — 隐藏到后台，双击快捷方式可恢复"""
        self.root.withdraw()
    def _quit(self):
        self._reminder_thread_running = False
        try:
            g = self.root.geometry()
            parts = g.replace("+","x").split("x")
            if len(parts) >= 4:
                self.settings["window_w"] = int(parts[0]); self.settings["window_h"] = int(parts[1])
                self.settings["window_x"] = int(parts[2]); self.settings["window_y"] = int(parts[3])
        except: pass
        save_settings(self.settings)
        release_lock()
        self.root.destroy()

    def _rebuild_ui(self):
        """切换主题/紧凑模式后重建 UI"""
        for w in self.root.winfo_children(): w.destroy()
        self._build_ui(); self._refresh()

    # ── 主题 & 外观 ───────────────────────────────────────
    def _C(self, key):
        dark = self._theme == "dark"
        if dark:
            return {"bg":"#1a1d23","text":"#e0e4ea","text_secondary":"#9098a5","text_muted":"#555a63",
                    "accent":"#5c9ce6","accent_hover":"#4a8ad4","accent_light":"#1e2d42",
                    "input_bg":"#2a2d35","list_bg":"#1a1d23","border":"#3a3e48",
                    "card_bg":"#252830","card_done_bg":"#1e2127","hover_bg":"#2e323a",
                    "danger":"#e0554a","warning":"#f0a830","shadow":"#0d0e11"}.get(key, "#333")
        return {"bg":"#f0f2f5","text":"#2c3e50","text_secondary":"#7f8c8d","text_muted":"#bdc3c7",
                "accent":"#4a90d9","accent_hover":"#357abd","accent_light":"#e8f0fe",
                "input_bg":"#ffffff","list_bg":"#f0f2f5","border":"#e0e4e8",
                "card_bg":"#ffffff","card_done_bg":"#f5f6f8","hover_bg":"#e8eaed",
                "danger":"#e74c3c","warning":"#f39c12","shadow":"#d0d5da"}.get(key, "#333")

    def _apply_theme(self):
        self._theme = self.settings.get("theme","system")
        if self._theme == "system":
            try:
                import winreg
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
                val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                self._theme = "light" if val else "dark"
            except: self._theme = "light"
        bg = self._C("bg"); fg = self._C("text")
        self.root.configure(bg=bg)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", background=bg, foreground=fg, font=("",9))
        style.configure("TEntry", fieldbackground=self._C("input_bg"), foreground=fg)
        style.map("TButton", background=[("active", self._C("accent"))])
        # 滚动条美化
        style.configure("Vertical.TScrollbar", background=bg, troughcolor=bg, arrowcolor=fg, bordercolor=bg)

    def _apply_geometry(self):
        s = self.settings
        w = s.get("window_w", WIN_W); h = s.get("window_h", WIN_H)
        x = s.get("window_x"); y = s.get("window_y")
        geo = f"{w}x{h}"
        if x is not None and y is not None: geo += f"+{x}+{y}"
        try: self.root.geometry(geo)
        except: self.root.geometry(f"{WIN_W}x{WIN_H}")

    def _apply_opacity(self):
        try: self.root.attributes("-alpha", max(0.3, self.settings.get("opacity",100)/100))
        except: pass

    def _apply_auto_start(self):
        """根据设置同步开机自启状态"""
        want = self.settings.get("auto_start", False)
        exists = get_auto_start()
        if want and not exists:
            set_auto_start(True)
        elif not want and exists:
            set_auto_start(False)

    # ── 刷新列表渲染 ──────────────────────────────────────
    def _refresh(self):
        dt = parse_date(self.current_date)
        lunar = solar_to_lunar(dt)
        is_today = self.current_date == today_str()

        # 日期显示
        self.date_main_lbl.configure(
            text=f"{dt.year}年{dt.month}月{dt.day}日",
            fg=self._C("accent") if is_today else self._C("text"))
        self.weekday_lbl.configure(text=weekday_name(dt))
        self.lunar_label.configure(text=f"{lunar['ganzhi']}年（{lunar['shengxiao']}）{lunar['month_str']}{lunar['day_str']}")

        # 待办列表
        day_data = get_date_data(self.current_date)
        todos = day_data.get("todos", [])
        todos.sort(key=lambda t: (t.get("completed", False), t.get("order", 0)))
        is_past = self.current_date < today_str()
        compact = self.settings.get("compact_mode", False)

        for w in self.inner.winfo_children(): w.destroy()

        if not todos:
            Label(self.inner, text="✨ 暂无待办事项\n在上方输入框添加吧",
                  bg=self._C("list_bg"), fg=self._C("text_muted"), font=("",10)).pack(pady=40)
        else:
            for todo in todos:
                self._render_todo_card(todo, is_past, compact)

        # 计数
        undone = sum(1 for t in todos if not t.get("completed"))
        total = len(todos)
        if total == 0:
            self.count_label.configure(text="0 项待办")
        else:
            parts = []
            if undone > 0: parts.append(f"{undone} 项未完成")
            done = total - undone
            if done > 0: parts.append(f"{done} 项已完成")
            sel = len(self._selected_todos)
            if sel > 0: parts.append(f"{sel} 项已选")
            self.count_label.configure(text=" · ".join(parts))

    def _render_todo_card(self, todo, is_past, compact):
        """渲染单条待办卡片（增强版：阴影、圆角模拟、拖拽、右键菜单）"""
        card_bg = self._C("card_bg"); fg = self._C("text"); list_bg = self._C("list_bg")
        completed = todo.get("completed", False)
        overdue = not completed and is_past
        selected = todo["id"] in self._selected_todos
        pad = 3 if compact else 5

        # ── 阴影层（深色 Frame 偏移模拟） ──
        shadow = Frame(self.inner, bg=self._C("shadow"), height=1)
        shadow.pack(fill="x", padx=6, pady=(pad, 0))
        shadow._todo_id = todo["id"]  # 拖拽查找用
        # ── 卡片主体 ──
        card_bg_actual = self._C("card_done_bg") if completed else (self._C("accent_light") if selected else card_bg)
        card_bd = 2 if selected else 1
        card_bd_color = self._C("accent") if selected else self._C("border")
        card = Frame(shadow, bg=card_bg_actual, bd=card_bd, relief="flat",
                     highlightbackground=card_bd_color, highlightthickness=card_bd)
        card.pack(fill="x", padx=1, pady=1)
        card._todo_id = todo["id"]
        # 拖拽绑定
        card.bind("<Button-1>", lambda e, tid=todo["id"]: self._on_drag_start(e, tid))
        card.bind("<B1-Motion>", self._on_drag_motion)
        card.bind("<ButtonRelease-1>", self._on_drag_release)
        # 右键菜单
        card.bind("<Button-3>", lambda e, tid=todo["id"]: self._show_context_menu(e, tid))
        # 悬停上浮效果
        def on_enter(e, c=card):
            c.configure(highlightbackground=self._C("accent"), highlightthickness=2)
        def on_leave(e, c=card):
            c.configure(highlightbackground=card_bd_color, highlightthickness=card_bd)
        card.bind("<Enter>", on_enter); card.bind("<Leave>", on_leave)

        inner_card = Frame(card, bg=card_bg_actual, padx=6, pady=(3 if compact else 5))
        inner_card.pack(fill="x")

        # 复选框
        cb_var = BooleanVar(value=completed)
        cb = Checkbutton(inner_card, variable=cb_var, bg=card_bg_actual,
                         activebackground=card_bg_actual, fg=fg,
                         selectcolor=card_bg_actual,
                         command=lambda tid=todo["id"]: self._toggle_todo(tid))
        cb.pack(side="left")

        # 文本
        text = todo["text"]
        font_style = ("Microsoft YaHei", 9 if compact else 10, "overstrike" if completed else "normal")
        fg_color = "#aaa" if completed else ("#f39c12" if overdue else fg)
        text_lbl = Label(inner_card, text=text, bg=card_bg_actual, fg=fg_color, font=font_style,
                         anchor="w", justify="left", wraplength=240)
        text_lbl.pack(side="left", fill="x", expand=True, padx=4)
        # 双击编辑
        text_lbl.bind("<Double-Button-1>", lambda e, tid=todo["id"]: self._edit_todo(tid))
        # 在 Label 上也绑定右键（因为 Frame 右键可能被 Label 覆盖）
        text_lbl.bind("<Button-3>", lambda e, tid=todo["id"]: self._show_context_menu(e, tid))

        # 提醒图标
        has_reminder = todo.get("reminder") is not None
        rcolor = self._C("warning") if has_reminder else self._C("text_muted")
        rlbl = Label(inner_card, text="⏰" if has_reminder else "🔔", bg=card_bg_actual, fg=rcolor,
                     font=("",9), cursor="hand2")
        rlbl.pack(side="left", padx=2)
        rlbl.bind("<Button-1>", lambda e, tid=todo["id"]: self._open_reminder(tid))
        if has_reminder:
            rt = todo["reminder"]["time"]
            Label(inner_card, text=rt, bg=card_bg_actual, fg=self._C("text_secondary"), font=("",7)).pack(side="left")

        # 删除按钮
        del_lbl = Label(inner_card, text="✕", bg=card_bg_actual, fg=self._C("text_muted"),
                        font=("",10), cursor="hand2")
        del_lbl.pack(side="right", padx=2)
        del_lbl.bind("<Button-1>", lambda e, tid=todo["id"]: self._delete_todo(tid))
        del_lbl.bind("<Enter>", lambda e, b=del_lbl: b.configure(fg=self._C("danger")))
        del_lbl.bind("<Leave>", lambda e, b=del_lbl: b.configure(fg=self._C("text_muted")))

    # ── 右键菜单 ──────────────────────────────────────────
    def _show_context_menu(self, event, todo_id):
        menu = Menu(self.root, tearoff=0, bg=self._C("card_bg"), fg=self._C("text"),
                    activebackground=self._C("accent"), activeforeground="#fff", font=("",9))
        menu.add_command(label="✏ 编辑", command=lambda: self._edit_todo(todo_id))
        menu.add_command(label="🗑 删除", command=lambda: self._delete_todo(todo_id))
        menu.add_separator()
        menu.add_command(label="📋 复制到今天", command=lambda: self._copy_todo(todo_id, today_str()))
        menu.add_command(label="📋 复制到其他日期…", command=lambda: self._copy_to_date_dialog(todo_id))
        menu.add_separator()
        menu.add_command(label="⏰ 设置提醒", command=lambda: self._open_reminder(todo_id))
        menu.add_separator()
        # 选择/取消选择
        if todo_id in self._selected_todos:
            menu.add_command(label="☐ 取消选择", command=lambda: (self._selected_todos.discard(todo_id), self._refresh()))
        else:
            menu.add_command(label="☑ 选择", command=lambda: (self._selected_todos.add(todo_id), self._refresh()))
        menu.post(event.x_root, event.y_root)

    def _copy_to_date_dialog(self, todo_id):
        dlg = Toplevel(self.root, bg=self._C("bg"), padx=12, pady=8)
        dlg.title("复制到日期"); dlg.geometry("280x100"); dlg.transient(self.root); dlg.grab_set()
        Label(dlg, text="目标日期 (YYYY-MM-DD)：", bg=self._C("bg"), fg=self._C("text"), font=("",9)).pack(anchor="w")
        dv = StringVar(value=today_str())
        ttk.Entry(dlg, textvariable=dv, font=("",10)).pack(fill="x", pady=4)
        def do():
            ds = dv.get().strip()
            try: parse_date(ds); self._copy_todo(todo_id, ds); dlg.destroy()
            except: messagebox.showwarning("格式错误", "请输入 YYYY-MM-DD 格式", parent=dlg)
        ttk.Button(dlg, text="确定", command=do).pack(side="left", padx=4)
        ttk.Button(dlg, text="取消", command=dlg.destroy).pack(side="right", padx=4)

    # ── 未完成待办迁移 ───────────────────────────────────
    def _auto_check_unfinished(self):
        now = datetime.now()
        if now.hour != 0: return
        today = today_str()
        if self._last_unfinished_check == today: return
        self._last_unfinished_check = today
        yesterday = format_date(date.today() - timedelta(days=1))
        yd = get_date_data(yesterday)
        unfinished = [t for t in yd.get("todos", []) if not t.get("completed")]
        if not unfinished: return
        handling = self.settings.get("unfinished_handling", "ask")
        if handling == "move":
            self._do_move_unfinished(yesterday, today, unfinished)
        elif handling == "complete":
            for t in unfinished: t["completed"] = True; t["completed_at"] = now.isoformat()
            set_date_data(yesterday, yd)
        elif handling == "ask":
            self.root.after(100, lambda: self._ask_unfinished(yesterday, today, unfinished))

    def _ask_unfinished(self, yesterday, today, unfinished):
        count = len(unfinished)
        # 使用自定义对话框
        dlg = Toplevel(self.root, bg=self._C("bg"), padx=16, pady=12)
        dlg.title("昨日待办处理"); dlg.geometry("340x200"); dlg.transient(self.root); dlg.grab_set()
        Label(dlg, text=f"昨天（{yesterday}）有 {count} 项待办未完成", bg=self._C("bg"),
              fg=self._C("text"), font=("",10)).pack(pady=(0,8))
        remember_var = BooleanVar(value=False)
        def do(action):
            if remember_var.get():
                self.settings["unfinished_handling"] = action; save_settings(self.settings)
            if action == "move":
                self._do_move_unfinished(yesterday, today, unfinished)
            elif action == "complete":
                yd = get_date_data(yesterday)
                for t in unfinished: t["completed"] = True; t["completed_at"] = datetime.now().isoformat()
                set_date_data(yesterday, yd); self._refresh()
            dlg.destroy()
        btn_frame = Frame(dlg, bg=self._C("bg")); btn_frame.pack(fill="x", pady=4)
        ttk.Button(btn_frame, text="转移到今天", command=lambda: do("move")).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="标记为完成", command=lambda: do("complete")).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="保留在原日期", command=lambda: do("keep")).pack(fill="x", pady=2)
        Checkbutton(dlg, text="记住我的选择，以后不再询问", variable=remember_var, bg=self._C("bg"),
                    fg=self._C("text_secondary"), font=("",8)).pack(anchor="w", pady=(4,0))

    def _do_move_unfinished(self, from_date, to_date, unfinished):
        fd = get_date_data(from_date); td = get_date_data(to_date)
        for t in unfinished:
            t["completed"] = True; t["completed_at"] = datetime.now().isoformat()
            new_t = {**t, "id": uuid.uuid4().hex[:10], "completed": False,
                     "created_at": datetime.now().isoformat(), "order": len(td["todos"])}
            new_t.pop("completed_at", None); new_t.pop("_triggered", None); new_t.pop("snooze_until", None)
            td["todos"].append(new_t)
        set_date_data(from_date, fd); set_date_data(to_date, td)
        self._refresh(); self._toast(f"已迁移 {len(unfinished)} 项到今日")

    def _move_yesterday(self):
        yesterday = format_date(date.today() - timedelta(days=1))
        yd = get_date_data(yesterday)
        unfinished = [t for t in yd.get("todos", []) if not t.get("completed")]
        if not unfinished: self._toast("昨日没有未完成待办"); return
        self._do_move_unfinished(yesterday, today_str(), unfinished)

    # ── 设置面板 ──────────────────────────────────────────
    def _open_settings(self):
        dlg = Toplevel(self.root, bg=self._C("bg"), padx=16, pady=12)
        dlg.title("设置"); dlg.geometry("320x440"); dlg.transient(self.root); dlg.grab_set()
        Label(dlg, text="设置", bg=self._C("bg"), fg=self._C("text"), font=("",13,"bold")).pack(anchor="w", pady=(0,10))

        # 主题
        self._setting_row(dlg, "主题模式")
        theme_opts = ["system:跟随系统","light:浅色","dark:深色"]
        theme_var = StringVar()
        cur_theme = self.settings.get("theme","system")
        for opt in theme_opts:
            if opt.startswith(cur_theme + ":"): theme_var.set(opt); break
        ttk.Combobox(dlg, textvariable=theme_var, values=theme_opts, state="readonly", width=24).pack(anchor="w", fill="x")
        theme_var.trace("w", lambda *a: self._on_setting_change("theme", theme_var.get().split(":")[0]))
        # 置顶
        top_var = BooleanVar(value=self.settings.get("always_on_top", False))
        Checkbutton(dlg, text="窗口置顶", variable=top_var, bg=self._C("bg"), fg=self._C("text"),
                    command=lambda: self._on_setting_change("always_on_top", top_var.get(), apply_topmost=True)
                    ).pack(anchor="w", pady=2)
        # 紧凑模式
        compact_var = BooleanVar(value=self.settings.get("compact_mode", False))
        Checkbutton(dlg, text="紧凑模式（减小间距）", variable=compact_var, bg=self._C("bg"), fg=self._C("text"),
                    command=lambda: self._on_setting_change("compact_mode", compact_var.get(), rebuild=True)
                    ).pack(anchor="w", pady=2)
        # 透明度
        self._setting_row(dlg, "窗口透明度")
        op_var = IntVar(value=self.settings.get("opacity", 100))
        ttk.Scale(dlg, from_=30, to=100, variable=op_var, orient="horizontal",
                  command=lambda v: self._on_setting_change("opacity", int(float(v)), apply_opacity=True)
                  ).pack(fill="x")
        # 声音
        snd_var = BooleanVar(value=self.settings.get("sound_enabled", True))
        Checkbutton(dlg, text="提醒音效", variable=snd_var, bg=self._C("bg"), fg=self._C("text"),
                    command=lambda: self._on_setting_change("sound_enabled", snd_var.get())
                    ).pack(anchor="w", pady=2)
        # 开机自启
        auto_var = BooleanVar(value=get_auto_start())
        Checkbutton(dlg, text="开机自启动", variable=auto_var, bg=self._C("bg"), fg=self._C("text"),
                    command=lambda: (set_auto_start(auto_var.get()), self._on_setting_change("auto_start", auto_var.get()))
                    ).pack(anchor="w", pady=2)
        # 未完成处理
        self._setting_row(dlg, "未完成默认处理 (凌晨0点)")
        unf_opts = ["ask:每次询问","move:自动转移到今天","complete:自动标记完成","keep:保留在原日期"]
        unf_var = StringVar()
        cur_unf = self.settings.get("unfinished_handling","ask")
        for opt in unf_opts:
            if opt.startswith(cur_unf + ":"): unf_var.set(opt); break
        ttk.Combobox(dlg, textvariable=unf_var, values=unf_opts, state="readonly", width=24).pack(anchor="w", fill="x")
        unf_var.trace("w", lambda *a: self._on_setting_change("unfinished_handling", unf_var.get().split(":")[0]))
        # 清理数据
        self._setting_row(dlg, "数据管理")
        ttk.Button(dlg, text="删除 30 天前的历史数据", command=self._clean_old_data).pack(anchor="w", pady=2)
        # 关闭
        ttk.Button(dlg, text="关闭设置", command=dlg.destroy).pack(pady=(10,0))

    def _setting_row(self, dlg, text):
        Label(dlg, text=text, bg=self._C("bg"), fg=self._C("text_secondary"), font=("",8)).pack(anchor="w", pady=(6,2))

    def _on_setting_change(self, key, value, apply_topmost=False, apply_opacity=False, rebuild=False):
        self.settings[key] = value; save_settings(self.settings)
        if apply_topmost: self._apply_topmost()
        if apply_opacity: self._apply_opacity()
        if rebuild: self._rebuild_ui()

    def _clean_old_data(self):
        if not messagebox.askyesno("确认清理", "将删除 30 天前所有已完成的待办数据\n（有未完成待办的日期不会被删除）"):
            return
        all_data = load_all_data()
        cutoff = format_date(date.today() - timedelta(days=30))
        removed = 0
        for ds in list(all_data.keys()):
            if ds < cutoff:
                has_unfinished = any(not t.get("completed") for t in all_data[ds].get("todos",[]))
                if not has_unfinished:
                    del all_data[ds]; removed += 1
        save_all_data(all_data)
        self._toast(f"已清理 {removed} 天历史数据")

    # ── 数据导入导出 ──────────────────────────────────────
    def _export_data(self):
        fp = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON","*.json")],
                                           initialfile=f"日常待办备份_{today_str()}.json")
        if fp:
            save_json(fp, {"version":1,"exported_at":datetime.now().isoformat(),"data":load_all_data()})
            self._toast("数据已导出")

    def _import_data(self):
        fp = filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if fp:
            try:
                imported = load_json(fp)
                if "data" not in imported: raise ValueError("格式无效")
                current = load_all_data(); merged = 0
                for ds, dd in imported["data"].items():
                    if ds not in current: current[ds] = dd; merged += 1
                    else:
                        existing = {t["text"] for t in current[ds].get("todos",[])}
                        new_todos = [t for t in dd.get("todos",[]) if t["text"] not in existing]
                        if new_todos: current[ds]["todos"].extend(new_todos); merged += 1
                save_all_data(current); self._refresh()
                self._toast(f"已导入 {merged} 天数据")
            except Exception as e:
                messagebox.showerror("导入失败", f"文件格式不正确：{e}")

    # ── Toast 轻提示 ──────────────────────────────────────
    def _toast(self, msg):
        toast = Toplevel(self.root, bg=self._C("text"))
        toast.overrideredirect(True); toast.attributes("-topmost", True)
        Label(toast, text=msg, bg=self._C("text"), fg=self._C("bg"), font=("",9), padx=16, pady=6).pack()
        x = self.root.winfo_rootx() + self.root.winfo_width()//2
        y = self.root.winfo_rooty() + self.root.winfo_height() - 50
        toast.geometry(f"+{x-80}+{y}")
        toast.after(2000, toast.destroy)

# ═══════════════════════════════════════════════════════════════
# 八、工具函数
# ═══════════════════════════════════════════════════════════════
def _make_scrollable(root, container, bg):
    canvas = Canvas(container, bg=bg, highlightthickness=0, bd=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview, style="Vertical.TScrollbar")
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    def _on_mousewheel(event):
        canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    canvas.bind("<Configure>", lambda e: canvas.itemconfig("inner", width=e.width))
    return canvas

def _add_tooltip(widget, text):
    def show(event):
        if hasattr(widget, '_tip_win') and widget._tip_win: return
        x = event.x_root + 15; y = event.y_root - 10
        widget._tip_win = tw = Toplevel(widget); tw.overrideredirect(True)
        tw.attributes("-topmost", True)
        Label(tw, text=text, bg="#333", fg="#fff", font=("",8), padx=6, pady=2).pack()
        tw.geometry(f"+{x}+{y}")
    def hide(event):
        if hasattr(widget, '_tip_win') and widget._tip_win:
            widget._tip_win.destroy(); widget._tip_win = None
    widget.bind("<Enter>", show); widget.bind("<Leave>", hide)

# ═══════════════════════════════════════════════════════════════
# 九、入口
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # 支持 --topmost 参数（桌面快捷方式默认启用置顶）
    if "--topmost" in sys.argv:
        settings = load_settings()
        settings["always_on_top"] = True
        save_settings(settings)
    if not check_single_instance():
        sys.exit(0)
    try:
        app = TodoApp()
        app.run()
    finally:
        release_lock()
