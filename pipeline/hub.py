"""채널 프로필 링크가 가리키는 '제품 정리' 페이지(docs/index.html)를 만든다.

쇼츠 설명란·댓글 링크는 눌리지 않으므로, 프로필 링크 한 곳에 편별 제품을 모은다.
데이터: data/hub.json (편마다 id·title·publish_at_kst·category·keywords·criteria·products[name,url,why])
썸네일: outbox/<id>.jpg → docs/img/<id>.jpg (270px)
공개 전 편은 페이지에서 자동으로 숨긴다(공개 시각 KST 기준). ?all=1 이면 전부 보인다(미리보기용).
GitHub Pages(저장소 Settings > Pages > main /docs)로 공개.
"""
import html
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image

from . import style

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
E = html.escape


def _thumb(ep_id: str) -> str:
    src = ROOT / "outbox" / f"{ep_id}.jpg"
    dst = ROOT / "docs" / "img" / f"{ep_id}.jpg"
    if src.exists() and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
        dst.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(src).convert("RGB")
        im.thumbnail((270, 480))
        im.save(dst, quality=80)
    return f"img/{ep_id}.jpg" if dst.exists() else ""


def _card(e: dict) -> str:
    pub = datetime.strptime(e["publish_at_kst"], "%Y-%m-%d %H:%M").replace(tzinfo=KST)
    ms = int(pub.timestamp() * 1000)
    search = " ".join([e["title"], e["category"], e.get("keywords", "")]
                      + e["criteria"] + [p["name"] for p in e["products"]]).lower()
    thumb = _thumb(e["id"])
    img = f'<img src="{thumb}" alt="" loading="lazy" width="72" height="128">' if thumb else ""
    crit = "".join(f"<li>{E(c)}</li>" for c in e["criteria"])
    prods = "".join(
        f'<a class="p" href="{E(p["url"])}" rel="sponsored nofollow noopener" target="_blank">'
        f'<span class="pn">{E(p["name"])}</span><span class="pw">{E(p["why"])}</span>'
        f'<span class="go">쿠팡에서 보기</span></a>'
        for p in e["products"])
    return (
        f'<section class="ep" id="{E(e["id"])}" data-pub="{ms}" data-cat="{E(e["category"])}" '
        f'data-s="{E(search)}"><div class="hd">{img}<div>'
        f'<p class="d">{pub.month}/{pub.day} 영상 <b class="new" hidden>최신</b></p>'
        f'<h2>{E(e["title"])}</h2><p class="cat">{E(e["category"])}</p></div></div>'
        f'<details open><summary>고르는 기준 3가지</summary><ol>{crit}</ol></details>'
        f'<p class="c">기준 통과 제품</p>{prods}</section>')


