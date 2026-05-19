# Python tkinter 桌面小工具开发 Skill 模板

> 基于「日常待办」完整开发流程提炼，适用于 Windows 平台轻量级桌面悬浮窗口类工具快速开发。
> 核心原则：**纯 Python 标准库、单文件交付、零依赖双击运行。**

---

## 一、项目骨架（最小可运行模板）

```python
# -*- coding: utf-8 -*-
import os, sys, json, time, threading, uuid, ctypes
from datetime import datetime, date, timedelta
from tkinter import Tk, Frame, Label, Button, Entry, Toplevel, Canvas
from tkinter import ttk

class MyApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("我的工具")
        self.root.geometry("360x540")
        self.root.minsize(300, 380)
        self.root.overrideredirect(True)          # 无边框 → 自定义标题栏
        self.root.configure(bg="#f0f2f5")
        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        # 标题栏（可拖拽）
        bar = Frame(self.root, bg="#f0f2f5", height=30, cursor="fleur")
        bar.pack(fill="x"); bar.pack_propagate(False)
        bar.bind("<Button-1>", self._start_move)
        bar.bind("<B1-Motion>", self._do_move)

    def _start_move(self, e): self._drag_x, self._drag_y = e.x, e.y
    def _do_move(self, e): self.root.geometry(f"+{e.x_root-self._drag_x}+{e.y_root-self._drag_y}")
    def _on_close(self): self.root.iconify()        # 关闭 → 最小化
    def run(self): self.root.mainloop()

if __name__ == "__main__":
    MyApp().run()
```

---

## 二、标准开发流程（6 步法）

### 第 1 步：数据模型设计

所有数据用 **JSON 文件** 持久化，结构直接映射 Python dict：

```python
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "数据.json")

def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f: return json.load(f)
    except: return default if default is not None else {}

def save_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
```

**按日期分类存储模板**（最常用模式）：

```python
# 数据结构: { "2026-05-18": { 当日数据 }, "2026-05-19": { 当日数据 } }
def get_date_data(date_str):
    all_data = load_json(DATA_FILE, {})
    if date_str not in all_data:
        all_data[date_str] = {"items": []}     # 默认空数据
        save_json(DATA_FILE, all_data)
    return all_data[date_str]

def set_date_data(date_str, day_data):
    all_data = load_json(DATA_FILE, {})
    all_data[date_str] = day_data
    save_json(DATA_FILE, all_data)
```

### 第 2 步：窗口骨架搭建

| 组件 | tkinter 实现 | 要点 |
|------|-------------|------|
| 无边框窗口 | `root.overrideredirect(True)` | 自带标题栏消失，需自己画 |
| 自定义标题栏 | `Frame(height=30, cursor="fleur")` | `fleur` 光标暗示可拖动 |
| 窗口拖动 | 绑定 `<Button-1>` + `<B1-Motion>` | 记录起始偏移，实时计算新坐标 |
| 关闭最小化 | `protocol("WM_DELETE_WINDOW", ...)` | `iconify()` 最小化，`destroy()` 真退出 |
| 窗口置顶 | `root.attributes("-topmost", True)` | 一键切换 |
| 透明度 | `root.attributes("-alpha", 0.3~1.0)` | 滑块实时调节 |
| 最小尺寸 | `root.minsize(280, 350)` | 防止布局压扁 |

### 第 3 步：界面布局

**布局铁律**：
- `Frame` 做容器，`pack(fill="x"/"both", expand=True)` 做响应式
- 标题栏 → 内容区(expand) → 底部栏 垂直三段式
- 按钮统一工厂函数创建，集中管理样式

```python
def _C(self, key):       # 主题颜色字典，light/dark 两套
def _make_btn(self, ...) # 按钮工厂，统一 hover/click/样式
def _bind_hover(self, w, bg, hbg, fg)  # 悬停变色
```

**深浅主题模板**：

