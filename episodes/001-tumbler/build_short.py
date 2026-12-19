"""파일럿 쇼츠 대본 (이후 편은 pipeline/script_gen.py가 자동 생성)."""
import json
from pathlib import Path

scenes = [
    {"big": "같은 텀블러, 다른 결과",
     "image_prompt": "Two identical stainless steel tumblers side by side on a kitchen counter: the left one frosty with ice water and a cool blue glow, the right one with coffee whose steam is fading, subtle sense of time passing",
     "narration": ["얼음물은 저녁까지 차가운데, 커피는 점심이면 미지근하죠?", "같은 텀블러인데 왜 그럴까요?"]},
    {"big": "범인은 뚜껑",
     "image_prompt": "Cutaway cross-section of a vacuum insulated tumbler showing double steel walls with an empty vacuum gap, hot coffee inside, glowing orange heat wisps escaping only through the lid and neck at the top",
     "narration": ["보온병은 벽 두 겹 사이를 진공으로 만들어 열을 막습니다.", "그런데 진공이 없는 곳이 있어요. 바로 입구와 뚜껑. 열은 대부분 여기로 샙니다."]},
    {"big": "온도 차이가 3배",
     "image_prompt": "A steaming hot coffee cup at the top of a steep orange slope and a glass of ice water on a gentle blue slope, metaphor for how fast heat flows, playful editorial style",
     "narration": ["실내가 20도라면 커피는 60도 차이, 얼음물은 20도 차이.", "차이가 클수록 열은 빨리 움직입니다."]},
    {"big": "얼음의 버티기",
     "image_prompt": "Close-up of ice cubes slowly melting in water, tiny orange heat particles being absorbed into the ice, cool blue tones",
     "narration": ["게다가 얼음은 녹는 동안 열을 흡수해서, 물을 0도 근처에 붙잡아 둡니다."]},
    {"big": "고를 땐 이 3가지",
     "image_prompt": "Close-up of a premium tumbler lid with a thick insulated double-layer cap and silicone seal, a narrow mouth opening, a large capacity body beside it, product-detail style",
     "narration": ["그래서 고를 땐 뚜껑까지 단열인지, 입구가 좁은지, 용량이 넉넉한지 보세요."]},
    {"big": "기준 통과 제품은?",
     "image_prompt": "Three unbranded stainless steel tumblers of different colors lined up neatly on a light wooden shelf, warm morning light",
     "narration": ["기준을 통과한 제품은 프로필 링크에 정리해 뒀어요.", "이 영상은 쿠팡 파트너스 활동으로 수익을 배분받는 광고입니다."]},
]
data = {
    "id": "001-tumbler",
    "title": "텀블러가 커피를 금방 식히는 이유 #Shorts",
    "cta": "프로필 링크에서 제품 보기",
    "tags": ["텀블러", "보온병", "생활과학", "텀블러추천"],
    "criteria": ["뚜껑까지 단열(이중 구조·단열재)", "좁은 입구", "넉넉한 용량"],
    "scenes": scenes,
    "products": [],
    "sources": json.loads(Path(__file__).with_name("script_long.json").read_text())["sources"],
}
Path(__file__).with_name("script.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
print("script.json(쇼츠) 생성")
