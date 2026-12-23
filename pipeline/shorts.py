"""쇼츠 전용 렌더러: 장면 일러스트(ChatGPT 이미지) + 천천히 확대 + 큰 글자 + 자막 + 음성.

script.json 장면 필드: image_prompt, big(14자 안팎), narration[문장...]
사용: python -m pipeline.shorts episodes/001-tumbler
"""
import asyncio
import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw

from . import images, style
from .render import concat, duration, font, tts

W, H = 1080, 1920
FPS = 30
GAP = 0.2


def background(scene, work, i):
    """1080x1920 배경: 일러스트를 위쪽에 꽉 채우고 아래는 단색으로 이어 붙임."""
    canvas = Image.new("RGB", (W, H), style.BG)
    tag = i if isinstance(i, str) else f"{i:02d}"
    src = work / f"img{tag}.png"
    if images.available() and scene.get("image_prompt"):
        images.generate(scene["image_prompt"], src)
    if src.exists():
        # 화면 전체를 채우도록 높이에 맞춰 키우고 좌우를 잘라 냄(cover)
        im = Image.open(src).convert("RGB")
        nw = round(im.width * H / im.height)
        im = im.resize((nw, H)).crop(((nw - W) // 2, 0, (nw - W) // 2 + W, H))
        canvas.paste(im, (0, 0))
    out = work / f"bg{tag}.png"
    canvas.save(out)
    return out


def draw_hook(d, hook, hl):
    """첫 장면·커버용 훅 제목: 흰 띠 위 굵은 2줄, 핵심 단어만 강조색."""
    size = 108
    while size > 72 and max(d.textlength(l, font=font(size)) for l in hook) > W - 80:
        size -= 4
    fb = font(size)
    top = 150
    d.rectangle([0, top - 30, W, top + len(hook) * 140 + 20], fill=(255, 255, 255, 245))
    for k, ln in enumerate(hook):
        x = (W - d.textlength(ln, font=fb)) / 2
        y = top + k * 140
        parts = ln.split(hl) if hl and hl in ln else [ln]
        for j, part in enumerate(parts):
            d.text((x, y), part, font=fb, fill=style.INK)
            x += d.textlength(part, font=fb)
            if j < len(parts) - 1:
                d.text((x, y), hl, font=fb, fill=style.HOT)
                x += d.textlength(hl, font=fb)


def text_layer(big, line, last_cta=None, hook=None, hl=None):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 상단 대가성 표시 + 채널명
    f = font(28)
    tw = d.textlength(style.DISCLOSURE, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 20, 40, (W + tw) / 2 + 20, 92], 12, fill=(31, 42, 46, 235))
    d.text(((W - tw) / 2, 48), style.DISCLOSURE, font=f, fill="white")
    # 큰 글자(장면 핵심). 훅 제목이 있으면 그것으로 대신함
    if hook:
        draw_hook(d, hook, hl)
    elif big:
        fb = font(84)
        lines = textwrap.wrap(big, 11)
        top = 150
        d.rectangle([0, top - 20, W, top + len(lines) * 110 + 20], fill=(244, 239, 230, 235))
        for k, ln in enumerate(lines):
            lw = d.textlength(ln, font=fb)
            d.text(((W - lw) / 2, top + k * 110), ln, font=fb, fill=style.INK)
    # 자막
    if line:
        fs = font(56)
        lines = textwrap.wrap(line, 16)
        top = 1420
        d.rounded_rectangle([60, top - 30, W - 60, top + len(lines) * 80 + 20], 28, fill=(20, 24, 26, 220))
        for k, ln in enumerate(lines):
            lw = d.textlength(ln, font=fs)
            d.text(((W - lw) / 2, top + k * 80), ln, font=fs, fill="white")
    if last_cta:
        fc = font(44)
        lw = d.textlength(last_cta, font=fc)
        d.rounded_rectangle([(W - lw) / 2 - 30, 1760, (W + lw) / 2 + 30, 1840], 40, fill=style.HOT)
        d.text(((W - lw) / 2, 1772), last_cta, font=fc, fill="white")
    return img


def scene_clip(bg, layers, audios, out):
    """배경 천천히 확대 + 문장별 자막 레이어를 시간대별로 겹치고 음성을 이어 붙임."""
    durs = [duration(a) + GAP for a in audios]
    total = sum(durs)
    frames = int(total * FPS) + 1
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(bg)]
    for l in layers:
        cmd += ["-loop", "1", "-i", str(l)]
    for a in audios:
        cmd += ["-i", str(a)]
    n = len(layers)
    f = (f"[0:v]scale={W*2}:{H*2},zoompan=z='min(1+0.0006*on,1.12)':x='iw/2-(iw/zoom/2)':"
         f"y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}[v0];")
    t = 0.0
    for k in range(n):
        f += f"[v{k}][{k+1}:v]overlay=enable='between(t,{t:.3f},{t+durs[k]:.3f})'[v{k+1}];"
        t += durs[k]
    f += "".join(f"[{n+1+k}:a]apad=pad_dur={GAP}[a{k}];" for k in range(n))
    f += "".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[aout]"
    cmd += ["-filter_complex", f, "-map", f"[v{n}]", "-map", "[aout]", "-t", f"{total:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", "-ar", "44100", str(out)]
    subprocess.run(cmd, check=True)
    return total


def render(ep: Path):
    data = json.loads((ep / "script.json").read_text())
    work = ep / "build_shorts"
    work.mkdir(exist_ok=True)
    clips, t = [], 0.0
    last = len(data["scenes"]) - 1
    for i, sc in enumerate(data["scenes"]):
        bg = background(sc, work, i)
        layers, audios = [], []
        for k, line in enumerate(sc["narration"]):
            a = work / f"v{i:02d}_{k:02d}.mp3"
            if not a.exists():
                asyncio.run(tts(line, a, "+18%"))
            lp = work / f"t{i:02d}_{k:02d}.png"
            text_layer(sc.get("big", ""), line, data.get("cta") if i == last else None,
                       sc.get("hook"), sc.get("hl")).save(lp)
            layers.append(lp)
            audios.append(a)
        # 장면 보조 이미지(img0Nb.png)가 있으면 둘째 문장부터 배경을 바꿔 화면 전환을 늘림
        bsrc = work / f"img{i:02d}b.png"
        if bsrc.exists() and len(layers) > 1:
            bg_b = background({}, work, f"{i:02d}b")
            for part, (bgx, ls, aus) in enumerate([(bg, layers[:1], audios[:1]),
                                                     (bg_b, layers[1:], audios[1:])]):
                clip = work / f"c{i:02d}_{part}.mp4"
                t += scene_clip(bgx, ls, aus, clip)
                clips.append(clip)
        else:
            clip = work / f"c{i:02d}.mp4"
            t += scene_clip(bg, layers, audios, clip)
            clips.append(clip)
    make_cover(ep, data)
    out = ep / "short.mp4"
    concat(clips, out)
    print(f"완성: {out} ({t:.1f}초)")
    return out


def make_cover(ep, data):
    """쇼츠 커버(썸네일): 첫 장면 배경 + 훅 제목. 업로드 때 '미리보기 이미지'로 올림."""
    sc = data["scenes"][0]
    if not sc.get("hook"):
        return None
    bg = Image.open(ep / "build_shorts" / "bg00.png").convert("RGBA")
    bg.alpha_composite(text_layer("", None, None, sc["hook"], sc.get("hl")))
    out = ep / "cover.jpg"
    bg.convert("RGB").save(out, quality=92)
    return out


if __name__ == "__main__":
    render(Path(sys.argv[1]))
