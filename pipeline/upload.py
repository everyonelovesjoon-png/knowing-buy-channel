"""완성 영상을 유튜브에 '비공개'로 올린다. 공개 전환은 사람이 스튜디오 앱에서.

필요: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (GitHub Secrets)
참고: 감사(audit)를 받지 않은 API 프로젝트로 올린 영상은 비공개로 고정될 수 있음.
"""
import json
import os
import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from . import style


def client():
    creds = Credentials(
        None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube.force-ssl"])
    return build("youtube", "v3", credentials=creds)


def description(data):
    lines = [style.DESCRIPTION_FIRST_LINE, ""]
    if data.get("products"):
        lines.append("▼ 영상 속 기준을 통과한 제품")
        lines += [f"- {p['name']}\n  {p['url']}" for p in data["products"]]
        lines.append("")
    if data.get("criteria"):
        lines.append("▼ 고르는 기준")
        lines += [f"{i}. {c}" for i, c in enumerate(data["criteria"], 1)]
        lines.append("")
    lines.append("▼ 참고 자료")
    lines += [f"- {s['claim']}: {s['url']}" for s in data.get("sources", [])]
    return "\n".join(lines)[:4900]


def upload(ep: Path):
    data = json.loads((ep / "script.json").read_text())
    yt = client()
    out = {}
    for kind, file, title in [
        ("long", "final.mp4", f"[광고] {data['title']}"),
        ("short", "shorts.mp4", f"[광고] {data['shorts_hook']} #Shorts"),
    ]:
        if not (ep / file).exists():
            continue
        body = {
            "snippet": {"title": title[:100], "description": description(data),
                        "tags": data.get("tags", []), "categoryId": "28", "defaultLanguage": "ko"},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": False},
        }
        req = yt.videos().insert(part="snippet,status", body=body,
                                 media_body=MediaFileUpload(str(ep / file), resumable=True))
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
        vid = resp["id"]
        out[kind] = f"https://studio.youtube.com/video/{vid}/edit"
        if kind == "long" and (ep / "final.srt").exists():
            yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "ko", "name": "한국어"}},
                                 media_body=MediaFileUpload(str(ep / "final.srt"))).execute()
    (ep / "uploaded.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    print(upload(Path(sys.argv[1])))
