"""장면 일러스트를 OpenAI 이미지 API(ChatGPT 이미지)로 생성.

필요: OPENAI_API_KEY (GitHub Secrets). 비용 추정: gpt-image-1.5, 1024x1536, medium 기준 장당 약 $0.05.
"""
import base64
import os
from pathlib import Path

MODEL = os.environ.get("IMAGE_MODEL", "gpt-image-1.5")
QUALITY = os.environ.get("IMAGE_QUALITY", "medium")

# 채널 고정 화풍: 모든 장면에 붙인다 (디자인 변경은 여기서만)
STYLE = (
    "Vertical 2:3 illustration for a Korean science-explainer YouTube Short. "
    "Clean modern editorial 3D-ish illustration, soft studio lighting, warm off-white background, "
    "accent colors burnt orange (#E2572B) for heat and steel blue (#2F7FB8) for cold. "
    "Subject large and centered in the middle 60% of the frame; keep the top 25% and bottom 20% calm and empty for text overlays. "
    "Absolutely no text, letters, numbers, logos, brand names, watermarks, or real people's faces."
)


def generate(prompt: str, out: Path) -> Path:
    if out.exists():
        return out
    from openai import OpenAI

    r = OpenAI().images.generate(
        model=MODEL, prompt=f"{STYLE}\n\nScene: {prompt}", size="1024x1536", quality=QUALITY, n=1)
    out.write_bytes(base64.b64decode(r.data[0].b64_json))
    return out


def available() -> bool:
    return bool(os.environ.get("OPENAI_API_KEY"))
