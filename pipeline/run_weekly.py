"""주간 배치: 주제 대기열에서 N개를 꺼내 조사 -> 쇼츠 대본 -> 이미지·렌더 -> 비공개 업로드 -> 제품 페이지 갱신."""
import os
import re
import sys
import traceback
from pathlib import Path

import yaml

from . import hub, script_gen, shorts, upload

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "topics" / "queue.yaml"


def slug(n, topic):
    return f"{n:03d}-" + re.sub(r"[^0-9a-zA-Z가-힣]+", "-", topic)[:30].strip("-")


def main(count=int(os.environ.get("EPISODES_PER_RUN", 7))):
    q = yaml.safe_load(QUEUE.read_text())
    done = len(list((ROOT / "episodes").iterdir()))
    report = []
    for _ in range(count):
        if not q["todo"]:
            report.append("대기열이 비었습니다. topics/queue.yaml에 주제를 추가하세요.")
            break
        topic = q["todo"].pop(0)
        done += 1
        ep = ROOT / "episodes" / slug(done, topic)
        try:
            script_gen.generate(topic, ep)
            shorts.render(ep)
            links = upload.upload(ep) if os.environ.get("YT_REFRESH_TOKEN") else {"note": "유튜브 미연결: 업로드 생략"}
            q.setdefault("done", []).append(topic)
            report.append(f"성공: {topic} {links}")
        except Exception:
            q.setdefault("failed", []).append(topic)
            report.append(f"실패: {topic}\n{traceback.format_exc()[-1500:]}")
    hub.build()
    QUEUE.write_text(yaml.safe_dump(q, allow_unicode=True, sort_keys=False))
    summary = "\n\n".join(report)
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text("## 주간 제작 결과\n\n" + summary)
    if any(r.startswith("실패") for r in report):
        sys.exit(1)


if __name__ == "__main__":
    main()
