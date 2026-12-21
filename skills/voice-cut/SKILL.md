---
name: voice-cut
description: 사용자가 직접 녹음한 한국어 음성·영상에서 "어", "음" 같은 군말, 더듬은 반복, 다시 말한 문장, 긴 침묵을 잘라 깔끔한 내레이션으로 만든다. 자막(SRT)도 함께 만든다. "녹음 다듬어줘", "더듬은 거 잘라줘", "군말 빼줘", "내레이션 정리해줘", "릴스 음성 편집" 같은 요청 시 사용. AI 목소리(TTS)로 바꾸는 작업이 아니다.
---

# voice-cut

진짜 목소리는 그대로 두고 필요 없는 구간만 잘라낸다. Whisper(mlx, 로컬)로 단어별 시간을 잡고 ffmpeg로 자른다. 녹음은 외부로 나가지 않는다.

## 준비 (맥마다 한 번)

```bash
python3 -m venv ~/.local/share/voice-cut/venv
~/.local/share/voice-cut/venv/bin/pip install mlx-whisper
brew install ffmpeg   # 없을 때만
```

첫 받아쓰기 때 모델(whisper-large-v3-turbo, 약 1.6GB)을 내려받는다. Apple Silicon 전용이다.

## 순서

```bash
PY=~/.local/share/voice-cut/venv/bin/python
S=~/.claude/skills/voice-cut/scripts/voicecut.py
$PY $S transcribe 녹음.m4a              # -> 녹음.words.json
$PY $S plan 녹음.words.json             # -> 녹음.cuts.json, 검토용 문장 출력
$PY $S render 녹음.m4a 녹음.cuts.json -o 녹음.clean.wav   # 영상이면 -o x.mp4
```

입력은 ffmpeg가 읽는 모든 형식(m4a, mp3, wav, mov, mp4)이다. 출력 확장자가 mp4/mov이고 입력에 화면이 있으면 화면도 같이 자른다. 같은 이름의 `.srt` 자막이 함께 나온다.

## 검토 단계가 핵심이다

`plan`은 확실한 것만 자동으로 자른다.
- 늘 군말: 어, 음, 에, 흠 등
- 뒤에 쉼표나 쉼이 있을 때만 군말: 그, 저, 뭐, 아, 이제, 약간, 막
- 같은 단어 반복("이건, 이건")과 첫 글자 더듬기("그, 그러니까")

출력된 검토 문장(`번호:단어`, 잘린 단어는 `[[ ]]`)을 읽고 다음을 직접 판단해 `cuts.json`의 `drop` 번호 목록을 고친다.
- **다시 말한 문장**: 같은 내용을 두 번 이상 말했으면 마지막 시도만 남기고 앞의 시도를 전부 뺀다. 사용자가 녹음하다 "다시", "아니" 하고 고쳐 말하는 경우가 가장 흔하다.
- **말을 바꾼 시작**: "이건 저… 아니 이건"처럼 시작했다 접은 부분.
- **잘못 자른 것 되살리기**: "그 사람"의 "그"처럼 실제 말인데 쉼 때문에 군말로 잡힌 것은 `drop`에서 뺀다.
- 문장 사이 쉼이 너무 빠듯하거나 길면 `max_pause`(초, 기본 0.25)를 바꾼다.

고친 뒤 `render`를 다시 돌린다. 결과를 다시 `transcribe`해 보면 잘린 말이나 남은 군말을 글로 확인할 수 있다. 사용자에게는 원래 길이 → 결과 길이, 무엇을 뺐는지를 알려 준다.

## 한계

- Whisper가 받아 적지 못한 군말은 단어 사이의 빈 구간이 된다. 이 구간은 `max_pause`보다 길면 잘리므로 대부분 같이 사라지지만, 짧은 "어"가 단어에 붙어 남을 수 있다.
- 단어 시간은 ±0.1초 정도 오차가 있다. 말끝이 잘려 들리면 해당 구간 앞뒤 단어를 `drop`에서 빼 보거나 `max_pause`를 늘린다.
