# 알고 사는 물건 — 유튜브 자동 제작 파이프라인

생활 사물의 과학·역사를 풀고, 고르는 기준을 통과한 제품을 쿠팡 파트너스로 연결하는 채널의 제작 자동화입니다.
회사 PC 없이 GitHub Actions(클라우드)에서만 돌아갑니다.

## 매주 돌아가는 방식 (2026-12-19 변경)

API 키 없이 **Claude 예약 세션 + 회사 PC 크롬**으로 돌립니다. 자세한 순서는 `WEEKLY.md`.

1. 주제 7개 → Claude가 직접 조사·대본 작성 (25~35초, 장면 4개)
2. ChatGPT 웹에서 장면 이미지 생성(크롬 제어) → 클라우드 컨테이너에서 음성·렌더
3. `outbox/`로 내보내기(매일 19:00 KST 공개 시각 배정) → 상준 승인(주 1회 10분)
4. 유튜브 스튜디오에서 크롬으로 7편 **예약 공개** 업로드 → '제품 정리' 페이지(GitHub Pages `/docs`) 갱신

쇼츠는 설명란·댓글 링크가 눌리지 않아서, 채널 프로필 링크 하나를 '제품 정리' 페이지로 걸어 둡니다.
`outbox/`의 영상은 공개 저장소라 공개 전에도 주소를 아는 사람은 볼 수 있습니다(유튜브 공개는 예약 시각).

## 대가성 표시 (공정위 추천·보증 심사지침)

- 화면 우상단 상시: `광고 · 쿠팡 파트너스 활동으로 판매 수익을 배분받습니다`
- 시작·끝 음성 고지, 제목 앞 `[광고]`, 설명란 첫 줄 쿠팡 고지 문구
- 문구는 `pipeline/style.py` 한 곳에서만 관리

## 처음 한 번 설정

- Settings > Pages: Branch `main`, 폴더 `/docs`
- 쿠팡 파트너스 가입 후 제품 링크는 크롬으로 파트너스 사이트에서 생성(키 불필요)
- 예비 경로(API): `pipeline/script_gen.py`, `pipeline/images.py`, `pipeline/upload.py`는 키를 넣으면 Actions에서도 동작

## 수동 실행

Actions > weekly-episodes > Run workflow (편 수 입력). 휴대폰 GitHub 앱에서도 됩니다.
편 수에 `0`을 넣으면 파일럿(텀블러)만 이미지 포함으로 다시 렌더해 결과물로 남깁니다.

## 비용 (추정)

- GitHub Actions: 개인 무료 계정 월 $12 제공분 안(예상 월 250분 내외). 초과 시 결제 수단이 없으면 멈추기만 함
- Claude API(Opus 5.5): 쇼츠 편당 약 $0.4 → 월 30편 약 $12
- 이미지(gpt-image-1.5, 세로, medium): 장당 약 $0.05 × 편당 6장 → 월 30편 약 $9
- 음성: edge-tts 무료(비공식 엔드포인트라 막히면 유료 TTS로 교체 필요)

## 파일

- `pipeline/style.py` 채널 고정 스타일·대가성 문구
- `pipeline/script_gen.py` 조사·대본·제품 선정 (Claude API)
- `pipeline/shorts.py` 쇼츠 렌더 (일러스트 확대 + 큰 글자 + 자막 + 음성)
- `pipeline/images.py` 장면 일러스트 생성 (OpenAI 이미지 API, 채널 고정 화풍)
- `pipeline/hub.py` 프로필 링크용 제품 정리 페이지
- `pipeline/render.py` 음성·공통 함수 (가로 본편 렌더도 남아 있음)
- `pipeline/upload.py` 유튜브 비공개 업로드
- `pipeline/coupang.py` 쿠팡 파트너스 상품 검색
- `pipeline/run_weekly.py` 주간 배치
- `episodes/001-tumbler/` 파일럿 (쇼츠 대본: `build_short.py`, 예전 가로 본편: `build_long.py`)
