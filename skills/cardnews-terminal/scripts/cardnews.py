"""미니멀 터미널 스타일 인스타그램 카드뉴스(1080x1350) 렌더러.

덱 스크립트에서 import 해서 쓴다. 예시는 ../examples/example_deck.py.
Chrome(headless)으로 HTML을 PNG로 찍는다. 글꼴은 CDN(Pretendard, JetBrains Mono)에서 받으므로 인터넷이 필요하다.
"""
import html
import os
import shutil
import subprocess
import tempfile

WIDTH, HEIGHT = 1080, 1350

CHROME_CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]

CSS = """
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css');
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&display=block');
:root { --bg:#0E1116; --text:#E6EDF3; --soft:#C9D1D9; --muted:#7D8590; --line:#30363D; --acc:#3FB950; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 1350px; background: var(--bg); }
body { font-family: 'Pretendard Variable', Pretendard, sans-serif; color: var(--text); word-break: keep-all; }
.mono { font-family: 'JetBrains Mono', monospace; }
.slide { width: 1080px; height: 1350px; padding: 72px 76px 80px; display: flex; flex-direction: column; gap: 32px; }
.head { display: flex; justify-content: space-between; font-family: 'JetBrains Mono', monospace; font-size: 28px; font-weight: 700; color: var(--muted); padding-bottom: 22px; border-bottom: 2px solid var(--line); }
.head .p { color: var(--acc); }
.main { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 40px; }
h1 { font-size: 76px; font-weight: 800; letter-spacing: -0.035em; line-height: 1.22; }
.acc { color: var(--acc); }
.sub { font-size: 38px; font-weight: 500; line-height: 1.65; color: var(--soft); letter-spacing: -0.02em; }
.code { border: 2px solid var(--line); border-radius: 14px; padding: 28px 34px; font-size: 34px; line-height: 1.7; font-weight: 600; }
.code .c { color: var(--muted); }
.code code { font-family: 'JetBrains Mono', monospace; font-size: 32px; font-weight: 700; }
.code .p { font-family: 'JetBrains Mono', monospace; color: var(--acc); font-weight: 800; margin-right: 14px; }
.add, .del { display: flex; gap: 16px; }
.add::before, .del::before { font-family: 'JetBrains Mono', monospace; font-weight: 800; flex: none; }
.add { color: var(--acc); } .add::before { content: '+'; }
.del { color: var(--muted); } .del::before { content: '-'; }
.del span { text-decoration: line-through; text-decoration-thickness: 2px; }
.qa { display: flex; justify-content: space-between; gap: 24px; }
.qa .q::before { content: '? '; color: var(--acc); font-family: 'JetBrains Mono', monospace; font-weight: 800; }
.qa .a { font-family: 'JetBrains Mono', 'Pretendard Variable', monospace; font-weight: 700; white-space: nowrap; }
.warn { margin: 4px 0 16px; }
.warn b { font-family: 'JetBrains Mono', monospace; color: var(--acc); font-weight: 800; margin-right: 16px; }
.warn .d { display: block; color: var(--muted); padding-left: 98px; }
.foot { font-size: 40px; font-weight: 700; letter-spacing: -0.02em; padding-top: 26px; border-top: 2px solid var(--line); }
.foot::before { content: '> '; color: var(--acc); font-family: 'JetBrains Mono', monospace; font-weight: 800; }
.shot { display: block; border-radius: 22px; overflow: hidden; border: 2px solid var(--line); }
.shot img { display: block; width: 100%; }
.shot.ph { aspect-ratio: 9 / 17; display: flex; align-items: center; justify-content: center; color: var(--muted);
  font-family: 'JetBrains Mono', monospace; font-size: 24px; text-align: center; padding: 20px; border-style: dashed; }
.pair { display: flex; gap: 40px; justify-content: center; align-items: flex-end; }
.pair .cell { display: flex; flex-direction: column; gap: 14px; }
.tag { font-family: 'JetBrains Mono', monospace; font-size: 28px; font-weight: 700; color: var(--muted); }
.tag.on { color: var(--acc); }
table { width: 100%; border-collapse: collapse; }
td { padding: 16px 0; font-size: 36px; font-weight: 600; border-bottom: 2px solid var(--line); letter-spacing: -0.02em; }
td.n { text-align: right; font-family: 'JetBrains Mono', monospace; font-weight: 700; white-space: nowrap; color: var(--muted); width: 220px; }
td.n b { color: var(--acc); font-weight: 800; }
"""