```python
THEMES = {
    "light": {"bg":"#f0f2f5","text":"#2c3e50","accent":"#4a90d9","card":"#ffffff",...},
    "dark":  {"bg":"#1a1d23","text":"#e0e4ea","accent":"#5c9ce6","card":"#252830",...},
}
```

系统主题跟随：读注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize\AppsUseLightTheme`

### 第 4 步：业务逻辑

**待办/列表类核心操作模板**：

```python
def _add(self):     # 新建项 → 生成 UUID → append → save → refresh
def _toggle(self):  # 切换状态 → 改字段 → save → refresh
def _edit(self):    # 弹 Toplevel 编辑框 → 改字段 → save → refresh
def _delete(self):  # filter 移除 → save → refresh
def _clear(self):   # 批量 filter → save → refresh
def _refresh(self): # 全量重绘列表（先 destroy 子控件，再 rebuild）
```

**列表渲染性能**：超过 50 条时用 Canvas + 内部 Frame 实现滚动，避免用 Listbox（样式不可控）。

### 第 5 步：后台任务

```python
# 定时检查模板（30 秒间隔）
def _loop(self):
    while self._running:
        try: self.root.after(0, self._check)   # 切回主线程
        except: pass
        time.sleep(30)

threading.Thread(target=self._loop, daemon=True).start()
```

### 第 6 步：桌面通知

```python
# 系统弹窗（另开线程不阻塞主界面）
def notify(title, text):
    threading.Thread(
        target=lambda: ctypes.windll.user32.MessageBoxW(0, text, title, 0x40),
        daemon=True
    ).start()

# 提示音
ctypes.windll.user32.MessageBeep(0)

# 任务栏闪烁
# (见"窗口操作封装"章节)
```

---

## 三、通用写法速查

### 3.1 窗口拖动封装

```python
def _start_move(self, event):
    self._drag_x, self._drag_y = event.x, event.y

def _do_move(self, event):
    self.root.geometry(f"+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}")
```

### 3.2 窗口置顶切换

```python
def toggle_topmost(self):
    self._topmost = not self._topmost
    self.root.attributes("-topmost", self._topmost)
```

### 3.3 最小化到任务栏（无边框窗口）

```python
def _on_close(self):
    self.root.iconify()          # 最小化，不退出

def _quit(self):
    self.root.destroy()          # 真退出
```

### 3.4 单实例检测（锁文件 + PID 验证）

```python
LOCK_FILE = os.path.join(APP_DIR, ".app.lock")

def check_single_instance():
    if os.path.exists(LOCK_FILE):
        with open(LOCK_FILE, "r") as f: pid = int(f.read())
        # 验证进程存活
        handle = ctypes.windll.kernel32.OpenProcess(0x0400, False, pid)
        if handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            # 恢复已有窗口
            def cb(hwnd, _):
                buf = ctypes.create_unicode_buffer(256)
                ctypes.windll.user32.GetWindowTextW(hwnd, buf, 255)
                if "我的工具" in buf.value:
                    ctypes.windll.user32.ShowWindow(hwnd, 9)
                    ctypes.windll.user32.SetForegroundWindow(hwnd)
                    return False
                return True
            WEP = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            ctypes.windll.user32.EnumWindows(WEP(cb), 0)
            return False
    with open(LOCK_FILE, "w") as f: f.write(str(os.getpid()))
    return True

def release_lock():
    try: os.remove(LOCK_FILE)
    except: pass
```

### 3.5 系统弹窗提醒通用范式

```python
import threading, ctypes

def win_message_box(title, text):
    """非阻塞系统弹窗"""
    threading.Thread(
        target=lambda: ctypes.windll.user32.MessageBoxW(0, text, title, 0x40),
        daemon=True
    ).start()

def win_beep():
    """系统提示音"""
    ctypes.windll.user32.MessageBeep(0)

