# piggymate-holidays

더니머니 앱이 받아 가는 쉬는 날 자료. 앱은 기기 지역에 맞는 파일 하나를 받아 월급날이 쉬는 날이면 앞당기는 데 쓴다.

- `kr.json`: 쉬는 날 목록. 대체공휴일, 임시공휴일, 선거일이 들어 있다. 날마다 한국 시간 오전 6시에 [한국천문연구원 특일 정보](https://www.data.go.kr/tcs/dss/selectApiDataDetailView.do?publicDataPk=15012690)로 올해와 내년을 고친다.
- `us.json`·`jp.json`·`ca.json`: 미국·일본·캐나다의 은행 쉬는 날. `scripts/update_world_holidays.py`가 날마다 다시 적는다. 미국은 연방준비제도 휴일, 캐나다는 연방 법정 공휴일, 일본은 내각부 국민의 축일 표에 은행 휴업일(12/31, 1/2, 1/3)을 더한다. 나라를 더하려면 이 스크립트에 그 나라를 넣고 `<지역 코드 소문자>.json`으로 적으면 앱 업데이트 없이 받아 간다.
- `manual.json`: 급할 때 손으로 적는 날. 자동 갱신이 지우지 않는다. `{"holidays": {"2027-10-08": "임시공휴일"}}`
- 인증키는 저장소 Secrets의 `DATA_GO_KR_KEY`.

손으로 돌리기: `DATA_GO_KR_KEY='키' python3 scripts/update_holidays.py`
