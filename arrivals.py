from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

DEFAULT = ["한국", "중국", "대만", "미국", "홍콩"]
SEASONS = ["봄", "여름", "가을", "겨울"]


@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).parent / "data/arrivals_expanded.csv")


def display():
    data = load_data()
    st.subheader("일본에는 어느 달에 방문객이 많았을까?")
    st.caption("JNTO 확정 통계 · 단위는 방문 연인원(명)입니다. 관광·상용 등을 포함하며, 한 사람이 두 번 입국하면 두 번 집계합니다.")
    left, right = st.columns(2)
    year = left.selectbox("방문 연도", [2025, 2024, 2023])
    value = right.radio("국가별 비교 기준", ["방문객 수", "연간 대비 월별 비중"], horizontal=True)
    markets = st.multiselect("비교 국가·지역", sorted(set(data.시장) - {"전체"}), default=DEFAULT)
    start, end = st.slider("방문 월 범위", 1, 12, (1, 12))
    annual = data[data.연도 == year]
    period = annual[annual.월.between(start, end)]
    japan = period[period.시장 == "전체"]
    peak = japan.loc[japan.방문객.idxmax()]
    selected = period[period.시장.isin(markets)].copy()
    a, b, c = st.columns(3)
    a.metric("일본 전체 · 선택 기간(명)", f"{japan.방문객.sum():,}")
    b.metric("선택 국가 합계(명)", f"{selected.방문객.sum():,}" if markets else "국가 미선택")
    c.metric("일본 전체 · 기간 내 최고 월", f"{peak.월}월")
    st.write(f"**{year}년 일본 전체 방문객**")
    st.plotly_chart(px.line(japan, x="월", y="방문객", markers=True, labels={"방문객":"방문 연인원(명)"},
                            color_discrete_sequence=["#087b77"]).update_xaxes(dtick=1), width="stretch")
    if not markets:
        st.info("국가·지역을 선택하면 월별 추이와 계절 비중을 비교할 수 있습니다.")
        return
    full = annual[annual.시장.isin(markets)].copy()
    totals = full.groupby("시장").방문객.sum()
    selected["연간 비중(%)"] = 100 * selected.방문객 / selected.시장.map(totals)
    y = "방문객" if value == "방문객 수" else "연간 비중(%)"
    st.write("**국가별 월간 방문객 비교**")
    st.plotly_chart(px.line(selected, x="월", y=y, color="시장", markers=True,
                            labels={"방문객":"방문 연인원(명)", "시장":"국가·지역"}).update_xaxes(dtick=1), width="stretch")
    peaks = selected.loc[selected.groupby("시장").방문객.idxmax()].set_index("시장").loc[markets]
    st.caption("선택 기간 최고 월　" + " · ".join(f"{name} {int(row.월)}월" for name, row in peaks.iterrows()))
    st.write("**국가별 연간 계절 방문 비중**")
    st.caption("월 범위와 관계없이 각 국가의 1–12월 방문객이 분모입니다. 봄 3–5월 · 여름 6–8월 · 가을 9–11월 · 겨울은 해당 연도 1·2·12월")
    full["계절"] = full.월.map(lambda m: ["겨울","봄","여름","가을","겨울"][m//3])
    season = full.groupby(["시장","계절"], as_index=False).방문객.sum()
    season["연간 비중(%)"] = 100 * season.방문객 / season.시장.map(totals)
    st.plotly_chart(px.bar(season, x="시장", y="연간 비중(%)", color="계절", text_auto=".1f",
                           category_orders={"시장":markets, "계절":SEASONS},
                           color_discrete_sequence=["#277e70","#dfad51","#b15b43","#5182a8"]), width="stretch")
