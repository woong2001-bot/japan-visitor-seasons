import streamlit as st
import arrivals
from lodging import traveler, popular_regions, load

st.set_page_config(page_title="일본여행 언제갈까?", layout="wide")
st.title("일본여행 언제갈까?")
st.write("국가별 방일 방문객과 일본 47개 도도부현의 숙박 수요로 알아보는 여행 시기")
st.write("일본 여행을 준비하고 있다면, 과거 방문객과 숙박 데이터를 통해 여행 시기와 지역별 수요를 비교해 보세요.")
st.caption("언제? → 국가별 방일 패턴　·　어디로? → 지역별 여행 수요　·　누가 어디에? → 나라별 인기 숙박 지역")
entry, trip, regions = st.tabs(["국가별 방일 패턴", "지역별 여행 수요", "나라별 인기 숙박 지역"])
total, origins, geo = load()
with entry:
    arrivals.display()
with trip:
    st.subheader("여행할 지역의 숙박 수요는 언제 높았을까?")
    traveler(total, geo)
with regions:
    st.subheader("각 나라의 여행객은 일본 어디에 많이 숙박했을까?")
    popular_regions(total, origins, geo)
st.divider()
st.caption("숙박 원자료: 일본 관광청 숙박여행통계조사 연간 확정표. 지도: 국토교통성 국토수치정보 N03(2025), CC BY 4.0. 도도부현 경계를 단순화했습니다.")
st.markdown("[숙박 원표](https://www.mlit.go.jp/kankocho/tokei_hakusyo/shukuhakutokei.html) · [행정경계](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html) · [지도 이용조건](https://creativecommons.org/licenses/by/4.0/) · [JNTO 방일 외객](https://www.jnto.go.jp/statistics/data/visitors-statistics/)")