def win_flash(hwnd):
    """任务栏闪烁"""
    class FLASHWINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("hwnd", ctypes.c_void_p),
                     ("dwFlags", ctypes.c_uint), ("uCount", ctypes.c_uint),
                     ("dwTimeout", ctypes.c_uint)]
    fw = FLASHWINFO(ctypes.sizeof(FLASHWINFO), hwnd, 2|12, 3, 0)
    ctypes.windll.user32.FlashWindowEx(ctypes.byref(fw))
```

### 3.6 后台定时监听模板

```python
class MyApp:
    def __init__(self):
        self._running = True
        threading.Thread(target=self._bg_loop, daemon=True).start()

    def _bg_loop(self):
        while self._running:
            try: self.root.after(0, self._check_triggers)
            except: pass
            time.sleep(30)   # 每 30 秒检查一次

    def _check_triggers(self):
        now = datetime.now()
        # 检查所有定时任务，对比当前时间
        for item in self._all_items():
            if item["time"] == now.strftime("%H:%M"):
                win_message_box("提醒", item["text"])
                win_beep()
```

### 3.7 按钮工厂（统一样式管理）

```python
def _make_btn(self, parent, text, cmd, accent=False):
    bg = self._C("accent") if accent else self._C("bg")
    fg = "#fff" if accent else self._C("text")
    b = Button(parent, text=text, bg=bg, fg=fg, font=("",10),
               relief="flat", cursor="hand2", bd=0, padx=6, command=cmd)
    b.pack(side="left", padx=1)
    # 悬停变色
    hbg = self._C("accent_light") if accent else self._C("hover_bg")
    b.bind("<Enter>", lambda e: b.configure(bg=hbg))
    b.bind("<Leave>", lambda e: b.configure(bg=bg))
    return b
```

### 3.8 Toplevel 弹窗模板

```python
def _open_dialog(self):
    dlg = Toplevel(self.root, bg=self._C("bg"), padx=16, pady=12)
    dlg.title("标题"); dlg.geometry("300x200")
    dlg.transient(self.root)      # 置父窗口
    dlg.grab_set()                # 模态
    dlg.resizable(False, False)   # 不可缩放
    # ... 添加控件 ...
    ttk.Button(dlg, text="关闭", command=dlg.destroy).pack()
```

---

## 四、日历/日期相关通用函数

```python
def today_str():     return date.today().isoformat()           # "2026-05-18"
def format_date(dt): return dt.isoformat()
def parse_date(s):   return date.fromisoformat(s)

WEEKDAY_NAMES = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"]
def weekday_name(dt): return WEEKDAY_NAMES[dt.weekday()]

