"""
像素猫咪番茄钟 - 桌面番茄钟 + 任务管理 + 护眼提醒
玻璃态像素风格，屏幕右侧侧边栏，Windows 桌面小部件
"""

import os
import sys
import json
import subprocess
import threading
import time
import urllib.request
import urllib.error
from pathlib import Path

# ── 依赖检查 ──
try:
    import webview
except ImportError:
    print("=" * 50)
    print("  需要安装 pywebview")
    print("  请先双击运行 install.bat")
    print("=" * 50)
    input("按回车键退出...")
    sys.exit(1)

# ── 路径 ──
DIR = Path(__file__).parent.absolute()
HTML_FILE = DIR / "app.html"

if not HTML_FILE.exists():
    print(f"错误：找不到 {HTML_FILE}")
    input("按回车键退出...")
    sys.exit(1)

# ── 全局 ──
_win = None
_cat_proc = None
_cat_exited = False
_saved_x = 0
_saved_y = 0

# ── DeepSeek System Prompt ──
DEEPSEEK_SYSTEM_PROMPT = """你是一个任务规划助手。用户用中文描述今天要做的事情，你需要：

1. 提取所有任务，保持原文意思
2. 为每个任务评估优先级：
   - high: 有明确截止时间、用户说"急/赶紧/马上/必须/快点"、涉及他人等待
   - medium: 重要但不紧急的常规工作
   - low: 可延后的事项、整理类、锦上添花
3. 估算每个任务的预计耗时（分钟），默认一个任务 30-60 分钟
4. 按优先级从高到低排序

严格按以下 JSON 格式返回，不要加任何其他文字：
{
  "tasks": [
    {"text": "任务描述", "priority": "high", "estimatedMinutes": 45}
  ],
  "totalMinutes": 180,
  "suggestion": "给用户的一句简短建议或鼓励"
}"""


