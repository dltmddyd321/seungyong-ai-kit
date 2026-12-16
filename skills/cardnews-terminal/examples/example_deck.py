"""예시 덱: 가상의 할 일 앱으로 모든 부품을 한 번씩 쓴다. 숫자와 내용은 예시용이다.

실행: python3 example_deck.py [출력폴더] [장 번호 ...]
화면 이미지는 assets/ (make_demo_assets.py 로 다시 만들 수 있다).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from cardnews import Deck  # noqa: E402

d = Deck(topic="example deck", assets_dir=os.path.join(HERE, "assets"))

d.cover("review todo-app",
        d.pair("before", "after", 380, "[before] 12/24", "[after] 18/24"),
        "AI가 짠 앱의<br><span class='acc'>디자인 진단</span> 결과")

d.add("result",
      "<h1><span class='mono'>12 → <span class='acc'>18</span></span><span class='mono' style='color:var(--muted)'> /24</span></h1>"
      + d.score_table([("쓰는 흐름", 2, 3), ("빈 화면·오류 처리", 1, 3), ("접근성 (대비·글씨·터치)", 2, 3),
                       ("이 앱만의 느낌", 2, 2)]),
      "'이 앱만의 느낌'은 그대로 2점")

d.add("critical 1",
      "<h1>버튼 한 번에<br><span class='acc'>사라지는 할 일</span></h1>"
      "<div style='display:flex;gap:36px;align-items:center'>" + d.shot("dialog", 360)
      + d.diff(["확인 없이 전부 삭제"], ["지우기 전에 확인", "남은 개수 안내"], "flex:1;font-size:32px") + "</div>",
      "사용자 데이터를 날리는 삭제 버튼이 문제")

d.add("a11y",
      "<h1>흐릿한 <span class='acc'>글자</span></h1>"
      "<p class='sub'>읽기 기준 대비 4.5:1<br>연분홍 버튼 흰 글자는 기준 미달</p>"
      + d.pair("before", "after", 270, "[before] 1.7:1", "[after] 9.0:1")
      + d.diff(["<code>button = #F2B8C6</code>"], ["<code>button = #7FD4A0</code>"]),
      "미감이 없어도 맞출 수 있는 숫자")

d.add("ask first",
      "<h1>취향 문제는<br><span class='acc'>고치기 전에 질문</span></h1>"
      + d.questions([("버튼 색 변경?", "y"), ("다크 테마 추가?", "y"), ("영어 제목 유지?", "n")])
      + "<p class='sub'>브랜드 색, 말투, 문구처럼 정답 없는 영역은 사람 몫</p>",
      "답만 달면 끝")

d.add("limits",
      "<h1>써 보고 나서 본<br><span class='acc'>한계</span></h1>"
      + d.warns([("성능 측정은 범위 밖", "리포트엔 \"Not profiled\" 표기"),
                 ("새 디자인 생성은 범위 밖", "고장 난 곳 위주의 수정")]),
      "결정은 사람 몫")

d.add("try it",
      "<h1>AI로 만든 앱<br><span class='acc'>진단해 보기</span></h1>"
      + d.terminal([("$", "npx unslop-anything"), ("#", "<code>✓ installed</code>"),
                    "<div class='c' style='margin-top:14px'># 이후 에이전트에게</div>",
                    ("$", "/unslop-anything review my app")])
      + "<p class='sub'>나온 점수는 댓글로 공유</p>",
      "같이 점수 올려 보기")

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    only = {int(x) for x in sys.argv[2:]} or None
    d.render(out, prefix="example", only=only)
