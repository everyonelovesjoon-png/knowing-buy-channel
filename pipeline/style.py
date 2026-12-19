"""채널 고정 스타일: 색, 글꼴, 대가성 문구. 디자인은 여기서만 바꾼다."""

W, H = 1920, 1080
FONT = "Noto Sans CJK KR"
BG = "#F4EFE6"
INK = "#1F2A2E"
MUTED = "#6B7378"
HOT = "#E2572B"
COLD = "#2F7FB8"
LINE = "#C9C0B2"

CHANNEL_NAME = "알고 사는 물건"
VOICE = "ko-KR-InJoonNeural"

# 공정위 추천·보증 심사지침: 영상 화면에 상시 표시, '광고' 명시, 같은 언어
DISCLOSURE = "광고 · 쿠팡 파트너스 활동으로 판매 수익을 배분받습니다"
DISCLOSURE_SPOKEN = "이 영상은 쿠팡 파트너스 활동으로 판매 수익을 배분받는 광고를 포함합니다."
DISCLOSURE_SPOKEN_SHORT = "이 영상은 쿠팡 파트너스 활동으로 수익을 배분받는 광고입니다."
DESCRIPTION_FIRST_LINE = (
    "[광고] 이 영상은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
)


def svg(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="{FONT}">'
        f'<rect width="{W}" height="{H}" fill="{BG}"/>{body}</svg>'
    )


def text(x, y, s, size=64, color=INK, weight=700, anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>'
    )
