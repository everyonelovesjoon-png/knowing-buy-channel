"""파일럿 1편 대본·장면 생성 (이후 편은 pipeline/script_gen.py가 Claude API로 생성)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pipeline.style import COLD, HOT, INK, LINE, MUTED, svg, text  # noqa: E402

D = '<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker></defs>'


def arrow(x1, y1, x2, y2, c=HOT, w=10, mid="a"):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" marker-end="url(#{mid})"/>'


def cup(x, y, color, label, sub):
    return (
        f'<path d="M{x-110} {y-150} L{x+110} {y-150} L{x+85} {y+150} L{x-85} {y+150} Z" fill="white" stroke="{INK}" stroke-width="8"/>'
        f'<rect x="{x-125}" y="{y-190}" width="250" height="44" rx="14" fill="{INK}"/>'
        f'<path d="M{x-100} {y-90} L{x+100} {y-90} L{x+80} {y+140} L{x-80} {y+140} Z" fill="{color}" opacity="0.85"/>'
        + text(x, y + 240, label, 54) + text(x, y + 310, sub, 40, MUTED, 400)
    )


def flask(cx=960, top=230, highlight=True):
    s = D.format(c=HOT)
    s += f'<rect x="{cx-200}" y="{top+90}" width="400" height="640" rx="70" fill="white" stroke="{INK}" stroke-width="8"/>'
    s += f'<rect x="{cx-160}" y="{top+130}" width="320" height="560" rx="50" fill="#FBE3D6" stroke="{INK}" stroke-width="6"/>'
    s += f'<rect x="{cx-120}" y="{top+20}" width="240" height="90" rx="18" fill="{INK}"/>'
    s += text(cx + 330, top + 420, "진공층", 44, COLD) + f'<line x1="{cx+250}" y1="{top+410}" x2="{cx+182}" y2="{top+410}" stroke="{COLD}" stroke-width="5"/>'
    s += text(cx, top + 470, "뜨거운 커피", 46, HOT)
    if highlight:
        s += f'<ellipse cx="{cx}" cy="{top+80}" rx="230" ry="90" fill="none" stroke="{HOT}" stroke-width="7" stroke-dasharray="20 14"/>'
        for dx in (-140, 0, 140):
            s += arrow(cx + dx, top + 10, cx + dx * 1.4, top - 120)
        s += text(cx - 420, top + 90, "입구·뚜껑", 52, HOT) + text(cx - 420, top + 150, "진공이 없는 곳", 38, MUTED, 400)
    return s


scenes = []

# 0 훅
scenes.append({
    "svg": svg(text(960, 170, "텀블러는 왜 커피를 금방 식힐까?", 76)
               + cup(620, 560, COLD, "얼음물", "저녁까지 차갑다")
               + cup(1300, 560, HOT, "커피", "점심이면 미지근")),
    "narration": [
        "얼음 넣은 물은 저녁까지 차가운데, 아침에 담은 커피는 점심 무렵이면 미지근합니다.",
        "같은 텀블러인데 왜 이럴까요? 오늘은 텀블러 속 과학을 풀어 봅니다.",
        "이 영상은 쿠팡 파트너스 활동으로 판매 수익을 배분받는 광고를 포함합니다.",
    ],
})

# 1~2 역사 타임라인
def timeline(active):
    s = f'<line x1="260" y1="560" x2="1660" y2="560" stroke="{LINE}" stroke-width="10"/>'
    pts = [(560, "1892", "제임스 듀어", "실험용 진공 병"), (1360, "1904", "테르모스 설립", "일상용 보온병")]
    for i, (x, y, a, b) in enumerate(pts):
        on = i == active
        c = HOT if on else LINE
        s += f'<circle cx="{x}" cy="560" r="{34 if on else 24}" fill="{c}"/>'
        s += text(x, 470, y, 72 if on else 56, INK if on else MUTED)
        s += text(x, 660, a, 52 if on else 44, INK if on else MUTED)
        s += text(x, 725, b, 40, MUTED, 400)
    return svg(text(960, 200, "보온병은 실험실에서 태어났다", 68) + s)

scenes.append({"svg": timeline(0), "narration": [
    "텀블러의 조상은 1892년, 스코틀랜드 과학자 제임스 듀어가 만든 실험용 병입니다.",
    "그는 아주 차가운 물질을 보관하려고 벽을 두 겹으로 만들고, 그 사이 공기를 빼냈습니다.",
]})
scenes.append({"svg": timeline(1), "narration": [
    "1904년, 독일의 유리 기술자 라인홀트 부르거와 알베르트 아셴브레너가 이 병을 튼튼하게 고쳐 팔기 시작합니다.",
    "회사 이름은 테르모스. 지금 우리가 쓰는 보온병과 텀블러의 출발점입니다.",
]})

# 3 열의 세 가지 길
def path3():
    s = D.format(c=HOT)
    cols = [(420, "전도", "맞닿아서 전해짐"), (960, "대류", "공기가 돌며 옮김"), (1500, "복사", "빛처럼 뿜어짐")]
    for x, a, b in cols:
        s += f'<rect x="{x-220}" y="300" width="440" height="460" rx="36" fill="white" stroke="{LINE}" stroke-width="4"/>'
        s += text(x, 670, a, 60) + text(x, 730, b, 38, MUTED, 400)
    s += f'<rect x="250" y="420" width="160" height="120" fill="{HOT}"/><rect x="410" y="420" width="160" height="120" fill="#F3B9A3"/>' + arrow(300, 600, 540, 600)
    s += f'<path d="M880 560 C 820 470, 880 380, 960 380 S 1100 470, 1040 560" fill="none" stroke="{HOT}" stroke-width="10" marker-end="url(#a)"/>'
    for i in range(3):
        y = 400 + i * 60
        s += f'<path d="M1400 {y} q 25 -25 50 0 t 50 0 t 50 0 t 50 0" fill="none" stroke="{HOT}" stroke-width="8"/>'
    return svg(text(960, 200, "열이 빠져나가는 세 가지 길", 68) + s)

scenes.append({"svg": path3(), "narration": [
    "열은 세 가지 길로 움직입니다. 맞닿아서 전해지는 전도, 공기가 돌며 옮기는 대류, 빛처럼 뿜어지는 복사입니다.",
    "두 벽 사이를 진공으로 만들면 전도와 대류가 거의 막히고, 벽면을 반짝이게 처리하면 복사도 줄어듭니다.",
]})

# 4 반전: 입구와 뚜껑 (쇼츠용)
scenes.append({"svg": svg(flask()), "shorts": True, "narration": [
    "그런데 이 병에도 진공이 없는 곳이 한 군데 있습니다. 바로 입구와 뚜껑입니다.",
    "보온병 속 열은 대부분 진공이 없는 목 부분과 뚜껑으로 빠져나갑니다.",
]})

# 5 온도 차이
def diff():
    base = 930
    k = 6.5
    s = f'<line x1="300" y1="{base - 20*k}" x2="1620" y2="{base - 20*k}" stroke="{INK}" stroke-width="5" stroke-dasharray="16 12"/>'
    s += text(320, base - 20 * k - 24, "실내 20℃", 40, INK, 700, "start")
    s += f'<rect x="560" y="{base - 80*k}" width="280" height="{80*k}" fill="{HOT}"/>' + text(700, base - 80 * k - 30, "커피 80℃", 50)
    s += f'<rect x="1080" y="{base}" width="280" height="8" fill="{COLD}"/>' + text(1220, base - 30, "얼음물 0℃", 50)
    s += text(1000, base - 50 * k, "차이 60℃", 58, HOT) + text(1500, base - 20 * k + 80, "차이 20℃", 58, COLD)
    s += f'<line x1="300" y1="{base}" x2="1620" y2="{base}" stroke="{LINE}" stroke-width="4"/>'
    return svg(text(960, 170, "식는 속도는 온도 차이를 따라간다", 68) + s)

scenes.append({"svg": diff(), "narration": [
    "그럼 얼음물은 왜 더 오래 갈까요? 열이 오가는 속도는 바깥과의 온도 차이가 클수록 빨라집니다.",
    "실내가 20도라면 80도 커피는 60도 차이, 얼음물은 20도 차이입니다. 커피 쪽이 세 배쯤 가파른 비탈에 서 있는 셈입니다.",
]})

# 6 얼음의 숨은 힘
def ice():
    s = f'<rect x="460" y="300" width="70" height="520" rx="35" fill="white" stroke="{INK}" stroke-width="6"/>'
    s += f'<rect x="475" y="640" width="40" height="165" rx="20" fill="{COLD}"/><circle cx="495" cy="830" r="60" fill="{COLD}"/>'
    s += text(640, 655, "0℃", 72, COLD, 700, "start")
    for i, (x, y) in enumerate([(1100, 420), (1290, 470), (1180, 600), (1380, 640)]):
        s += f'<rect x="{x}" y="{y}" width="150" height="150" rx="22" fill="#D6E8F5" stroke="{COLD}" stroke-width="6" transform="rotate({(-1)**i*8} {x+75} {y+75})"/>'
    s += text(1260, 900, "녹는 동안 열을 흡수", 50)
    return svg(text(960, 170, "얼음은 녹으면서 온도를 붙잡는다", 68) + s)

scenes.append({"svg": ice(), "narration": [
    "게다가 얼음은 녹는 동안 주변의 열을 흡수하면서 물을 0도 근처에 붙잡아 둡니다.",
    "얼음이 남아 있는 한, 물은 쉽게 미지근해지지 않습니다.",
]})

# 7 고르는 기준
def criteria():
    items = [("1", "뚜껑까지 단열", "뚜껑 안쪽 이중 구조·단열재"), ("2", "좁은 입구", "열이 나갈 문이 작을수록 유리"), ("3", "넉넉한 용량", "많이 담을수록 천천히 식음")]
    s = ""
    for i, (n, a, b) in enumerate(items):
        x = 420 + i * 540
        s += f'<rect x="{x-230}" y="300" width="460" height="520" rx="36" fill="white" stroke="{LINE}" stroke-width="4"/>'
        s += f'<circle cx="{x}" cy="430" r="64" fill="{HOT}"/>' + text(x, 455, n, 72, "white")
        s += text(x, 600, a, 54) + text(x, 670, b, 32, MUTED, 400)
    return svg(text(960, 190, "따뜻한 음료용 텀블러, 이것만 보세요", 66) + s)

scenes.append({"svg": criteria(), "narration": [
    "그래서 따뜻한 음료용 텀블러를 고를 때는 세 가지를 보면 됩니다.",
    "첫째, 뚜껑 안쪽까지 이중 구조나 단열재로 되어 있는지 확인하세요.",
    "둘째, 입구가 좁은 쪽이 유리합니다. 입구가 넓을수록 열이 나갈 문도 커집니다.",
    "셋째, 용량입니다. 모양이 같다면 많이 담을수록 천천히 식습니다.",
]})

# 8 예열 팁
def preheat():
    s = D.format(c=HOT)
    s += f'<rect x="1060" y="380" width="260" height="420" rx="50" fill="white" stroke="{INK}" stroke-width="8"/>'
    s += f'<rect x="1100" y="430" width="180" height="330" rx="34" fill="#FBE3D6"/>'
    s += f'<path d="M560 520 h220 v240 h-220 z" fill="{INK}"/><path d="M780 560 q80 0 80 80" fill="none" stroke="{INK}" stroke-width="18"/>'
    s += arrow(880, 600, 1030, 600, HOT, 12) + text(960, 900, "뜨거운 물로 1분 예열", 56)
    return svg(text(960, 190, "하나 더: 담기 전에 데우기", 68) + s)

scenes.append({"svg": preheat(), "narration": [
    "하나 더. 커피를 담기 전에 뜨거운 물로 1분쯤 데워 두면, 차가운 안쪽 벽이 처음에 빼앗아 가는 열을 줄일 수 있습니다.",
]})

# 9 마무리
scenes.append({"svg": svg(text(960, 400, "세 가지 기준을 통과한 제품", 72) + text(960, 500, "설명란에 정리해 두었습니다", 56, MUTED, 400)
                          + text(960, 760, "알고 사는 물건", 90, HOT)), "narration": [
    "이 세 가지 기준을 통과한 제품은 설명란에 정리해 두었습니다.",
    "알고 사는 물건이었습니다. 이 영상은 쿠팡 파트너스 활동으로 판매 수익을 배분받는 광고를 포함합니다.",
]})

data = {
    "id": "001-tumbler",
    "title": "텀블러는 왜 커피를 금방 식힐까? 얼음물은 하루 가는데",
    "shorts_hook": "텀블러 열은 몸통이 아니라 여기로 샌다",
    "shorts_cta": "얼음물은 왜 더 오래 가는지, 전체 영상에서 확인하세요.",
    "tags": ["텀블러", "보온병", "생활과학", "텀블러 추천 기준"],
    "scenes": scenes,
    "products": [],  # 쿠팡 파트너스 계정 연결 후 기준 충족 제품 3개를 채움
    "sources": [
        {"claim": "1892년 제임스 듀어 발명, 특허 미출원", "url": "https://en.wikipedia.org/wiki/Vacuum_flask"},
        {"claim": "1904년 부르거·아셴브레너가 테르모스 설립", "url": "https://www.explainthatstuff.com/vacuumflasks.html"},
        {"claim": "열 전달 대부분은 진공이 없는 목·입구에서 발생", "url": "https://en.wikipedia.org/wiki/Vacuum_flask"},
        {"claim": "열은 대부분 마개로 빠져나가며 좁은 목이 손실을 줄임", "url": "https://www.explainthatstuff.com/vacuumflasks.html"},
        {"claim": "진공은 전도·대류를, 은도금 벽면은 복사를 줄임", "url": "https://en.wikipedia.org/wiki/Vacuum_flask"},
    ],
}

Path(__file__).with_name("script_long.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
print("script_long.json 생성")
