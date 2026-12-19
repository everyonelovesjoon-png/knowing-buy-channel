# 알고 사는 물건 — 유튜브 자동 제작 파이프라인

생활 사물의 과학·역사를 풀고, 고르는 기준을 통과한 제품을 쿠팡 파트너스로 연결하는 채널의 제작 자동화입니다.
회사 PC 없이 GitHub Actions(클라우드)에서만 돌아갑니다.

## 매주 자동으로 일어나는 일 (월요일 03:00 KST)

1. `topics/queue.yaml` 맨 위 주제 7개(하루 1편 분량)를 꺼냄
2. Claude가 웹 검색으로 원리·역사·반전·고르는 기준을 조사 (출처 2곳 이상 확인 안 된 주장은 제외)
3. 40~50초 쇼츠 대본 → 장면 일러스트(OpenAI 이미지 API = ChatGPT 이미지) → 음성(edge-tts) → 세로 1080x1920 렌더
4. 쿠팡 파트너스 API로 기준 충족 제품 최대 3개를 골라 '제품 정리' 페이지(`docs/index.html`)에 추가
5. 유튜브에 **비공개**로 업로드. 사람은 유튜브 스튜디오 앱에서 보고 공개(또는 요일별 예약) 전환만 함

쇼츠는 설명란·댓글 링크가 눌리지 않아서, 채널 프로필 링크 하나를 '제품 정리' 페이지로 걸어 둡니다.
이 페이지는 GitHub Pages(Settings > Pages > main 브랜치 /docs)로 공개합니다. 무료로 쓰려면 저장소가 공개여야 합니다(키는 Secrets에 있어 코드에 없음).
6. 대본·조사 메모·출처는 저장소에 기록, 결과 요약은 Actions 실행 화면에 표시

## 대가성 표시 (공정위 추천·보증 심사지침)

- 화면 우상단 상시: `광고 · 쿠팡 파트너스 활동으로 판매 수익을 배분받습니다`
- 시작·끝 음성 고지, 제목 앞 `[광고]`, 설명란 첫 줄 쿠팡 고지 문구
- 문구는 `pipeline/style.py` 한 곳에서만 관리

## 처음 한 번 설정 (GitHub 저장소 > Settings > Secrets and variables > Actions)

| Secret | 어디서 받나 |
| --- | --- |
| `ANTHROPIC_API_KEY` | console.anthropic.com > API Keys |
| `OPENAI_API_KEY` | platform.openai.com > API keys (ChatGPT 구독과 별도, 선불 충전) |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET` | Google Cloud 콘솔 > YouTube Data API v3 사용 설정 > OAuth 클라이언트 ID(웹 애플리케이션), 리디렉션 URI `https://developers.google.com/oauthplayground` |
| `YT_REFRESH_TOKEN` | OAuth Playground(설정에서 내 클라이언트 ID 사용) > 범위 `youtube.upload`, `youtube.force-ssl` 승인 > 토큰 교환 |
| `COUPANG_ACCESS_KEY`, `COUPANG_SECRET_KEY` | 쿠팡 파트너스 가입·채널 등록 후 Open API 키 발급 (사용 조건 확인 필요) |

키가 없는 단계는 건너뜁니다. 유튜브 키가 없으면 업로드 없이 영상만 Actions 결과물(7일 보관)로 남습니다.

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