# 日期导航
def next_day(ds): return format_date(parse_date(ds) + timedelta(days=1))
def prev_day(ds): return format_date(parse_date(ds) - timedelta(days=1))
```

---

## 五、踩坑清单

| # | 坑 | 原因 | 解决 |
|---|-----|------|------|
| 1 | **路径含空格导致启动失败** | Windows 命令行按空格分割参数 | 快捷方式用 `cmd /c start "" "python" "script"` 间接启动；Python 内部用 `os.path.join` |
| 2 | **`overrideredirect(True)` 窗口不显示在任务栏** | 无边框=无任务栏条目 | 用 `iconify()` 最小化；`deiconify()` 恢复 |
| 3 | **按钮点击反馈字体永久缩小** | `ButtonRelease` 用 `cget("font")` 取回已缩小的字号再设置 | 按下时保存原始字体到 `widget._orig_font`，松开时从它恢复 |
| 4 | **`_make_ttl_btn` 没有 `return`** | 忘记返回按钮引用 | 所有控件工厂函数末尾加 `return b` |
| 5 | **Combobox 值 `"none:不重复"` 与存储值 `"none"` 不匹配** | 下拉显示用 `key:label` 格式，存盘只存 key | 回显时遍历 options，用 `startswith(key+":")` 匹配完整值 |
| 6 | **`add="+"` 事件绑定与 Button `command` 冲突** | 担心事件覆盖 | tkinter 的 `command` 走类级绑定，实例级 `add="+"` 不影响 |
| 7 | **字体 `font=("",15)` 的 `cget` 返回 `"{ } 15"` 之类字符串** | tkinter 内部表示非标准 | 安全提取：`split()` 后逐个 `try int(p)` |
| 8 | **Emoji 字符在 GBK 控制台报 `UnicodeEncodeError`** | Windows cmd 默认 GBK | 用 `pythonw.exe` 启动（无控制台）；日志输出用 `encoding="utf-8"` |
| 9 | **`pythonw.exe` 启动控制台不报错** | 标准错误无处输出 | 调试阶段用 `python.exe`；发布阶段切 `pythonw.exe` |
| 10 | **右键菜单 `Menu.post()` 坐标** | 需要用屏幕绝对坐标 | 用 `event.x_root, event.y_root` |

---

## 六、环境适配与零基础运行

### 6.1 Windows 10/11 通用

```python
# 系统主题检测（免第三方库）
import winreg
key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
is_light = bool(val)
```

### 6.2 开机自启（Startup 文件夹 .lnk）

```python
STARTUP = os.path.join(os.path.expandvars(
    r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"), "我的工具.lnk")

def set_auto_start(enable):
    if enable:
        # 写 VBS 创建快捷方式（免 pywin32）
        vbs = f'''
Set ws = CreateObject("WScript.Shell")
Set sc = ws.CreateShortcut("{STARTUP}")
sc.TargetPath = "{sys.executable}"
sc.Arguments = "{os.path.abspath(__file__)} --topmost"
sc.WorkingDirectory = "{APP_DIR}"
sc.Save()'''
        with open("_tmp.vbs", "w") as f: f.write(vbs)
        os.system('cscript //nologo "_tmp.vbs"')
        os.remove("_tmp.vbs")
    else:
        try: os.remove(STARTUP)
        except: pass
```

### 6.3 用户零基础运行步骤

1. 确认电脑已装 Python 3.10+（安装时勾选 "Add Python to PATH"）
2. 双击 `.py` 文件 → 自动运行
3. 或右键 `.py` → `Open with` → `Python`
4. 可选：创建桌面快捷方式（`pythonw.exe` 路径 + 脚本路径）

---

## 七、完整项目文件结构

```
我的工具/
├── 我的工具.py          ← 唯一必需文件，双击运行
├── 数据.json            ← 自动生成（本地数据）
├── 设置.json            ← 自动生成（用户设置）
└── Skill_开发模板.md    ← 本 Skill 文档
```

---

## 八、复用检查清单

开发新桌面工具时按此清单逐项勾选：

- [ ] `overrideredirect(True)` 无边框窗口
- [ ] 自定义标题栏 + 拖动绑定
- [ ] `protocol("WM_DELETE_WINDOW")` 关闭行为
- [ ] JSON 文件持久化（`load_json` / `save_json`）
- [ ] 单实例检测（锁文件 + PID 验证）
- [ ] 窗口置顶切换 `attributes("-topmost")`
- [ ] 透明度调节 `attributes("-alpha")`
- [ ] 深浅主题字典 + 系统跟随
- [ ] 按钮工厂函数统一管理样式
- [ ] Toplevel 弹窗模板（`transient` + `grab_set`）
- [ ] 后台线程 `daemon=True` + `root.after(0, ...)`
- [ ] 系统弹窗 `MessageBoxW`（非阻塞线程）
- [ ] 提示音 `MessageBeep`
- [ ] 任务栏闪烁 `FlashWindowEx`
- [ ] 开机自启（Startup 文件夹 .lnk）
- [ ] 桌面快捷方式（`cmd /c start pythonw.exe script --topmost`）
- [ ] 日期分类数据模型 `{ "YYYY-MM-DD": {...} }`
- [ ] `pythonw.exe` 发布（无控制台黑窗）
- [ ] Emoji/特殊字符仅在 UI 中使用（不在 print 输出）
