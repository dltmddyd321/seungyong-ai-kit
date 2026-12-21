#!/usr/bin/env python3
"""Cut fillers, stutters and long pauses out of a Korean voice recording.

  voicecut.py transcribe IN          -> IN.words.json  (word timestamps)
  voicecut.py plan IN.words.json     -> IN.cuts.json + review printed to stdout
  voicecut.py render IN IN.cuts.json -o OUT   (audio or video, plus OUT.srt)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

MODEL = "mlx-community/whisper-large-v3-turbo"
# Seeding the prompt with fillers makes Whisper write them down instead of tidying them away.
PROMPT = "음, 어, 그, 그러니까 이건, 이건 말이죠."
ALWAYS_FILLER = {"어", "음", "으음", "음음", "어어", "에", "엄", "흠", "으", "아아"}
# Real words that are fillers only when followed by a comma or a pause ("그, 그러니까" vs "그 사람").
MAYBE_FILLER = {"그", "저", "뭐", "아", "이제", "약간", "막"}
HESITATION_GAP = 0.3
PAD = 0.06
FADE = 0.012
SUB_MAX_CHARS = 16


def norm(word: str) -> str:
    return re.sub(r"[^\w]", "", word)


def has_pause_after(words, i) -> bool:
    if re.search(r"[,.?!…]$", words[i]["word"].strip()):
        return True
    return i + 1 < len(words) and words[i + 1]["start"] - words[i]["end"] > HESITATION_GAP


def transcribe(src: Path) -> Path:
    import mlx_whisper

    result = mlx_whisper.transcribe(
        str(src), path_or_hf_repo=MODEL, language="ko", word_timestamps=True,
        initial_prompt=PROMPT, condition_on_previous_text=False,
    )
    words = [
        {"start": round(w["start"], 3), "end": round(w["end"], 3), "word": w["word"].strip()}
        for seg in result["segments"] for w in seg.get("words", [])
    ]
    out = src.with_name(src.stem + ".words.json")
    out.write_text(json.dumps(words, ensure_ascii=False, indent=1))
    print(f"{len(words)} words -> {out}")
    return out


def auto_drops(words) -> dict:
    drops = {}
    for i, w in enumerate(words):
        text = norm(w["word"])
        nxt = norm(words[i + 1]["word"]) if i + 1 < len(words) else ""
        if text in ALWAYS_FILLER:
            drops[i] = "filler"
        elif text in MAYBE_FILLER and has_pause_after(words, i):
            drops[i] = "filler"
        elif text and text == nxt:
            drops[i] = "repeat"
        elif text and nxt.startswith(text) and len(text) < len(nxt) and has_pause_after(words, i):
            drops[i] = "stutter"
    return drops


def plan(words_path: Path, max_pause: float) -> Path:
    words = json.loads(words_path.read_text())
    drops = auto_drops(words)
    out = words_path.with_name(words_path.name.replace(".words.json", ".cuts.json"))
    out.write_text(json.dumps({"drop": sorted(drops), "max_pause": max_pause}, indent=1))
    print(f"cuts -> {out}\n")
    print(review(words, set(drops)))
    return out


def review(words, drops) -> str:
    """One line per sentence; dropped words in [[ ]], index before every word."""
    lines, line = [], []
    for i, w in enumerate(words):
        token = f"{i}:[[{w['word']}]]" if i in drops else f"{i}:{w['word']}"
        line.append(token)
        if re.search(r"[.?!]$", w["word"]):
            lines.append(" ".join(line))
            line = []
    if line:
        lines.append(" ".join(line))
    return "\n".join(lines)


def segments(words, drops, max_pause: float, duration: float):
    """Time ranges to keep: runs of kept words, split at dropped words and long pauses."""
    segs = []
    for i, w in enumerate(words):
        if i in drops:
            continue
        prev_end = words[i - 1]["end"] if i > 0 else 0.0
        joins = segs and segs[-1]["last"] == i - 1 and w["start"] - prev_end <= max_pause
        if joins:
            segs[-1]["end"], segs[-1]["last"] = w["end"], i
            continue
        floor = prev_end if i > 0 and (i - 1) in drops else 0.0
        segs.append({"start": max(w["start"] - PAD, floor), "end": w["end"], "last": i, "first": i})
    ranges = []
    for seg in segs:
        nxt = seg["last"] + 1
        # Stop before the next word's lead-in so no audio is played twice or a dropped word leaks in.
        limit = words[nxt]["start"] - PAD if nxt < len(words) else duration
        tail = min(seg["end"] + max_pause, limit, duration)
        ranges.append((round(seg["start"], 3), round(max(tail, seg["end"]), 3), seg["first"], seg["last"]))
    return ranges


def probe(src: Path):
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", str(src)],
        capture_output=True, text=True, check=True).stdout)
    has_video = any(s["codec_type"] == "video" for s in info.get("streams", []))
    return float(info["format"]["duration"]), has_video


def render(src: Path, cuts_path: Path, dst: Path) -> None:
    words = json.loads(cuts_path.with_name(cuts_path.name.replace(".cuts.json", ".words.json")).read_text())
    cuts = json.loads(cuts_path.read_text())
    drops = set(cuts["drop"])
    duration, has_video = probe(src)
    ranges = segments(words, drops, cuts.get("max_pause", 0.25), duration)
    use_video = has_video and dst.suffix.lower() in {".mp4", ".mov", ".m4v"}

    parts, labels = [], []
    for n, (start, end, _, _) in enumerate(ranges):
        length = end - start
        parts.append(f"[0:a]atrim={start}:{end},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={FADE},afade=t=out:st={max(length - FADE, 0):.3f}:d={FADE}[a{n}]")
        if use_video:
            parts.append(f"[0:v]trim={start}:{end},setpts=PTS-STARTPTS[v{n}]")
            labels.append(f"[v{n}][a{n}]")
        else:
            labels.append(f"[a{n}]")
    streams = "v=1:a=1[v][a]" if use_video else "v=0:a=1[a]"
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(ranges)}:{streams}"
    maps = ["-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k"] if use_video else ["-map", "[a]"]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-filter_complex", graph, *maps, str(dst)],
                   check=True)

    new_length = sum(end - start for start, end, _, _ in ranges)
    write_srt(words, ranges, dst.with_suffix(".srt"))
    print(f"{duration:.1f}s -> {new_length:.1f}s, {len(ranges)} pieces -> {dst} (+ {dst.with_suffix('.srt').name})")


def write_srt(words, ranges, path: Path) -> None:
    timed, offset = [], 0.0
    for start, end, first, last in ranges:
        for i in range(first, last + 1):
            w = words[i]
            if start <= w["start"] < end:
                timed.append((offset + w["start"] - start, offset + min(w["end"], end) - start, w["word"]))
        offset += end - start
    cues, cue = [], []
    for item in timed:
        cue.append(item)
        text = " ".join(t for _, _, t in cue)
        if len(text) >= SUB_MAX_CHARS or re.search(r"[.?!]$", item[2]):
            cues.append(cue)
            cue = []
    if cue:
        cues.append(cue)
    stamp = lambda t: f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(t % 1 * 1000):03}"
    blocks = [f"{n}\n{stamp(c[0][0])} --> {stamp(c[-1][1])}\n{' '.join(t for _, _, t in c)}\n"
              for n, c in enumerate(cues, 1)]
    path.write_text("\n".join(blocks))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("transcribe").add_argument("src", type=Path)
    p = sub.add_parser("plan")
    p.add_argument("words", type=Path)
    p.add_argument("--max-pause", type=float, default=0.25, help="longest pause kept between words (s)")
    r = sub.add_parser("render")
    r.add_argument("src", type=Path)
    r.add_argument("cuts", type=Path)
    r.add_argument("-o", "--out", type=Path, required=True)
    args = parser.parse_args()
    if args.cmd == "transcribe":
        transcribe(args.src)
    elif args.cmd == "plan":
        plan(args.words, args.max_pause)
    else:
        render(args.src, args.cuts, args.out)


if __name__ == "__main__":
    sys.exit(main())
