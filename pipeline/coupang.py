"""쿠팡 파트너스 Open API 상품 검색 (HMAC 서명).

필요: COUPANG_ACCESS_KEY, COUPANG_SECRET_KEY (GitHub Secrets). 없으면 빈 목록을 돌려준다.
API 사용 조건·호출 한도는 파트너스 계정에서 확인 필요.
"""
import hashlib
import hmac
import os
import time
import urllib.parse

import requests

DOMAIN = "https://api-gateway.coupang.com"
PATH = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/search"


def _auth(method, path, query):
    signed = time.strftime("%y%m%dT%H%M%SZ", time.gmtime())
    msg = signed + method + path + query
    sig = hmac.new(os.environ["COUPANG_SECRET_KEY"].encode(), msg.encode(), hashlib.sha256).hexdigest()
    return (f"CEA algorithm=HmacSHA256, access-key={os.environ['COUPANG_ACCESS_KEY']}, "
            f"signed-date={signed}, signature={sig}")


def search(keyword: str, limit: int = 20) -> list:
    if not os.environ.get("COUPANG_ACCESS_KEY"):
        return []
    query = urllib.parse.urlencode({"keyword": keyword, "limit": limit})
    r = requests.get(f"{DOMAIN}{PATH}?{query}",
                     headers={"Authorization": _auth("GET", PATH, query)}, timeout=30)
    r.raise_for_status()
    return r.json().get("data", {}).get("productData", [])
