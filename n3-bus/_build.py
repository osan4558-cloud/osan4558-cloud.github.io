#!/usr/bin/env python3
"""N버스 — 역할 전용 페이지 생성기

index.html 한 개를 원본으로 두고, 아래 세 주소용 파일을 만든다.
  office/index.html  → https://www.n3solution.co.kr/n3-bus/office/   (사무실 PC 전용)
  admin/index.html   → https://www.n3solution.co.kr/n3-bus/admin/    (관리자 폰 전용)
  driver/index.html  → https://www.n3solution.co.kr/n3-bus/driver/   (기사님 폰 전용)

index.html 을 고친 뒤에는 반드시 `python3 n3-bus/_build.py` 를 다시 실행한다.
(세 파일은 <html data-role>, <title>, <meta description> 만 다르고 나머지는 같다.)
"""
import json
import re
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "index.html"

# 🎨 앱 아이콘 — 2026-12-23 흰 바탕 정면 버스 'N버스' 아이콘(원형 마스크 안전영역) 한 벌을
#    네 역할이 같이 쓴다. 홈 화면에서는 매니페스트의 name/short_name 이 앱 이름이 된다.
#    ?v=nbus4 — 아이콘을 바꿀 때마다 올려 브라우저·홈 화면(PWA) 캐시를 바로 갱신한다.
ICON_V = "nbus4"
ICONS = [
    {"src": f"/n3-bus/icons/icon-192.png?v={ICON_V}", "sizes": "192x192", "type": "image/png", "purpose": "any"},
    {"src": f"/n3-bus/icons/icon-192.png?v={ICON_V}", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
    {"src": f"/n3-bus/icons/icon-512.png?v={ICON_V}", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    {"src": f"/n3-bus/icons/icon-512.png?v={ICON_V}", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
]

ROLES = {
    "office": (
        "N버스 · 사무실",
        "N버스 사무실 PC 전용 — 배차 입력·수정과 현재 운행 현황 · 노무·세무 2027년 기준(4대보험·원천세·급여명세서)",
        "pc",
    ),
    "admin": (
        "N버스 · 관리자",
        "N버스 관리자 스마트폰 전용 — 현장 배차 확인·상태 변경 · 2027년 기준 급여·세무 조회",
        "mobile",
    ),
    "driver": (
        "N버스 · 기사님",
        "N버스 기사님 스마트폰 전용 — 내 배차·출발지/경유지/도착지/회차지·손님 연락처·위치 공유 · 2027년 기준 4대보험·원천세 공제 급여명세서",
        "driver",
    ),
}

# 기사님 화면(/driver/)에서는 사무실·관리자 전용 화면(매출현황·회계장부·기사별 급여·세무노무)을
# 파일에서 아예 빼고 만든다 — 화면(DOM)에도 스타일(CSS)에도 남기지 않는다.
STRIP_FOR_DRIVER = [
    # 📍 고정배차 위치현황 — 사무실·관리자 전용 단추와 창은 기사님 파일에는 만들지 않는다
    (r"<!-- \u26d4 GEOBTN -->.*?<!-- /GEOBTN -->", ""),
    (r"<!-- \u26d4 GEOUI -->.*?<!-- /GEOUI -->", ""),
    (r"<!-- \u26d4 PAYBTN -->.*?<!-- /PAYBTN -->", ""),
    (r"<!-- \u26d4 PAYUI -->.*?<!-- /PAYUI -->", ""),
    (r"/\* \u26d4 PAYCSS \*/.*?/\* /PAYCSS \*/", ""),
    # 🧾 세무·노무 — 헤더 단추 · 창(급여명세서 인쇄 미리보기 포함) · 스타일 · 계산 코드
    (r"<!-- \u26d4 TAXBTN -->.*?<!-- /TAXBTN -->", ""),
    (r"<!-- \u26d4 TAXUI -->.*?<!-- /TAXUI -->", ""),
    (r"/\* \u26d4 TAXCSS \*/.*?/\* /TAXCss \*/", ""),
    (r"/\* \u26d4 TAXJS \*/.*?/\* /TAXJS \*/", ""),
    # 🧾 지입기사 정산 — 사무실·관리자 전용 요약·단추·창은 기사님 파일에서 아예 뺀다
    #    (기사님은 💰 지입정산 시트에서 본인 정산만 본다)
    (r"<!-- \u26d4 JIPUI -->.*?<!-- /JIPUI -->", ""),
]

# 사무실 PC 화면(/office/)과 관리자 폰(/admin/) 모두 머리의 📊 매출현황·기사별 급여 단추를
# 그대로 둔다 — 2026-12-08 사용자 요청으로 엑셀 자료실의 정산 단추는 빼고 머리 단추만 쓴다.

HEAD_RE = re.compile(r'<html lang="ko" data-view="(pc|mobile|driver)" data-role="(auto|office|admin|driver)">')
APPLE_TITLE_RE = re.compile(r'<meta name="apple-mobile-web-app-title" content="[^"]*">')


def manifest(name: str, desc: str) -> str:
    return json.dumps(
        {
            "name": name,
            "short_name": name,
            "description": desc,
            "lang": "ko",
            "start_url": "./",
            "scope": "./",
            "display": "standalone",
            "theme_color": "#312E81",
            "background_color": "#0F172A",
            "icons": ICONS,
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    if not HEAD_RE.search(src):
        raise SystemExit("index.html 의 <html ...> 태그를 찾지 못했습니다.")

    for role, (title, desc, view) in ROLES.items():
        html = HEAD_RE.sub(
            f'<html lang="ko" data-view="{view}" data-role="{role}">', src, count=1
        )
        html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
        html = re.sub(
            r'<meta name="description" content="[^"]*">',
            f'<meta name="description" content="{desc}">',
            html,
            count=1,
        )
        html = APPLE_TITLE_RE.sub(
            f'<meta name="apple-mobile-web-app-title" content="{title}">', html, count=1
        )
        if role == "driver":
            for pat, rep in STRIP_FOR_DRIVER:
                html = re.sub(pat, rep, html, flags=re.S)
        out = BASE / role
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(html, encoding="utf-8")
        (out / "manifest.webmanifest").write_text(manifest(title, desc), encoding="utf-8")
        print(f"{role}/index.html  {len(html):,} bytes  + manifest.webmanifest")

    # 루트(/n3-bus/) 매니페스트 — 사무실·관리자·기사님 어느 화면으로도 들어가는 입구 페이지
    root_name = "N버스"
    root_desc = "N버스 사무실·관리자·기사님 배차 관제 — 구글 시트 공용 장부와 실시간 연동, 노무·세무 2027년 기준(최저임금·4대보험·원천세)"
    (BASE / "manifest.webmanifest").write_text(manifest(root_name, root_desc), encoding="utf-8")
    print("manifest.webmanifest  (루트 · N버스)")


if __name__ == "__main__":
    main()
