# 주간 실행 절차 (Claude 예약 세션, 회사 PC 크롬 필요)

API 키 없이 돌리는 기본 경로. 매주 1회, 회사 PC가 켜져 있는 평일 오전에 실행.

1. **주제**: `topics/queue.yaml`의 todo 맨 위 7개. 모자라면 생활 사물 주제를 보충(재테크·주식·코인·자격증 제외).
2. **대본(세션이 직접 작성)**: 주제마다 웹 검색으로 원리·역사를 조사하고, 출처 2곳 이상으로 확인된 내용만 쓴다.
   `episodes/NNN-slug/script.json`을 `pipeline/script_gen.py`의 SCRIPT_PROMPT 규칙대로 작성: 기본 27초 안팎·최대 45초, 장면 4개(최대 5개, 훅→반전→기준→마무리),
   마지막 장면 narration 고정 2문장, big 12자 이내, image_prompt 영어, title 40자 이내 + #Shorts, sources 필수.
3. **이미지(크롬)**: chatgpt.com 새 대화 1개에서 장면마다 "Create an image. Portrait 2:3 …" + `pipeline/images.py`의 STYLE + 장면 image_prompt.
   완료 판정은 마지막 1024x1536 img의 src가 바뀌고 stop-button이 없을 때. 옮기기: 오버레이에 css 1024px로 위/아래 절반 표시 →
   마우스를 치우고 zoom(scale 1, save_to_disk) 두 번 → `python3 tools/stitch_halves.py top.png bottom.png episodes/<id>/build_shorts/img0N.png`.
   글자·로고가 보이면 1회 재생성.
4. **렌더**: `python3 -m pipeline.shorts episodes/<id>` (edge-tts, 컨테이너에서는 certifi에 프록시 CA 추가 필요). 장면별 프레임 점검.
5. **내보내기**: `python3 -m pipeline.outbox episodes/<id> ...` → `outbox/`에 mp4·메타, 내일부터 매일 18:00 KST 예약 시각 배정. 커밋·푸시.
6. **승인(상준, 주 1회 10분)**: 7편 영상과 제목·공개 시각 표를 스레드에 올리고 OK를 받는다. OK 전에는 업로드하지 않는다.
7. **업로드(크롬, 유튜브 스튜디오)**: 편마다
   - studio.youtube.com 대시보드 > '동영상 업로드' 버튼으로 업로드 창을 **먼저** 연다
   - javascript_tool에 `tools/studio_upload.js` 내용을 붙여 실행(원격 스크립트 eval 금지) 후 `await __ytLoad(meta.video_url, '<id>.mp4')`.
     입력은 `ytcp-uploads-dialog input[type=file]`. 스튜디오에서 raw.githubusercontent.com fetch는 허용됨(12-19 확인). 막히면 `__ytRelay(meta.relay_url)`
   - 제목(ctrl+a 후 입력)·설명 입력, '아니요, 아동용이 아닙니다', 자세히 보기 > 유료 프로모션 '예', AI 사용 '예'(ChatGPT 이미지·AI 음성)
   - 공개 상태 > 예약 > meta.publish_at_kst 입력 > 예약
   - 한 편씩 사람 속도로 진행, 편 사이에 잠깐 대기
8. **허브 갱신**: `data/hub.json`에 편(제목·공개 시각·분류·검색어·기준·제품 링크) 추가 → `python3 -m pipeline.hub`로 `docs/index.html`·썸네일 생성 후 푸시. 같은 index.html·img/를 samulhaebusil/samulhaebusil.github.io 저장소(새 주소 samulhaebusil.github.io)에도 복사·푸시. 공개 전 편은 페이지에서 자동으로 숨김(?all=1 미리보기). queue.yaml done 이동.
9. **보고**: 스레드에 예약 목록(날짜·제목)과 막힌 점 한 줄.
