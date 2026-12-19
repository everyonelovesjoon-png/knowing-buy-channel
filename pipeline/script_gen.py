"""주제 -> 자료 조사(웹 검색) -> 대본·장면 SVG(script.json) 자동 생성.

사용: python -m pipeline.script_gen "패딩 필파워는 무엇을 재는 숫자일까" episodes/002-padding
필요: ANTHROPIC_API_KEY (GitHub Secrets)
"""
import json
import sys
from pathlib import Path
from typing import List

import anthropic
from pydantic import BaseModel

from . import coupang, style

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()


class Scene(BaseModel):
    narration: List[str]
    svg_body: str
    shorts: bool


class Source(BaseModel):
    claim: str
    url: str


class Episode(BaseModel):
    title: str
    shorts_hook: str
    shorts_cta: str
    tags: List[str]
    criteria: List[str]
    product_keyword: str
    scenes: List[Scene]
    sources: List[Source]


class Pick(BaseModel):
    product_ids: List[str]
    reasons: List[str]


RESEARCH_PROMPT = """유튜브 채널 '알고 사는 물건'의 다음 편 자료를 조사해 주세요.
주제: {topic}

채널 성격: 생활 사물의 과학 원리와 역사를 풀고, 끝에 '고르는 기준' 2~3가지로 마무리하는 한국어 지식 채널.
조사할 것:
1. 이 물건이 작동하는 과학 원리 (정확한 용어와 수치)
2. 발명·발전의 역사 (연도, 인물, 회사)
3. 시청자가 의외라고 느낄 반전 사실 1~2개
4. 구매 시 실제로 성능을 가르는 기준 2~3가지와 그 근거

규칙: 모든 주장에 출처 URL을 붙이세요. 출처를 두 곳 이상에서 확인하지 못한 주장은 '미확인'으로 표시하세요.
건강·의료 효능 주장은 다루지 마세요. 결과는 항목별 메모로 정리하세요."""

SCRIPT_PROMPT = """아래 조사 메모만 근거로 6~9분 분량 영상 대본을 만드세요. '미확인' 주장은 쓰지 마세요.

[구성] 훅(누구나 겪는 의문) → 원리·역사 → 반전·인사이트 → 고르는 기준 2~3개 → 마무리.
- 첫 장면 narration 마지막 문장과 마지막 장면 narration 마지막 문장은 정확히 이 문장: "{disclosure}"
- 마지막 장면은 "기준을 통과한 제품은 설명란에 정리해 두었습니다"로 연결. 특정 제품을 칭찬하거나 써 본 척하지 말 것.
- 장면 8~12개, 장면당 narration 1~4문장, 문장은 짧은 구어체(한 문장 60자 이내).
- 반전 장면 하나만 shorts=true.

[svg_body] 각 장면 그림을 SVG 요소들로만 작성(바깥 <svg> 태그 제외, 캔버스 1920x1080, 배경은 자동).
- 글꼴은 자동 적용. 색은 잉크 {ink}, 보조 {muted}, 뜨거움·강조 {hot}, 차가움 {cold}, 선 {line}만 사용.
- 상단 y=200 근처에 장면 제목 text(68px, bold, text-anchor=middle, x=960) 하나.
- 도식(단면도, 화살표, 비교 막대, 타임라인, 카드)으로 원리를 보여 줄 것. 사진처럼 그리지 말 것. 실존 인물 얼굴 금지.
- 모든 요소는 y 200~1000, x 120~1800 안. 글자는 32px 이상.

[기타] criteria: 고르는 기준(짧게). product_keyword: 쿠팡에서 검색할 한국어 상품 키워드 하나.
sources: 대본에 쓴 주장과 출처 URL.

조사 메모:
{notes}"""


def research(topic: str) -> str:
    messages = [{"role": "user", "content": RESEARCH_PROMPT.format(topic=topic)}]
    for _ in range(6):
        with client.beta.messages.stream(
            model=MODEL, max_tokens=32000,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config={"effort": "high"},
            tools=[{"type": "web_search_20260318", "name": "web_search", "max_uses": 15}],
            messages=messages,
        ) as stream:
            msg = stream.get_final_message()
        if msg.stop_reason == "pause_turn":
            messages.append({"role": "assistant", "content": msg.content})
            continue
        if msg.stop_reason == "refusal":
            raise RuntimeError(f"조사 거절: {msg.stop_details}")
        return "\n".join(b.text for b in msg.content if b.type == "text")
    raise RuntimeError("조사가 끝나지 않았습니다")


def write_script(topic: str, notes: str) -> Episode:
    resp = client.messages.parse(
        model=MODEL, max_tokens=64000,
        output_config={"effort": "high"},
        messages=[{"role": "user", "content": SCRIPT_PROMPT.format(
            disclosure=style.DISCLOSURE_SPOKEN, ink=style.INK, muted=style.MUTED,
            hot=style.HOT, cold=style.COLD, line=style.LINE, notes=notes)}],
        output_format=Episode,
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("대본 생성 거절")
    return resp.parsed_output


def pick_products(ep: Episode) -> list:
    """쿠팡 검색 결과에서 영상 기준을 충족하는 제품 3개를 고른다. 키가 없으면 빈 목록."""
    items = coupang.search(ep.product_keyword, limit=20)
    if not items:
        return []
    resp = client.messages.parse(
        model=MODEL, max_tokens=8000, output_config={"effort": "medium"},
        messages=[{"role": "user", "content":
                   "기준: " + json.dumps(ep.criteria, ensure_ascii=False)
                   + "\n후보(상품명으로만 판단, 확인 안 되는 건 고르지 말 것): "
                   + json.dumps([{"id": str(i["productId"]), "name": i["productName"]} for i in items], ensure_ascii=False)
                   + "\n기준을 가장 잘 충족한다고 상품명에서 확인되는 제품을 최대 3개 고르세요."}],
        output_format=Pick,
    )
    chosen = set(resp.parsed_output.product_ids)
    return [{"name": i["productName"], "url": i["productUrl"]} for i in items if str(i["productId"]) in chosen][:3]


def generate(topic: str, ep_dir: Path):
    ep_dir.mkdir(parents=True, exist_ok=True)
    notes = research(topic)
    (ep_dir / "research.md").write_text(notes)
    ep = write_script(topic, notes)
    data = {
        "id": ep_dir.name, "topic": topic, "title": ep.title,
        "shorts_hook": ep.shorts_hook, "shorts_cta": ep.shorts_cta, "tags": ep.tags,
        "criteria": ep.criteria,
        "scenes": [{"svg": style.svg(s.svg_body), "narration": s.narration, "shorts": s.shorts} for s in ep.scenes],
        "sources": [s.model_dump() for s in ep.sources],
        "products": pick_products(ep),
    }
    (ep_dir / "script.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    return data


if __name__ == "__main__":
    generate(sys.argv[1], Path(sys.argv[2]))
