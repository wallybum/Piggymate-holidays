# piggymate-holidays

Piggymate(돈메이트) 앱이 받아 가는 대한민국 공휴일 자료.

- `kr.json`: 쉬는 날 목록. 대체공휴일, 임시공휴일, 선거일이 들어 있다. 날마다 한국 시간 오전 6시에 [한국천문연구원 특일 정보](https://www.data.go.kr/tcs/dss/selectApiDataDetailView.do?publicDataPk=15012690)로 올해와 내년을 고친다.
- `manual.json`: 급할 때 손으로 적는 날. 자동 갱신이 지우지 않는다. `{"holidays": {"2027-10-08": "임시공휴일"}}`
- 인증키는 저장소 Secrets의 `DATA_GO_KR_KEY`.

손으로 돌리기: `DATA_GO_KR_KEY='키' python3 scripts/update_holidays.py`
