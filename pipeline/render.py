"""script.json -> 음성(edge-tts) -> 장면 이미지 -> 1080p 영상 + 쇼츠.

사용: python -m pipeline.render episodes/001-tumbler
"""
import asyncio
import json
import subprocess
import sys
import textwrap
from pathlib import Path

import cairosvg
import edge_tts
from PIL import Image, ImageDraw, ImageFont

from . import style

FONT_PATHS = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
GAP = 0.25  # 문장 사이 쉼(초)


def font(size):
    for p in FONT_PATHS:
        if Path(p).exists():
            return ImageFont.truetype(p, size, index=1)  # index 1 = KR
    raise RuntimeError("Noto Sans CJK 글꼴이 필요합니다 (apt install fonts-noto-cjk)")


async def tts(text, out, rate="+5%"):
    await edge_tts.Communicate(text, style.VOICE, rate=rate).save(str(out))


def duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


CONTENT_H = 830  # 자막 띠 위쪽에 장면 전체가 들어가게 축소


def overlay(base: Image.Image, subtitle: str, chrome=True) -> Image.Image:
    W, H = base.size
    img = Image.new("RGBA", (W, H), style.BG)
    if subtitle is not None:
        cw = int(W * CONTENT_H / H)
        img.paste(base.convert("RGBA").resize((cw, CONTENT_H)), ((W - cw) // 2, 20))
    else:
        img.paste(base.convert("RGBA"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    if not chrome:
        return img.convert("RGB")
    # 대가성 표시: 우상단 상시
    f = font(30)
    tw = d.textlength(style.DISCLOSURE, font=f)
    d.rounded_rectangle([W - tw - 70, 28, W - 30, 82], 10, fill=(31, 42, 46, 230))
    d.text((W - tw - 50, 36), style.DISCLOSURE, font=f, fill="white")
    # 채널명: 좌상단
    d.text((40, 36), style.CHANNEL_NAME, font=font(30), fill=style.MUTED)
    # 자막
    if subtitle:
        lines = textwrap.wrap(subtitle, 36)
        f = font(46)
        lh = 62
        top = H - 40 - lh * len(lines)
        d.rectangle([0, CONTENT_H + 40, W, H], fill=(20, 24, 26, 235))
        for i, ln in enumerate(lines):
            lw = d.textlength(ln, font=f)
            d.text(((W - lw) / 2, top + i * lh), ln, font=f, fill="white")
    return img.convert("RGB")


def segment(img_path, audio_path, out, w=1920, h=1080):
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img_path),
        "-i", str(audio_path), "-af", f"apad=pad_dur={GAP}", "-shortest",
        "-vf", f"scale={w}:{h},format=yuv420p", "-r", "30",
        "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", str(out)], check=True)


def concat(parts, out):
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(out)], check=True)
    lst.unlink()


def render(ep: Path):
    data = json.loads((ep / "script.json").read_text())
    work = ep / "build"
    work.mkdir(exist_ok=True)
    parts, srt, t = [], [], 0.0
    for si, scene in enumerate(data["scenes"]):
        png = work / f"s{si:02d}.png"
        cairosvg.svg2png(bytestring=scene["svg"].encode(), write_to=str(png))
        base = Image.open(png)
        for li, line in enumerate(scene["narration"]):
            key = f"s{si:02d}_{li:02d}"
            mp3 = work / f"{key}.mp3"
            if not mp3.exists():
                asyncio.run(tts(line, mp3))
            frame = work / f"{key}.png"
            overlay(base, line).save(frame)
            clip = work / f"{key}.mp4"
            segment(frame, mp3, clip)
            parts.append(clip)
            d = duration(clip)
            srt.append((t, t + d - GAP, line))
            t += d
    out = ep / "final.mp4"
    concat(parts, out)
    (ep / "final.srt").write_text("".join(
        f"{i}\n{ts(a)} --> {ts(b)}\n{s}\n\n" for i, (a, b, s) in enumerate(srt, 1)))
    shorts(ep, data, work)
    print(f"완성: {out} ({t:.0f}초)")


def ts(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def shorts(ep, data, work):
    """반전 장면(shorts: true) 한 개를 세로 1080x1920 쇼츠로."""
    pick = [i for i, s in enumerate(data["scenes"]) if s.get("shorts")]
    if not pick:
        return
    si = pick[0]
    scene = data["scenes"][si]
    base = Image.open(work / f"s{si:02d}.png")
    parts = []
    for li, line in enumerate(scene["narration"] + [data.get("shorts_cta", "")]):
        if not line:
            continue
        key = f"short_{li:02d}"
        mp3 = work / f"{key}.mp3"
        if not mp3.exists():
            asyncio.run(tts(line, mp3))
        canvas = Image.new("RGB", (1080, 1920), style.BG)
        land = overlay(base, None, chrome=False).resize((1080, 608))
        canvas.paste(land, (0, 560))
        d = ImageDraw.Draw(canvas)
        hook = data.get("shorts_hook", data["title"])
        for i, ln in enumerate(textwrap.wrap(hook, 14)):
            lw = d.textlength(ln, font=font(78))
            d.text(((1080 - lw) / 2, 200 + i * 104), ln, font=font(78), fill=style.INK)
        f = font(54)
        for i, ln in enumerate(textwrap.wrap(line, 18)):
            lw = d.textlength(ln, font=f)
            d.text(((1080 - lw) / 2, 1280 + i * 76), ln, font=f, fill=style.INK)
        f2 = font(30)
        lw = d.textlength(style.DISCLOSURE, font=f2)
        d.text(((1080 - lw) / 2, 1800), style.DISCLOSURE, font=f2, fill=style.MUTED)
        frame = work / f"{key}.png"
        canvas.save(frame)
        clip = work / f"{key}.mp4"
        segment(frame, mp3, clip, 1080, 1920)
        parts.append(clip)
    concat(parts, ep / "shorts.mp4")


if __name__ == "__main__":
    render(Path(sys.argv[1]))
