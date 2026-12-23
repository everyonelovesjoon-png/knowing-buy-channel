"""렌더한 쇼츠를 크롬 업로드용으로 내보낸다 (outbox/<id>.mp4 + <id>.json).

유튜브 업로드는 API가 아니라 주간 Claude 세션이 크롬으로 유튜브 스튜디오에서 '예약 공개'로 한다.
브라우저는 저장소의 공개 주소(raw)에서 영상을 받아 업로드 창에 넣는다 (tools/studio_upload.js).
"""
import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .upload import description

REPO = "everyonelovesjoon-png/knowing-buy-channel"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/outbox"
PAGES = f"https://{REPO.split('/')[0]}.github.io/{REPO.split('/')[1]}"
KST = timezone(timedelta(hours=9))
PUBLISH_HOUR = 18  # 매일 18:00 KST 공개 (12-23 상준 결정: 퇴근 시간)


def slots(n, start=None):
    """내일부터 하루 1편씩 공개 시각(KST)."""
    d = (start or datetime.now(KST)).date() + timedelta(days=1)
    return [datetime(d.year, d.month, d.day, PUBLISH_HOUR, tzinfo=KST) + timedelta(days=i) for i in range(n)]


def export(eps, start=None):
    out = Path("outbox")
    out.mkdir(exist_ok=True)
    items = []
    for ep, when in zip(eps, slots(len(eps), start)):
        data = json.loads((ep / "script.json").read_text())
        eid = data["id"]
        shutil.copy(ep / "short.mp4", out / f"{eid}.mp4")
        cover = ep / "cover.jpg"
        if cover.exists():
            shutil.copy(cover, out / f"{eid}.jpg")
        meta = {
            "id": eid,
            "title": data["title"][:100],
            "description": description(data),
            "tags": data.get("tags", []),
            "publish_at_kst": when.strftime("%Y-%m-%d %H:%M"),
            "made_for_kids": False,
            "paid_promotion": True,  # 스튜디오 '유료 프로모션 포함' 체크
            "video_url": f"{RAW}/{eid}.mp4",
            "relay_url": f"{PAGES}/relay/?v={eid}",
            "cover_url": f"{RAW}/{eid}.jpg" if cover.exists() else None,
        }
        (out / f"{eid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
        items.append(meta)
    (out / "batch.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
    return items


if __name__ == "__main__":
    for m in export([Path(p) for p in sys.argv[1:]]):
        print(m["publish_at_kst"], m["title"])