class Deck:
    """topic: 모든 장 머리글 오른쪽에 들어갈 카드뉴스 주제. assets_dir: 스크린샷 PNG 폴더."""

    def __init__(self, topic, assets_dir="."):
        self.topic = topic
        self.assets_dir = os.path.abspath(assets_dir)
        self.slides = []

    # --- 조각 ---
    def shot(self, name, width):
        path = os.path.join(self.assets_dir, f"{name}.png")
        if not os.path.exists(path):
            return f"<span class='shot ph' style='width:{width}px'>IMAGE<br>{html.escape(name)}.png</span>"
        return f"<span class='shot' style='width:{width}px'><img src='file://{path}'></span>"

    def head(self, path):
        return (f"<div class='head'><span><span class='p'>$</span> {path}</span>"
                f"<span>{html.escape(self.topic)}</span></div>")

    def pair(self, before, after, width, btag="[before]", atag="[after]"):
        return (f"<div class='pair'><div class='cell'><span class='tag'>{btag}</span>{self.shot(before, width)}</div>"
                f"<div class='cell'><span class='tag on'>{atag}</span>{self.shot(after, width)}</div></div>")

    @staticmethod
    def diff(dels, adds, style=""):
        lines = "".join(f"<div class='del'><span>{d}</span></div>" for d in dels)
        lines += "".join(f"<div class='add'><span>{a}</span></div>" for a in adds)
        return f"<div class='code' style='{style}'>{lines}</div>"

    @staticmethod
    def terminal(lines, style=""):
        """lines: ('$', '명령') 는 프롬프트 줄, ('#', '설명') 은 회색 줄, 문자열은 그대로."""
        out = []
        for ln in lines:
            if isinstance(ln, tuple) and ln[0] == "$":
                out.append(f"<div><span class='p'>$</span><code>{ln[1]}</code></div>")
            elif isinstance(ln, tuple) and ln[0] == "#":
                out.append(f"<div class='c'>{ln[1]}</div>")
            else:
                out.append(f"<div>{ln}</div>")
        return f"<div class='code' style='{style}'>{''.join(out)}</div>"

    @staticmethod
    def questions(pairs):
        rows = "".join(f"<div class='qa'><span class='q'>{q}</span><span class='a'>{a}</span></div>" for q, a in pairs)
        return f"<div class='code'>{rows}</div>"

    @staticmethod
    def warns(items):
        rows = "".join(f"<div class='warn'><b>WARN</b>{t}<span class='d'>{d}</span></div>" for t, d in items)
        return f"<div class='code'>{rows}</div>"

    @staticmethod
    def score_table(rows):
        """rows: (항목, 전, 후). 오른 점수만 초록."""
        trs = []
        for label, before, after in rows:
            a = f"<b>{after}</b>" if str(after) != str(before) else f"{after}"
            trs.append(f"<tr><td>{label}</td><td class='n'>{before} → {a}</td></tr>")
        return f"<table>{''.join(trs)}</table>"

    # --- 장 ---
    def add(self, path, main, foot=None, main_style=""):
        foot_html = f"<p class='foot'>{foot}</p>" if foot else ""
        self.slides.append(
            f"<div class='slide'>{self.head(path)}<div class='main' style='{main_style}'>{main}</div>{foot_html}</div>")

    def cover(self, path, visual, title):
        self.slides.append(
            f"<div class='slide'>{self.head(path)}<div class='main' style='gap:44px'>{visual}"
            f"<h1 style='font-size:96px;line-height:1.15'>{title}</h1></div></div>")

    # --- 출력 ---
    def render(self, out_dir, prefix="card", only=None):
        chrome = next((c for c in CHROME_CANDIDATES if c and os.path.exists(c)), None)
        if not chrome:
            raise SystemExit("Chrome을 찾지 못했다. CHROME 환경변수로 실행 파일 경로를 지정할 것.")
        if len(self.slides) > 20:
            raise SystemExit(f"인스타 캐러셀은 최대 20장이다. 지금 {len(self.slides)}장.")
        out_dir = os.path.abspath(out_dir)
        os.makedirs(out_dir, exist_ok=True)
        build = tempfile.mkdtemp(prefix="cardnews-")
        for i, body in enumerate(self.slides, 1):
            if only and i not in only:
                continue
            page = f"<!doctype html><html lang='ko'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"
            src = os.path.join(build, f"{prefix}-{i:02d}.html")
            with open(src, "w") as f:
                f.write(page)
            out = os.path.join(out_dir, f"{prefix}-{i:02d}.png")
            cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--window-size={WIDTH},{HEIGHT}",
                   "--virtual-time-budget=8000", f"--screenshot={out}", f"file://{src}"]
            # headless Chrome이 다른 Chrome 실행과 겹치면 가끔 실패한다. 두 번까지 다시 시도한다.
            for attempt in range(3):
                result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if result.returncode == 0:
                    break
                if attempt == 2:
                    raise SystemExit(f"{i}장 렌더링 실패 (Chrome 종료 코드 {result.returncode}).")
            print("rendered", out, flush=True)
        shutil.rmtree(build, ignore_errors=True)
