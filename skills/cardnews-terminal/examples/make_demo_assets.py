"""예시 덱용 가상 앱 화면(before/after/dialog)을 assets/ 에 만든다.

실제 앱 스크린샷 대신 쓰는 중립적인 데모다. 실행: python3 make_demo_assets.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from cardnews import CHROME_CANDIDATES  # noqa: E402

W, H = 540, 1020

BASE = """
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css');
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 540px; height: 1020px; font-family: 'Pretendard Variable', sans-serif; background: var(--bg); color: var(--fg); }
.bar { height: 44px; padding: 0 24px; display: flex; justify-content: space-between; align-items: center; font-size: 15px; font-weight: 700; color: var(--sub); }
.wrap { padding: 28px 28px; display: flex; flex-direction: column; gap: 18px; }
.title { font-size: 34px; font-weight: 800; }
.hint { font-size: 17px; color: var(--sub); }
.card { background: var(--card); border-radius: 18px; padding: 20px 22px; display: flex; justify-content: space-between; align-items: center; font-size: 20px; font-weight: 600; }
.card small { display: block; font-size: 15px; color: var(--sub); font-weight: 500; margin-top: 4px; }
.btn { margin-top: 10px; background: var(--btn); color: var(--btnfg); border-radius: 14px; padding: 18px; text-align: center; font-size: 20px; font-weight: 700; }
.chk { width: 26px; height: 26px; border-radius: 8px; border: 2px solid var(--sub); }
.dim { position: absolute; inset: 0; background: rgba(0,0,0,.55); display: flex; align-items: center; justify-content: center; }
.dlg { width: 440px; background: var(--card); border-radius: 22px; padding: 28px; }
.dlg h3 { font-size: 24px; margin-bottom: 12px; }
.dlg p { font-size: 17px; color: var(--sub); line-height: 1.5; }
.dlg .act { display: flex; justify-content: flex-end; gap: 28px; margin-top: 22px; font-size: 18px; font-weight: 700; }
"""

LIGHT = ":root{--bg:#F7F8F9;--fg:#333;--sub:#AAAAAA;--card:#fff;--btn:#F2B8C6;--btnfg:#fff;}"
DARK = ":root{--bg:#141618;--fg:#EDEDED;--sub:#A9AEB4;--card:#22262A;--btn:#7FD4A0;--btnfg:#10261A;}"


def screen(theme, title, hint, button, extra=""):
    cards = "".join(f"<div class='card'><span>{t}<small>{s}</small></span><span class='chk'></span></div>"
                    for t, s in [("Write release notes", "Today 18:00"), ("Review pull request", "Tomorrow"),
                                 ("Book dentist", "Fri")])
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE}{theme}</style></head><body>"
            f"<div class='bar'><span>9:41</span><span>●●●</span></div>"
            f"<div class='wrap'><div class='title'>{title}</div><div class='hint'>{hint}</div>{cards}"
            f"<div class='btn'>{button}</div></div>{extra}</body></html>")


SCREENS = {
    "before": screen(LIGHT, "TODAY TASKS", "할 일을 확인하세요 ✨", "ADD TASK"),
    "after": screen(DARK, "오늘 할 일", "3개 남음", "할 일 추가"),
    "dialog": screen(DARK, "오늘 할 일", "3개 남음", "할 일 추가",
                     "<div class='dim'><div class='dlg'><h3>모두 지울까요?</h3>"
                     "<p>완료하지 않은 할 일 3개도 함께 지워져요.</p>"
                     "<div class='act'><span style='color:#A9AEB4'>취소</span><span style='color:#7FD4A0'>지우기</span></div></div></div>"),
}

if __name__ == "__main__":
    chrome = next((c for c in CHROME_CANDIDATES if c and os.path.exists(c)), None)
    if not chrome:
        raise SystemExit("Chrome을 찾지 못했다. CHROME 환경변수로 지정할 것.")
    out_dir = os.path.join(HERE, "assets")
    os.makedirs(out_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="cardnews-demo-")
    for name, html in SCREENS.items():
        src = os.path.join(tmp, f"{name}.html")
        with open(src, "w") as f:
            f.write(html)
        out = os.path.join(out_dir, f"{name}.png")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={W},{H}", "--virtual-time-budget=6000", f"--screenshot={out}", f"file://{src}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("made", out)
