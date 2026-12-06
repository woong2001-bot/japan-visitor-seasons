import streamlit as st
import arrivals
from destinations import load_climate, recommend
from lodging import traveler, popular_regions, load

st.set_page_config(page_title="일본여행 언제갈까?", layout="wide")
st.title("일본여행 언제갈까?")
st.write("방문 시기와 여행 취향에 맞는 일본 여행지 탐색")
st.write("일본 여행을 준비하고 있다면, 과거 방문객과 숙박 데이터를 통해 여행 시기와 지역별 수요를 비교해 보세요.")
st.caption("언제? → 국가별 방일 패턴　·　어디로? → 지역별 여행 수요　·　누가 어디에? → 나라별 인기 숙박 지역　·　내 취향에는? → 취향별 여행지 추천")
entry, trip, regions, picks = st.tabs(["국가별 방일 패턴", "지역별 여행 수요", "나라별 인기 숙박 지역", "취향별 여행지 추천"])
total, origins, geo = load()
climate = load_climate()
with entry:
    arrivals.display()
with trip:
    st.subheader("여행할 지역의 숙박 수요는 언제 높았을까?")
    traveler(total, geo, climate)
with regions:
    st.subheader("각 나라의 여행객은 일본 어디에 많이 숙박했을까?")
    popular_regions(total, origins, geo)
with picks:
    recommend(total, climate)
st.divider()
st.caption("숙박 원자료: 일본 관광청 숙박여행통계조사 연간 확정표. 지도: 국토교통성 국토수치정보 N03(2025), CC BY 4.0. 도도부현 경계를 단순화했습니다.")
st.markdown("[숙박 원표](https://www.mlit.go.jp/kankocho/tokei_hakusyo/shukuhakutokei.html) · [행정경계](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html) · [지도 이용조건](https://creativecommons.org/licenses/by/4.0/) · [JNTO 방일 외객](https://www.jnto.go.jp/statistics/data/visitors-statistics/) · [일본 기상청 평년값](https://www.data.jma.go.jp/stats/data/mdrr/normal/index.html)")
