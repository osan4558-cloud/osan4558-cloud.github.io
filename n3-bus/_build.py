#!/usr/bin/env python3
"""N3 버스 — 역할 전용 페이지 생성기

index.html 한 개를 원본으로 두고, 아래 세 주소용 파일을 만든다.
  office/index.html  → https://www.n3solution.co.kr/n3-bus/office/   (사무실 PC 전용)
  admin/index.html   → https://www.n3solution.co.kr/n3-bus/admin/    (관리자 폰 전용)
  driver/index.html  → https://www.n3solution.co.kr/n3-bus/driver/   (기사님 폰 전용)

index.html 을 고친 뒤에는 반드시 `python3 n3-bus/_build.py` 를 다시 실행한다.
(세 파일은 <html data-role>, <title>, <meta description> 만 다르고 나머지는 같다.)
"""
import re
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
SRC = BASE / "index.html"

ROLES = {
    "office": (
        "N3 버스 · 사무실",
        "N3 버스 사무실 PC 전용 — 배차 입력·수정과 현재 운행 현황",
        "pc",
    ),
    "admin": (
        "N3 버스 · 관리자",
        "N3 버스 관리자 스마트폰 전용 — 현장 배차 확인·상태 변경",
        "mobile",
    ),
    "driver": (
        "N3 버스 · 기사님",
        "N3 버스 기사님 스마트폰 전용 — 내 배차·출발지/경유지/도착지/회차지·손님 연락처·위치 공유",
        "driver",
    ),
}

# 기사님 화면(/driver/)에서는 사무실·관리자 전용 화면(매출현황·회계장부·기사별 급여)을
# 파일에서 아예 빼고 만든다 — 화면(DOM)에도 스타일(CSS)에도 남기지 않는다.
STRIP_FOR_DRIVER = [
    (r"<!-- \u26d4 PAYBTN -->.*?<!-- /PAYBTN -->", ""),
    (r"<!-- \u26d4 PAYUI -->.*?<!-- /PAYUI -->", ""),
    (r"/\* \u26d4 PAYCSS \*/.*?/\* /PAYCSS \*/", ""),
]

# 사무실 PC 화면(/office/)에서는 상단 머리의 📊 매출현황 단추를 뺀다 — 매출현황은
# 아래 '엑셀 자료실'의 매출현황 · 기사별 급여 단추로만 연다(2026-12-08 지시).
# 관리자 폰 화면(/admin/)에는 그 단추가 있어야 하므로 admin 에서는 남긴다.
STRIP_FOR_OFFICE = [
    (r"<!-- \u26d4 HDRPAY -->.*?<!-- /HDRPAY -->", ""),
]

HEAD_RE = re.compile(r'<html lang="ko" data-view="(pc|mobile|driver)" data-role="(auto|office|admin|driver)">')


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
        if role == "driver":
            for pat, rep in STRIP_FOR_DRIVER:
                html = re.sub(pat, rep, html, count=1, flags=re.S)
        if role == "office":
            for pat, rep in STRIP_FOR_OFFICE:
                html = re.sub(pat, rep, html, count=1, flags=re.S)
        out = BASE / role
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(html, encoding="utf-8")
        print(f"{role}/index.html  {len(html):,} bytes")


if __name__ == "__main__":
    main()
