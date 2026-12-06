# 일본여행 언제갈까?

일본 여행을 준비하는 한국인이 여행 예정 월의 방문 시기, 지역별 숙박 수요와 취향에 맞는 후보지를 탐색하는 [공개 대시보드](https://jnto-visitor-seasons.streamlit.app/)입니다.

| 자료 | 기간 · 집계 기준 |
|---|---|
| [일본정부관광국 JNTO](https://www.jnto.go.jp/statistics/data/visitors-statistics/) | 2023–2025년 월별 방일 방문 연인원(명). 관광·상용 등을 포함하며, 공식 전체와 38개 국가·지역을 구분합니다. 월별 합계와 연간 누계 117건이 일치합니다. |
| [일본 관광청 숙박여행통계조사](https://www.mlit.go.jp/kankocho/tokei_hakusyo/shukuhakutokei.html) | 2023–2025년 확정치. 제2·8표는 전 시설 규모의 숙박 연인원(인박)·객실 가동률, 참고 제1표는 종업원 10명 이상 시설의 국적별 인박입니다. 지역 분포의 분모는 같은 국적·기간·시설 범위의 공식 전국값입니다. 원표 반올림 차이와 표준오차 주석을 보존합니다. |
| [일본 기상청 기후 평년값 다운로드](https://www.data.jma.go.jp/stats/data/mdrr/normal/index.html) | AMeDAS 월별 평년값 제5판, 1991–2020년. 47개 도도부현 대표 관측소 각 1곳 × 12개월. 월평균 기온(℃), 월 강수량(mm), 월 일조시간(h). [영문 주요 관측소 표](https://www.data.jma.go.jp/stats/data/en/normal/normal.html). |

## 추천 기준

1. 지역별·연도별로 (월 숙박 인박 ÷ 그달 일수) ÷ (공식 연간 인박 ÷ 그해 일수) × 100을 계산합니다. 100은 해당 지역의 그해 일평균입니다. 12개월이 불완전하거나 연간 분모가 0이면 지수는 결측입니다.
2. 선택 월의 2023·2024·2025년 집중 지수, 숙박 인박, 객실 가동률을 각각 산술평균합니다. 세 해의 자료가 모두 있는 지역만 비교합니다.
3. ‘숙박 수요가 상대적으로 낮은 지역’은 집중 지수와 가동률이 낮은 순, ‘숙박 수요가 높은 지역’은 인박과 가동률이 높은 순으로 우대합니다. 두 지표의 선호 방향 백분위 순위를 50%씩 반영한 상대 순위 점수로 상위 3곳을 보여줍니다. 지표 동률은 평균 순위, 점수 동률은 첫 지표 우선, 이후 행정코드순입니다.
4. 기후 정보는 도도부현별 대표 관측소의 1991~2020년 평년값이며, 도도부현 전체 평균이나 실제 여행일의 날씨 예보가 아닙니다. 추천 점수에는 반영하지 않습니다. 숙박 수요는 당일치기 방문이나 거리 혼잡도를 측정하지 않습니다.

## 실행과 재현

`python -m pip install -r requirements.txt` 후 `python -m streamlit run app.py`. 앱은 저장소의 CSV·GeoJSON을 사용합니다.
기후 CSV를 다시 만들 때만 shapely를 설치하고, 기상청 다운로드 페이지의 `normal_amedas_monthly.zip`, `amedas_station_index.zip`을 한 폴더에 받아 `python prepare_climate.py 폴더`를 실행합니다. 관측소 번호와 좌표를 N03 경계와 대조하며, 해안 지바 관측소는 [JMA 소재지 명부](https://www.jma.go.jp/jma/kishou/know/amedas/ame_master.pdf)도 확인했습니다. 원표 품질값 8만 사용하고 자료 없음(0)은 결측으로 유지합니다.

경계 출처는 [국토교통성 N03(2025)](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)이며 표시용으로 단순화했습니다.