def build():
    eps = json.loads((ROOT / "data" / "hub.json").read_text())
    eps.sort(key=lambda e: e["publish_at_kst"], reverse=True)
    cards = "".join(_card(e) for e in eps)
    cats = []
    for e in eps:
        if e["category"] not in cats:
            cats.append(e["category"])
    chips = '<button class="chip on" data-c="">전체</button>' + "".join(
        f'<button class="chip" data-c="{E(c)}">{E(c)}</button>' for c in cats)
    first = min(e["publish_at_kst"] for e in eps) if eps else ""
    first_txt = ""
    if first:
        f = datetime.strptime(first, "%Y-%m-%d %H:%M")
        wd = "월화수목금토일"[f.weekday()]
        first_txt = f"첫 영상은 {f.month}월 {f.day}일({wd}) 저녁 {f.hour - 12 if f.hour > 12 else f.hour}시에 공개됩니다."
    bg, ink, muted, hot, teal = style.BG, style.INK, style.MUTED, style.HOT, "#017276"
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{style.CHANNEL_NAME} · 영상 속 기준 통과 제품</title>
<meta name="description" content="{style.CHANNEL_NAME} 쇼츠에서 말한 고르는 기준을 통과한 제품을 영상별로 모았습니다.">
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR',sans-serif;background:{bg};color:{ink};-webkit-text-size-adjust:100%}}
main{{max-width:560px;margin:0 auto;padding:0 16px 32px}}
.ad{{margin:12px 0 0;background:{ink};color:#fff;padding:9px 12px;border-radius:10px;font-size:12.5px;line-height:1.5}}
h1{{font-size:21px;margin:18px 0 4px;letter-spacing:-.3px}}.lead{{margin:0 0 4px;color:{muted};font-size:14px;line-height:1.5}}
.bar{{position:sticky;top:0;z-index:5;background:{bg};padding:10px 0 8px;margin:0 -16px;padding-left:16px;padding-right:16px;border-bottom:1px solid #e4dccf}}
.sw{{position:relative}}.sw input{{width:100%;font-size:16px;padding:12px 40px 12px 14px;border:1.5px solid #d8cfc1;border-radius:12px;background:#fff;color:{ink};outline:none;-webkit-appearance:none}}
input[type=search]::-webkit-search-cancel-button{{-webkit-appearance:none;display:none}}
.sw input:focus{{border-color:{teal}}}.x{{position:absolute;right:6px;top:50%;transform:translateY(-50%);border:0;background:none;font-size:20px;color:{muted};width:34px;height:34px;cursor:pointer}}
.chips{{display:flex;gap:6px;overflow-x:auto;padding:8px 0 0;scrollbar-width:none}}.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:none;border:1px solid #d8cfc1;background:#fff;color:{ink};border-radius:999px;padding:7px 13px;font-size:14px;cursor:pointer}}
.chip.on{{background:{ink};border-color:{ink};color:#fff}}
.ep{{background:#fff;border-radius:16px;padding:14px;margin:14px 0;scroll-margin-top:120px}}.ep.hl{{box-shadow:0 0 0 2px {teal}}}
.hd{{display:flex;gap:12px;align-items:flex-start}}.hd img{{width:72px;height:128px;object-fit:cover;border-radius:10px;flex:none;background:#eee}}
.d{{font-size:13px;margin:2px 0 4px;color:{teal};font-weight:700}}.new{{background:{hot};color:#fff;font-size:11px;padding:2px 6px;border-radius:6px;margin-left:4px}}
h2{{font-size:18px;line-height:1.35;margin:0 0 6px;letter-spacing:-.2px}}.cat{{display:inline-block;margin:0;font-size:12px;color:{muted};background:{bg};padding:3px 8px;border-radius:6px}}
details{{margin:12px 0 0;background:{bg};border-radius:10px;padding:10px 12px}}summary{{font-size:13px;font-weight:700;color:{muted};cursor:pointer}}
ol{{margin:8px 0 2px;padding-left:20px;font-size:14.5px}}ol li{{margin:5px 0;line-height:1.45}}
.c{{color:{muted};font-size:13px;margin:14px 0 6px;font-weight:700}}
.p{{display:grid;grid-template-columns:1fr auto;grid-template-rows:auto auto;column-gap:10px;align-items:center;text-decoration:none;color:{ink};border:1px solid #ece5da;border-radius:12px;padding:11px 12px;margin:8px 0;min-height:58px}}
.p:active{{background:{bg}}}.pn{{font-weight:700;font-size:15px;line-height:1.35}}.pw{{grid-row:2;font-size:12.5px;color:{muted};margin-top:2px}}
.go{{grid-column:2;grid-row:1/3;background:{hot};color:#fff;font-size:13px;font-weight:700;padding:9px 11px;border-radius:9px;white-space:nowrap}}
.empty{{text-align:center;color:{muted};padding:40px 10px;font-size:15px;line-height:1.6}}
footer{{font-size:12px;color:{muted};margin:24px 0 0;line-height:1.6}}
</style></head>
<body><main>
<p class="ad">광고 · 이 페이지의 제품 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
<h1>{style.CHANNEL_NAME} · 영상 속 기준 통과 제품</h1>
<p class="lead">쇼츠에서 말한 고르는 기준을 통과한 제품만 영상별로 모았습니다.</p>
<div class="bar"><div class="sw"><input id="q" type="search" inputmode="search" autocomplete="off"
placeholder="물건 이름으로 찾기 (예: 이어폰, 세제)" aria-label="제품·영상 검색"><button class="x" id="x" aria-label="지우기" hidden>×</button></div>
<div class="chips" id="chips">{chips}</div></div>
<div id="list">{cards}</div>
<p class="empty" id="none" hidden></p>
<footer>가격과 재고는 쿠팡에서 바뀔 수 있습니다. 새 영상이 공개되면 이 페이지에 추가됩니다.<br>유튜브 @사물해부실tv</footer>
</main>
<script>
(function(){{
var P=new URLSearchParams(location.search),all=P.get('all')==='1',now=Date.now();
var eps=[].slice.call(document.querySelectorAll('.ep')),q=document.getElementById('q'),x=document.getElementById('x');
var none=document.getElementById('none'),cat='';
var live=eps.filter(function(e){{return all||+e.dataset.pub<=now}});
eps.forEach(function(e){{if(live.indexOf(e)<0)e.remove()}});
if(live[0])live[0].querySelector('.new').hidden=false;
document.querySelectorAll('.chip').forEach(function(c){{
  if(c.dataset.c&&!live.some(function(e){{return e.dataset.cat===c.dataset.c}}))c.remove();
  c.onclick=function(){{cat=c.dataset.c;document.querySelectorAll('.chip').forEach(function(b){{b.classList.toggle('on',b===c)}});run()}};
}});
function run(){{
  var t=q.value.trim().toLowerCase(),ws=t.split(/\\s+/).filter(Boolean),n=0;
  x.hidden=!t;
  live.forEach(function(e){{
    var ok=(!cat||e.dataset.cat===cat)&&ws.every(function(w){{return e.dataset.s.indexOf(w)>=0}});
    e.hidden=!ok;if(ok)n++;
  }});
  if(!live.length){{none.textContent={json.dumps(first_txt, ensure_ascii=False)};none.hidden=false;document.querySelector('.bar').hidden=true;return}}
  none.hidden=n>0;
  if(!n)none.textContent='\\u2018'+q.value.trim()+'\\u2019에 맞는 물건이 아직 없습니다. 다른 이름으로 찾아보세요.';
}}
q.addEventListener('input',run);
x.onclick=function(){{q.value='';run();q.focus()}};
if(P.get('q'))q.value=P.get('q');
run();
var h=location.hash&&document.getElementById(location.hash.slice(1));
if(h&&!h.hidden){{h.classList.add('hl');h.scrollIntoView()}}
}})();
</script></body></html>"""
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page)


if __name__ == "__main__":
    build()
