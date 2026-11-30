import streamlit as st
import arrivals
from lodging import traveler, marketing, load

st.set_page_config(page_title="일본을 찾는 계절",layout="wide")
st.title("일본을 찾는 계절")
st.write("여행자는 지역의 숙박 성수기를, 브랜드는 국가별 캠페인 후보지와 시기를 살펴보세요.")
st.caption("국가별 방일 패턴과 도도부현별 숙박 수요로 살펴보는 여행·관광 마케팅 인사이트　|　2023–2025")
trip, brand, entry = st.tabs(["일본 여행 인사이트","관광 마케팅 인사이트","국가별 방일 패턴"])
total, origins, geo = load()
with trip:
    traveler(total,geo)
with brand:
    marketing(total,origins,geo)
with entry:
    st.subheader("한국·대만·미국의 방일 시기")
    st.caption("JNTO 국경 방문 연인원(명) · 숙박 일수와 별도로 집계합니다.")
    arrivals.display()
st.divider()
st.caption("숙박 원자료: 일본 관광청 숙박여행통계조사 연간 확정표. 지도: 국토교통성 국토수치정보 N03(2025), CC BY 4.0. 도도부현 경계를 단순화했습니다.")
st.markdown("[숙박 원표](https://www.mlit.go.jp/kankocho/tokei_hakusyo/shukuhakutokei.html) · [행정경계](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html) · [지도 이용조건](https://creativecommons.org/licenses/by/4.0/) · [JNTO 방일 외객](https://www.jnto.go.jp/statistics/data/visitors-statistics/)")