# ── JS 可调用的 API ──
class TomatoApi:
    def close_window(self):
        global _cat_proc
        try:
            if _cat_proc:
                _cat_proc.terminate()
                _cat_proc = None
            _win.destroy()
        except Exception:
            os._exit(0)

    def minimize_window(self):
        try:
            _win.minimize()
        except Exception:
            pass

    def toggle_on_top(self):
        try:
            _win.on_top = not _win.on_top
            return json.dumps({"on_top": _win.on_top})
        except Exception:
            return json.dumps({"on_top": False})

    def fold_window(self):
        """折叠：pywebview 缩到 1px + 透明猫子进程 + 后台线程监听"""
        global _win, _cat_proc, _cat_exited, _saved_x, _saved_y
        try:
            _cat_exited = False
            _saved_x, _saved_y = _win.x, _win.y
            _win.hide()  # 直接隐藏，不留任何痕迹

            cat_code = r'''
import sys as _s, tkinter as tk
w=tk.Tk();w.overrideredirect(True);w.attributes("-topmost",True)
w.attributes("-transparentcolor","#00FF00");w.configure(bg="#00FF00")
w.geometry("80x70+{x}+{y}")
c=tk.Canvas(w,bg="#00FF00",highlightthickness=0,borderwidth=0,width=80,height=70);c.pack()
S=5;D="#2d2535";CC="#f8f3ea";R="#e0554a";W="#ffffff"
p=lambda x,y,w,h,col:c.create_rectangle(x*S,y*S,(x+w)*S,(y+h)*S,fill=col,outline="")
p(2,0,3,3,D);p(3,1,2,1,R);p(11,0,3,3,D);p(11,1,2,1,R)
p(0,3,16,11,D);p(1,4,14,9,CC);p(2,3,12,1,CC)
p(4,5,4,3,W);p(5,6,2,2,D);p(10,5,4,3,W);p(11,6,2,2,D)
p(7,8,2,1,R);p(7,10,2,1,D)
p(2,8,1,1,D);p(1,9,1,1,D);p(13,8,1,1,D);p(14,9,1,1,D)
_start=[0,0];_armed=[0]
def _arm():_armed[0]=1
def _press(e):_start[0],_start[1]=e.x_root,e.y_root;_armed[0]=0;w.after(200,_arm)
def _drag(e):
 if not _armed[0]:return
 dx=e.x_root-_start[0];dy=e.y_root-_start[1]
 if abs(dx)>2 or abs(dy)>2:
  w.geometry(f"+{{w.winfo_x()+dx}}+{{w.winfo_y()+dy}}")
  _start[0],_start[1]=e.x_root,e.y_root
c.bind("<ButtonPress-1>",_press)
c.bind("<B1-Motion>",_drag)
c.bind("<Double-Button-1>",lambda e:[w.destroy(),_s.exit()])
w.mainloop()
'''.format(x=_saved_x, y=_saved_y)
            _cat_proc = subprocess.Popen(
                [sys.executable, "-c", cat_code],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )

            # 后台线程：独立监听猫进程退出
            def _watch():
                global _cat_proc, _cat_exited
                while _cat_proc and _cat_proc.poll() is None:
                    time.sleep(0.5)
                _cat_exited = True
            threading.Thread(target=_watch, daemon=True).start()
        except Exception:
            pass

    def unfold_window(self):
        """展开"""
        global _win, _cat_proc, _saved_x, _saved_y
        try:
            if _cat_proc:
                _cat_proc.terminate()
                _cat_proc = None
            _win.show()
            _win.resize(370, 750)
            _win.x, _win.y = _saved_x, _saved_y
            _win.on_top = True
        except Exception:
            pass

    def check_fold(self):
        """JS 轮询取标志位（主线程安全）"""
        global _cat_exited
        if _cat_exited:
            _cat_exited = False
            self.unfold_window()
            # 直接用 evaluate_js 注入 JS 去掉 CSS，绕开 bridge 返回值 Promise 问题
            try:
                _win.evaluate_js("""
                    MiniMode.folded = false;
                    var a = document.getElementById('app');
                    var p = document.getElementById('pinBtn');
                    if (a) a.classList.remove('folded');
                    if (p) p.classList.remove('pinned');
                    try { Cat.redraw(); } catch(e) {}
                    try { Timer.render(); } catch(e) {}
                """)
            except Exception:
                pass
            return 1
        return 0

    def call_deepseek(self, prompt, api_key):
        """调用 DeepSeek API 拆解任务计划"""
        if not api_key or not api_key.strip():
            return json.dumps({"error": "请先在设置中填写 DeepSeek API Key"})

        if not prompt or not prompt.strip():
            return json.dumps({"error": "请输入你今天要做的事情"})

        try:
            data = json.dumps({
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": DEEPSEEK_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }).encode("utf-8")

            req = urllib.request.Request(
                "https://api.deepseek.com/v1/chat/completions",
                data=data,
                headers={
                    "Authorization": f"Bearer {api_key.strip()}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                content = result["choices"][0]["message"]["content"]
                content = content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1]
                    if content.endswith("```"):
                        content = content[:-3]
                return content

        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            try:
                err_json = json.loads(err_body)
                msg = err_json.get("error", {}).get("message", str(e))
            except Exception:
                msg = f"HTTP {e.code}: {err_body[:200]}"
            return json.dumps({"error": f"API 错误: {msg}"})

        except urllib.error.URLError as e:
            return json.dumps({"error": f"网络错误: {str(e.reason)}"})

        except Exception as e:
            return json.dumps({"error": f"未知错误: {str(e)}"})


# ── 窗口位置（屏幕右下角）──
def get_position(w=370, h=750):
    try:
        import tkinter as tk
        root = tk.Tk(); root.withdraw()
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.destroy()
        return (sw - w - 10, sh - h - 55)
    except:
        return (50, 50)


# ── 启动 ──
def main():
    global _win
    x, y = get_position()
    api = TomatoApi()

    _win = webview.create_window(
        title="像素猫咪番茄钟",
        url=HTML_FILE.as_uri(),
        width=370,
        height=750,
        x=x,
        y=y,
        min_size=(1, 1),
        resizable=True,
        frameless=True,
        on_top=True,
        easy_drag=True,
        js_api=api,
    )

    webview.start(gui="edgechromium")


if __name__ == "__main__":
    main()
