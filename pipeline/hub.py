"""채널 프로필 링크가 가리키는 '제품 정리' 페이지(docs/index.html)를 만든다.

쇼츠 설명란·댓글 링크는 눌리지 않으므로, 프로필 링크 한 곳에 편별 제품을 모은다.
GitHub Pages(저장소 Settings > Pages > main /docs)로 공개.
"""
import html
import json
from pathlib import Path

from . import style

ROOT = Path(__file__).resolve().parents[1]


def build():
    eps = []
    for f in sorted((ROOT / "episodes").glob("*/script.json"), reverse=True):
        d = json.loads(f.read_text())
        if d.get("products"):
            eps.append(d)
    cards = []
    for d in eps:
        items = "".join(
            f'<li><a href="{html.escape(p["url"])}" rel="sponsored nofollow" target="_blank">{html.escape(p["name"])}</a></li>'
            for p in d["products"])
        crit = " · ".join(html.escape(c) for c in d.get("criteria", []))
        cards.append(f'<section><h2>{html.escape(d["title"].replace("#Shorts", "").strip())}</h2>'
                     f'<p class="c">고르는 기준: {crit}</p><ul>{items}</ul></section>')
    body = "".join(cards) or "<p>첫 영상 준비 중입니다.</p>"
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{style.CHANNEL_NAME} 제품 정리</title>
<style>body{{margin:0;font-family:-apple-system,'Noto Sans KR',sans-serif;background:{style.BG};color:{style.INK}}}
main{{max-width:560px;margin:0 auto;padding:20px}}.ad{{background:{style.INK};color:#fff;padding:10px 14px;border-radius:10px;font-size:14px}}
h1{{font-size:24px}}section{{background:#fff;border-radius:14px;padding:16px;margin:14px 0}}h2{{font-size:18px;margin:0 0 6px}}
.c{{color:{style.MUTED};font-size:14px;margin:0 0 8px}}li{{margin:8px 0}}a{{color:{style.HOT};font-weight:700}}</style></head>
<body><main><p class="ad">광고 · 이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
<h1>{style.CHANNEL_NAME} · 영상별 기준 통과 제품</h1>{body}</main></body></html>"""
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page)


if __name__ == "__main__":
    build()
