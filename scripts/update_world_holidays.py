#!/usr/bin/env python3
"""한국 밖의 쉬는 날을 나라마다 한 파일(us.json, jp.json, ca.json)로 적는다.

앱은 월급날이 쉬는 날이면 앞의 일하는 날로 당기는 데 쓰므로, 은행이 쉬는 날을 적는다.
- 미국: 연방준비제도 휴일. 일요일이면 월요일에 쉬고, 토요일이면 따로 쉬지 않는다(은행은 금요일에 연다).
- 캐나다: 연방 법정 공휴일. 토·일이면 다음 평일에 쉰다. 주마다 따로 쉬는 날은 넣지 않는다.
- 일본: 내각부 국민의 축일 표(대체휴일·국민의 휴일 포함)에 은행 휴업일 12월 31일·1월 2일·3일을 더한다.
  내각부 표는 내년까지만 있어 날마다 다시 받는다. 받지 못하면 있던 파일을 그대로 둔다.
"""

import csv
import datetime
import io
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST_YEAR = 2024
JAPAN_CSV = "https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv"

MON, FRI, SAT, SUN = 0, 4, 5, 6


def nth_weekday(year, month, weekday, n):
    """그 달의 n번째 요일. n이 -1이면 마지막."""
    if n > 0:
        first = datetime.date(year, month, 1)
        return first + datetime.timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))
    last = datetime.date(year + month // 12, month % 12 + 1, 1) - datetime.timedelta(days=1)
    return last - datetime.timedelta(days=(last.weekday() - weekday) % 7)


def easter(year):
    """그레고리력 부활절(익명의 그레고리력 셈법)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return datetime.date(year, month, day)


def united_states(year):
    days = {
        datetime.date(year, 1, 1): "New Year's Day",
        nth_weekday(year, 1, MON, 3): "Martin Luther King Jr. Day",
        nth_weekday(year, 2, MON, 3): "Washington's Birthday",
        nth_weekday(year, 5, MON, -1): "Memorial Day",
        datetime.date(year, 6, 19): "Juneteenth",
        datetime.date(year, 7, 4): "Independence Day",
        nth_weekday(year, 9, MON, 1): "Labor Day",
        nth_weekday(year, 10, MON, 2): "Columbus Day",
        datetime.date(year, 11, 11): "Veterans Day",
        nth_weekday(year, 11, 3, 4): "Thanksgiving Day",
        datetime.date(year, 12, 25): "Christmas Day",
    }
    result = {}
    for day, name in days.items():
        if day.weekday() == SUN:
            result[day + datetime.timedelta(days=1)] = f"{name} (observed)"
        elif day.weekday() != SAT:
            result[day] = name
    return result


def canada(year):
    good_friday = easter(year) - datetime.timedelta(days=2)
    victoria = nth_weekday(year, 5, MON, -1)
    if victoria.day >= 25:  # 5월 25일 앞의 월요일
        victoria -= datetime.timedelta(days=7)
    days = [
        (datetime.date(year, 1, 1), "New Year's Day"),
        (good_friday, "Good Friday"),
        (victoria, "Victoria Day"),
        (datetime.date(year, 7, 1), "Canada Day"),
        (nth_weekday(year, 9, MON, 1), "Labour Day"),
        (datetime.date(year, 9, 30), "National Day for Truth and Reconciliation"),
        (nth_weekday(year, 10, MON, 2), "Thanksgiving"),
        (datetime.date(year, 11, 11), "Remembrance Day"),
        (datetime.date(year, 12, 25), "Christmas Day"),
        (datetime.date(year, 12, 26), "Boxing Day"),
    ]
    result = {}
    for day, name in days:
        if day.weekday() < SAT:
            result[day] = name
            continue
        # 토·일이면 다음 평일. 성탄절과 박싱데이가 함께 밀리면 겹치지 않게 그다음 날로 간다.
        moved = day
        while moved.weekday() >= SAT or moved in result:
            moved += datetime.timedelta(days=1)
        result[moved] = f"{name} (observed)"
    return result


def japan_from_cabinet_office():
    with urllib.request.urlopen(JAPAN_CSV, timeout=30) as response:
        text = response.read().decode("cp932")
    rows = list(csv.reader(io.StringIO(text)))[1:]
    result = {}
    for row in rows:
        if len(row) < 2 or not row[0].strip():
            continue
        day = datetime.datetime.strptime(row[0].strip(), "%Y/%m/%d").date()
        if day.year >= FIRST_YEAR:
            result[day] = row[1].strip()
    return result


def japan_bank_holidays(years):
    result = {}
    for year in years:
        result[datetime.date(year, 1, 2)] = "銀行休業日"
        result[datetime.date(year, 1, 3)] = "銀行休業日"
        result[datetime.date(year, 12, 31)] = "銀行休業日"
    return result


def write(code, days):
    path = ROOT / f"{code}.json"
    holidays = {day.isoformat(): name for day, name in sorted(days.items())}
    path.write_text(json.dumps({"holidays": holidays}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{code}: {len(holidays)}일")


def main():
    this_year = datetime.date.today().year
    years = range(FIRST_YEAR, this_year + 3)

    write("us", {day: name for year in years for day, name in united_states(year).items()})
    write("ca", {day: name for year in years for day, name in canada(year).items()})

    try:
        national = japan_from_cabinet_office()
    except Exception as error:  # 내각부 표를 못 받은 날은 일본 파일을 건드리지 않는다.
        print(f"jp: 받지 못해 그대로 둠 ({error})")
        return
    covered = sorted({day.year for day in national})
    write("jp", {**japan_bank_holidays(covered), **national})


if __name__ == "__main__":
    main()
