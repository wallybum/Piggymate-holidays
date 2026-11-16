#!/usr/bin/env python3
"""한국천문연구원 특일정보에서 공휴일을 받아 kr.json을 고친다.

올해와 내년을 받아 그 해의 내용을 통째로 바꾼다(특일정보는 내년까지만 준다).
받지 못한 해는 그대로 둔다. manual.json에 손으로 적은 날은 늘 합친다.
인증키는 환경변수 DATA_GO_KR_KEY로 받는다.
"""

import datetime
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request

ENDPOINT = "https://apis.data.go.kr/B090041/openapi/service/SpcdeInfoService/getRestDeInfo"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "kr.json"
MANUAL = ROOT / "manual.json"


def fetch_month(key, year, month):
    query = urllib.parse.urlencode(
        {"serviceKey": key, "solYear": year, "solMonth": f"{month:02d}", "numOfRows": 100, "_type": "json"}
    )
    with urllib.request.urlopen(f"{ENDPOINT}?{query}", timeout=30) as response:
        return parse(json.load(response))


def parse(payload):
    """응답에서 쉬는 날만 {"2026-01-01": "새해"} 꼴로 뽑는다."""
    header = payload["response"]["header"]
    if header["resultCode"] != "00":
        raise RuntimeError(f"특일정보 오류: {header}")
    items = payload["response"]["body"].get("items") or {}
    rows = items.get("item", []) if isinstance(items, dict) else []
    if isinstance(rows, dict):  # 한 건이면 목록이 아니라 한 개로 온다.
        rows = [rows]
    holidays = {}
    for row in rows:
        if row.get("isHoliday") != "Y":
            continue
        day = str(row["locdate"])
        date = f"{day[:4]}-{day[4:6]}-{day[6:]}"
        name = str(row["dateName"]).strip()
        # 어린이날과 부처님오신날처럼 같은 날에 둘이 겹치면 이름을 잇는다.
        holidays[date] = f"{holidays[date]}, {name}" if date in holidays and name not in holidays[date] else name
    return holidays


def fetch_year(key, year):
    holidays = {}
    for month in range(1, 13):
        holidays.update(fetch_month(key, year, month))
    return holidays


def merged(existing, fetched_by_year, manual):
    """받은 해는 통째로 바꾸고, 받지 못했거나 비어 온 해는 그대로 둔다."""
    result = dict(existing)
    for year, holidays in fetched_by_year.items():
        if not holidays:
            continue
        result = {date: name for date, name in result.items() if not date.startswith(f"{year}-")}
        result.update(holidays)
    for date, name in manual.items():
        result.setdefault(date, name)
    return dict(sorted(result.items()))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))["holidays"] if path.exists() else {}


def main():
    key = os.environ.get("DATA_GO_KR_KEY")
    if not key:
        sys.exit("DATA_GO_KR_KEY가 없습니다.")
    this_year = datetime.date.today().year
    fetched = {year: fetch_year(key, year) for year in (this_year, this_year + 1)}
    holidays = merged(read(OUTPUT), fetched, read(MANUAL))
    OUTPUT.write_text(json.dumps({"holidays": holidays}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(holidays)}일 적음")


if __name__ == "__main__":
    main()
